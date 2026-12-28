#!/usr/bin/env python3
"""Validate, export, and optionally run behavioral/output evals for all skills.

Usage:
  python3 scripts/evals/run_output_evals.py --validate
  python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan
  python3 scripts/evals/run_output_evals.py --export-skill-creator create-plan --out ~/.cache/skill-evals/create-plan-workspace/evals.json
  python3 scripts/evals/run_output_evals.py --run --skill create-plan
"""

from __future__ import annotations

import argparse
import json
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


def run_live(data: list[dict[str, Any]], skill: str, skills_dir: Path, model: str) -> int:
    if not shutil.which("claude"):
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

    workspace = Path.home() / ".cache" / "skill-evals" / f"{skill}-workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    skill_text = skill_md.read_text(encoding="utf-8")
    grading: list[dict[str, Any]] = []

    for item in items:
        for variant in ("with_skill", "baseline"):
            prompt = item["query"]
            if variant == "with_skill":
                prompt = f"Follow this skill exactly:\n\n{skill_text}\n\n---\n\nUser request:\n{item['query']}"
            proc = subprocess.run(
                ["claude", "-p", "--model", model, prompt],
                capture_output=True,
                text=True,
                timeout=180,
            )
            out_file = workspace / f"{item['id']}-{variant}.txt"
            out_file.write_text(proc.stdout, encoding="utf-8")
            grading.append({
                "id": item["id"],
                "variant": variant,
                "returncode": proc.returncode,
                "output_file": str(out_file),
                "assertions": item["expected_behavior"],
            })

    (workspace / "grading.json").write_text(json.dumps(grading, indent=2), encoding="utf-8")
    print(f"Wrote {len(grading)} run transcripts to {workspace / 'grading.json'}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate, export, or run skill output evals")
    parser.add_argument("--evals", default="evals/output_evals.json", help="Path to output evals JSON")
    parser.add_argument("--skills-dir", default="skills", help="Directory containing skill folders")
    parser.add_argument("--validate", action="store_true", help="Validate schema and coverage")
    parser.add_argument("--export-skill-creator", help="Export skill-creator evals.json for one skill")
    parser.add_argument("--out", help="Optional output file for --export-skill-creator")
    parser.add_argument("--run", action="store_true", help="Execute with-skill vs baseline via claude CLI")
    parser.add_argument("--skill", help="Skill name for --run")
    parser.add_argument("--model", default="sonnet", help="Model alias for --run")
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
        return run_live(data, args.skill, Path(args.skills_dir), args.model)

    # Default or --validate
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
