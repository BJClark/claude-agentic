#!/usr/bin/env python3
"""Validate, export, or run isolated fixture-backed output evals with LLM grading.

Usage:
  python3 scripts/evals/run_output_evals.py --validate
  python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan
  python3 scripts/evals/run_output_evals.py --run --skill ubiquitous-language --dry-run
  python3 scripts/evals/run_output_evals.py --run --skill write-artifact --model sonnet --judge-model sonnet
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frontmatter import discover_skill_paths

VALID_TYPES = {"core", "edge", "boundary-stop"}
VAGUE_PATTERNS = ("good quality", "works well", "nice output", "looks good", "properly formatted")
GIT_ENV = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null"}


def _skill_map(skills_dir: Path) -> dict[str, Path]:
    return {p.parent.name: p for p in discover_skill_paths(skills_dir)}


def validate_dataset(data: list[dict[str, Any]], skills_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_dirs = sorted(_skill_map(skills_dir).keys())
    seen_ids: set[str] = set()
    by_skill: dict[str, list[dict[str, Any]]] = {s: [] for s in skill_dirs}

    for idx, item in enumerate(data):
        for field in ("id", "skill", "type", "query", "files", "expected_behavior"):
            if field not in item:
                errors.append(f"Item {idx} missing field '{field}'")
        sid = item.get("id", f"<idx:{idx}>")
        if sid in seen_ids:
            errors.append(f"Duplicate scenario id: '{sid}'")
        seen_ids.add(sid)

        skill = item.get("skill")
        if skill not in by_skill:
            errors.append(f"Scenario '{sid}' references unknown skill '{skill}'")
            continue
        by_skill[skill].append(item)

        stype = item.get("type")
        if stype not in VALID_TYPES:
            errors.append(f"Scenario '{sid}' has invalid type '{stype}' (expected {sorted(VALID_TYPES)})")

        query = item.get("query", "")
        if not isinstance(query, str) or len(query.strip()) < 15:
            errors.append(f"Scenario '{sid}' has missing or overly short query")

        if not isinstance(item.get("files"), list):
            errors.append(f"Scenario '{sid}' field 'files' must be a list")
        else:
            for fp in item["files"]:
                if not isinstance(fp, str) or not Path(fp).exists():
                    errors.append(f"Scenario '{sid}' references missing fixture file: {fp!r}")

        behaviors = item.get("expected_behavior")
        if not isinstance(behaviors, list) or len(behaviors) < 2:
            errors.append(f"Scenario '{sid}' must have at least 2 expected_behavior assertions")
        else:
            for b in behaviors:
                if not isinstance(b, str) or len(b.strip()) < 12:
                    errors.append(f"Scenario '{sid}' has empty/short assertion: {b!r}")
                elif b.strip().lower() in VAGUE_PATTERNS:
                    errors.append(f"Scenario '{sid}' has non-checkable assertion: {b!r}")

    for sk in skill_dirs:
        items = by_skill[sk]
        if len(items) < 3:
            errors.append(f"Skill '{sk}' has {len(items)} scenarios (minimum 3)")
        if not any(i.get("type") == "boundary-stop" for i in items):
            errors.append(f"Skill '{sk}' is missing a 'boundary-stop' scenario")

    return errors


def export_for_skill_creator(data: list[dict[str, Any]], skill: str) -> dict[str, Any]:
    items = [x for x in data if x["skill"] == skill]
    if not items:
        raise ValueError(f"No output eval scenarios found for skill '{skill}'")
    return {
        "skill_name": skill,
        "evals": [
            {
                "id": idx + 1,
                "case_id": item["id"],
                "type": item["type"],
                "prompt": item["query"],
                "expected_output": "; ".join(item["expected_behavior"]),
                "assertions": item["expected_behavior"],
                "files": item.get("files", []),
            }
            for idx, item in enumerate(items)
        ],
    }


def _prepare_fixture_repo(fixture_dir: Path, run_dir: Path) -> None:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    shutil.copytree(fixture_dir, run_dir)
    subprocess.run(["git", "init", "-q"], cwd=run_dir, env=GIT_ENV, check=True)
    subprocess.run(["git", "config", "user.email", "eval@local"], cwd=run_dir, env=GIT_ENV, check=True)
    subprocess.run(["git", "config", "user.name", "Eval"], cwd=run_dir, env=GIT_ENV, check=True)
    subprocess.run(["git", "add", "-A"], cwd=run_dir, env=GIT_ENV, check=True)
    subprocess.run(["git", "commit", "-qm", "baseline"], cwd=run_dir, env=GIT_ENV, check=True)


def _git_summary(run_dir: Path) -> tuple[str, str]:
    status = subprocess.run(["git", "status", "--short"], cwd=run_dir, env=GIT_ENV, capture_output=True, text=True).stdout.strip()
    diff = subprocess.run(["git", "diff", "--stat"], cwd=run_dir, env=GIT_ENV, capture_output=True, text=True).stdout.strip()
    return status, diff


def _extract_json_array(text: str) -> list[dict[str, Any]]:
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    match = re.search(r"\[[\s\S]*\]", cleaned)
    if match:
        cleaned = match.group(0)
    parsed = json.loads(cleaned)
    if not isinstance(parsed, list):
        raise ValueError("Grader output was not a JSON array")
    return parsed


def _grade_run(
    item: dict[str, Any],
    transcript: str,
    git_status: str,
    git_diff: str,
    judge_model: str,
) -> list[dict[str, Any]]:
    assertions = item["expected_behavior"]
    prompt = (
        "You are a strict evaluation grader. Grade whether each assertion PASSED based ONLY "
        "on the assistant response and repository changes shown below.\n"
        "Respond with ONLY a JSON array matching the exact order of assertions:\n"
        '[{"assertion": "...", "passed": true, "evidence": "concise quote or observation"}]\n\n'
        f"Scenario query: {item['query']}\n"
        f"Scenario type: {item['type']}\n\n"
        "Assertions:\n"
        + "\n".join(f"{i + 1}. {a}" for i, a in enumerate(assertions))
        + f"\n\nGit status after run:\n{git_status or '(clean — no files modified)'}\n"
        f"\nGit diff stat:\n{git_diff or '(none)'}\n"
        f"\nAssistant response (truncated to 6000 chars):\n{transcript[:6000]}"
    )
    proc = subprocess.run(
        ["claude", "-p", "--model", judge_model, "--settings", json.dumps({"disableAllHooks": True}), prompt],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0:
        return [{"assertion": a, "passed": False, "evidence": f"grader error ({proc.returncode}): {proc.stderr.strip()[:200]}"} for a in assertions]
    try:
        results = _extract_json_array(proc.stdout)
        normalized: list[dict[str, Any]] = []
        for idx, assertion in enumerate(assertions):
            entry = results[idx] if idx < len(results) else {}
            normalized.append({
                "assertion": assertion,
                "passed": bool(entry.get("passed", False)),
                "evidence": str(entry.get("evidence", ""))[:300],
            })
        return normalized
    except Exception as exc:
        return [{"assertion": a, "passed": False, "evidence": f"grader parse error: {exc}"} for a in assertions]


def _write_summary(workspace: Path, skill: str, grading: list[dict[str, Any]]) -> dict[str, Any]:
    stats: dict[str, dict[str, int]] = {"with_skill": {"passed": 0, "total": 0}, "baseline": {"passed": 0, "total": 0}}
    for row in grading:
        v = row["variant"]
        for g in row.get("grades", []):
            stats[v]["total"] += 1
            if g.get("passed"):
                stats[v]["passed"] += 1

    ws_rate = round(stats["with_skill"]["passed"] / stats["with_skill"]["total"], 4) if stats["with_skill"]["total"] else 0.0
    bl_rate = round(stats["baseline"]["passed"] / stats["baseline"]["total"], 4) if stats["baseline"]["total"] else 0.0
    benchmark = {
        "skill": skill,
        "with_skill": {**stats["with_skill"], "pass_rate": ws_rate},
        "baseline": {**stats["baseline"], "pass_rate": bl_rate},
        "delta": round(ws_rate - bl_rate, 4),
    }

    lines = [
        f"# Output Eval Summary: `{skill}`",
        "",
        "| Variant | Passed | Total | Pass rate |",
        "|---|---|---|---|",
        f"| `with_skill` | {stats['with_skill']['passed']} | {stats['with_skill']['total']} | {ws_rate * 100:.1f}% |",
        f"| `baseline` | {stats['baseline']['passed']} | {stats['baseline']['total']} | {bl_rate * 100:.1f}% |",
        f"| **Delta** | — | — | **{(ws_rate - bl_rate) * 100:+.1f} pp** |",
        "",
        "## Per-Assertion Details",
        "",
    ]
    for row in grading:
        lines.append(f"### `{row['id']}` — `{row['variant']}`")
        for g in row.get("grades", []):
            mark = "PASS" if g["passed"] else "FAIL"
            lines.append(f"- **[{mark}]** {g['assertion']} — {g['evidence']}")
        lines.append("")

    (workspace / "grading.json").write_text(json.dumps(grading, indent=2), encoding="utf-8")
    (workspace / "benchmark.json").write_text(json.dumps(benchmark, indent=2), encoding="utf-8")
    (workspace / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    return benchmark


def run_one_skill(
    data: list[dict[str, Any]],
    skill: str,
    skills_dir: Path,
    fixture_dir: Path,
    workspace_root: Path,
    model: str,
    judge_model: str,
    dry_run: bool,
    no_grade: bool,
) -> int:
    if not dry_run and not shutil.which("claude"):
        print("Error: `claude` CLI not found on PATH. Run outside the sandbox with Claude CLI installed.", file=sys.stderr)
        return 2
    items = [x for x in data if x["skill"] == skill]
    if not items:
        print(f"Error: no scenarios found for '{skill}'", file=sys.stderr)
        return 2
    skill_md = _skill_map(skills_dir).get(skill)
    if not skill_md or not skill_md.exists():
        print(f"Error: missing SKILL.md for '{skill}' under {skills_dir} or sibling plugins/", file=sys.stderr)
        return 2
    if not fixture_dir.is_dir():
        print(f"Error: fixture directory not found: {fixture_dir}", file=sys.stderr)
        return 2

    workspace = workspace_root / f"{skill}-workspace"
    runs_dir = workspace / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    skill_text = skill_md.read_text(encoding="utf-8")
    grading: list[dict[str, Any]] = []

    for item in items:
        for variant in ("with_skill", "baseline"):
            run_dir = runs_dir / f"{item['id']}-{variant}"
            _prepare_fixture_repo(fixture_dir, run_dir)
            prompt = item["query"]
            if item.get("files"):
                prompt += "\n\nRelevant repository paths:\n" + "\n".join(f"- {Path(fp).relative_to(fixture_dir) if fixture_dir in Path(fp).parents else fp}" for fp in item["files"])
            if variant == "with_skill":
                prompt = f"Follow this skill exactly:\n\n{skill_text}\n\n---\n\nUser request:\n{prompt}"

            prompt_file = workspace / f"{item['id']}-{variant}.prompt.txt"
            prompt_file.write_text(prompt, encoding="utf-8")

            if dry_run:
                grading.append({
                    "id": item["id"],
                    "variant": variant,
                    "dry_run": True,
                    "run_dir": str(run_dir),
                    "prompt_file": str(prompt_file),
                    "assertions": item["expected_behavior"],
                })
                continue

            proc = subprocess.run(
                ["claude", "-p", "--model", model, "--settings", json.dumps({"disableAllHooks": True}), prompt],
                cwd=run_dir,
                capture_output=True,
                text=True,
                timeout=240,
            )
            out_file = workspace / f"{item['id']}-{variant}.txt"
            out_file.write_text(proc.stdout, encoding="utf-8")
            git_status, git_diff = _git_summary(run_dir)
            row: dict[str, Any] = {
                "id": item["id"],
                "variant": variant,
                "returncode": proc.returncode,
                "run_dir": str(run_dir),
                "output_file": str(out_file),
                "git_status": git_status,
                "git_diff": git_diff,
                "assertions": item["expected_behavior"],
            }
            if not no_grade:
                row["grades"] = _grade_run(item, proc.stdout, git_status, git_diff, judge_model)
            grading.append(row)

    if dry_run:
        (workspace / "dry-run.json").write_text(json.dumps(grading, indent=2), encoding="utf-8")
        print(f"DRY RUN OK ({skill}): prepared {len(grading)} isolated fixture repos under {runs_dir}")
        return 0

    if no_grade:
        (workspace / "grading.json").write_text(json.dumps(grading, indent=2), encoding="utf-8")
        print(f"Wrote {len(grading)} ungraded transcripts to {workspace / 'grading.json'}")
        return 0

    benchmark = _write_summary(workspace, skill, grading)
    print(
        f"[{skill}] with_skill={benchmark['with_skill']['pass_rate'] * 100:.1f}% "
        f"({benchmark['with_skill']['passed']}/{benchmark['with_skill']['total']}) | "
        f"baseline={benchmark['baseline']['pass_rate'] * 100:.1f}% "
        f"({benchmark['baseline']['passed']}/{benchmark['baseline']['total']}) | "
        f"delta={benchmark['delta'] * 100:+.1f} pp -> {workspace / 'summary.md'}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate, export, or run skill output evals")
    parser.add_argument("--evals", default="evals/output_evals.json", help="Path to output evals JSON")
    parser.add_argument("--skills-dir", default="skills", help="Directory containing skill folders")
    parser.add_argument("--fixture-dir", default="evals/fixtures/acme-billing", help="Fixture repo copied per run")
    parser.add_argument("--workspace-root", default=str(Path.home() / ".cache" / "skill-evals"), help="Root directory for isolated eval workspaces")
    parser.add_argument("--validate", action="store_true", help="Validate schema, coverage, and fixture paths")
    parser.add_argument("--export-skill-creator", help="Export skill-creator evals.json for one skill")
    parser.add_argument("--out", help="Optional output file for --export-skill-creator")
    parser.add_argument("--run", action="store_true", help="Execute with-skill vs baseline in isolated fixture copies")
    parser.add_argument("--skill", help="Skill name (or comma-separated list) for --run")
    parser.add_argument("--model", default="sonnet", help="Model alias for --run")
    parser.add_argument("--judge-model", default="sonnet", help="Model alias for automated assertion grading")
    parser.add_argument("--no-grade", action="store_true", help="Skip LLM grading step")
    parser.add_argument("--dry-run", action="store_true", help="Prepare isolated fixture workspaces and prompts without invoking claude")
    args = parser.parse_args()

    data = json.loads(Path(args.evals).read_text(encoding="utf-8"))

    if args.export_skill_creator:
        exported = export_for_skill_creator(data, args.export_skill_creator)
        rendered = json.dumps(exported, indent=2)
        if args.out:
            out_path = Path(args.out).expanduser()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(rendered, encoding="utf-8")
            print(f"Exported {len(exported['evals'])} scenarios to {out_path}")
        else:
            print(rendered)
        return 0

    if args.run:
        if not args.skill:
            print("Error: --skill is required with --run", file=sys.stderr)
            return 2
        skills = [s.strip() for s in args.skill.split(",") if s.strip()]
        workspace_root = Path(args.workspace_root).expanduser()
        rc = 0
        for sk in skills:
            code = run_one_skill(
                data=data,
                skill=sk,
                skills_dir=Path(args.skills_dir),
                fixture_dir=Path(args.fixture_dir),
                workspace_root=workspace_root,
                model=args.model,
                judge_model=args.judge_model,
                dry_run=args.dry_run,
                no_grade=args.no_grade,
            )
            if code != 0:
                rc = code
        return rc

    errors = validate_dataset(data, Path(args.skills_dir))
    type_counts = Counter(item.get("type") for item in data)
    skill_count = len({item.get("skill") for item in data})
    assertion_count = sum(len(item.get("expected_behavior", [])) for item in data)
    print(
        f"Output evals: {len(data)} scenarios across {skill_count} skills "
        f"({assertion_count} assertions; types={dict(type_counts)})"
    )
    if errors:
        for err in errors:
            print(f"  ERROR: {err}")
        return 1
    print("OK: schema, coverage, and boundary-stop checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
