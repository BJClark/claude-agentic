#!/usr/bin/env python3
"""Validate all skills against the Agent Skills open standard and readability checks.

Usage:
  python3 scripts/evals/lint_skills.py
  python3 scripts/evals/lint_skills.py --skills-dir path/to/skills --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frontmatter import ParsedSkill, load_skills

STANDARD_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
STRICT_PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata"}
CLAUDE_RUNTIME_KEYS = {
    "model",
    "effort",
    "allowed-tools",
    "disallowed-tools",
    "argument-hint",
    "arguments",
    "context",
    "background",
    "disable-model-invocation",
    "user-invocable",
    "paths",
    "shell",
    "when_to_use",
    "hooks",
}
HYBRID_KEYS = STRICT_PORTABLE_KEYS | CLAUDE_RUNTIME_KEYS
VALID_MODELS = {"haiku", "sonnet", "opus", "inherit"}
FACTORY_ANCHOR_HEADINGS: list[tuple[str, str]] = [
    ("create-plan/templates/plan-template.md", "## Overview"),
    ("create-plan/SKILL.md", "## Step 1: Resolve the input and load priors"),
    ("tech-spec/SKILL.md", "## Step 1: Resolve the input and load priors"),
    ("research-codebase/SKILL.md", "## Step 1: Pin the question"),
    ("implement-plan/SKILL.md", "## Approval gate"),
    ("improve-issue/SKILL.md", "## Process Steps"),
    ("describe-pr/SKILL.md", "## Steps"),
]
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESERVED_WORDS = ("claude", "anthropic")
SHOUT_RE = re.compile(r"\b(ALWAYS|NEVER|MUST|CRITICAL|MANDATORY|DO NOT)\b")
MD_LINK_RE = re.compile(r"\]\(([^)]+)\)")
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "before", "by", "can", "do",
    "does", "for", "from", "if", "in", "into", "is", "it", "its", "not", "of",
    "on", "or", "that", "the", "their", "this", "to", "use", "using", "when",
    "with", "you", "your", "only", "also", "then", "than", "such", "about",
    "via", "any", "all", "one", "two", "three", "more", "most", "out", "up",
    "run", "runs", "will", "should", "need", "needs", "want", "wants",
}

IMPERATIVE_STARTERS = {
    "create", "build", "make", "write", "run", "debug", "fix", "check",
    "review", "manage", "start", "stop", "find", "generate", "analyze",
    "validate", "implement", "iterate", "enrich", "monitor", "set", "walk",
    "drive", "orchestrate", "scaffold", "rewrite", "convert", "sync",
    "synthesize", "critique", "research", "design", "plan", "align",
    "discover", "decompose", "strategize", "connect", "define", "stress",
}

CLAUDE_PROPRIETARY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("shell injection (!`...`)", re.compile(r"!\`[^`]+\`")),
    ("${CLAUDE_SKILL_DIR} token", re.compile(r"\$\{CLAUDE_SKILL_DIR\}")),
    ("$ARGUMENTS token", re.compile(r"\$ARGUMENTS\b")),
    ("Ultrathink directive", re.compile(r"\bultrathink\b", re.IGNORECASE)),
    ("AskUserQuestion tool name", re.compile(r"\bAskUserQuestion\b")),
    ("TodoWrite tool name", re.compile(r"\bTodoWrite\b")),
    ("ToolSearch tool name", re.compile(r"\bToolSearch\b")),
    ("Task(...) tool call syntax", re.compile(r"\bTask\s*\(")),
    ("Agent(...) tool call syntax", re.compile(r"\bAgent\s*\(")),
    ("Skill(skill: ...) tool call syntax", re.compile(r"\bSkill\s*\(\s*skill:")),
    ("Hardcoded mise-tools Linear MCP name", re.compile(r"mcp__mise-tools__linear_\w+")),
    ("Hardcoded workspace name (Stellar/Kickplan/Meerkat)", re.compile(r"\b(Stellar|Kickplan|Meerkat|AURA)\b")),
    ("Stale HTML Gate bug comment", re.compile(r"<!--\s*Gate bug note")),
    ("Stale TODO(phase3) comment", re.compile(r"#\s*TODO\(phase3\)")),
]


def _content_tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z][a-z0-9-]{2,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def _avg_sentence_length(body: str) -> float:
    # Strip fenced code blocks before counting sentences
    cleaned = re.sub(r"```[\s\S]*?```", "", body)
    lines = [
        ln.strip()
        for ln in cleaned.splitlines()
        if ln.strip() and not ln.strip().startswith(("#", "|", "---"))
    ]
    text = " ".join(lines)
    if not text:
        return 0.0
    sentences = [s.strip() for s in re.split(r"[.!?]+(?:\s+|$)", text) if len(s.strip().split()) >= 3]
    if not sentences:
        return 0.0
    total_words = sum(len(s.split()) for s in sentences)
    return round(total_words / len(sentences), 1)


def _check_description(desc: str, errors: list[str], warnings: list[str]) -> None:
    if not desc or not isinstance(desc, str):
        errors.append("Missing or empty 'description' field")
        return
    if len(desc) > 1024:
        errors.append(f"'description' exceeds 1,024 chars ({len(desc)} chars)")
    if "<" in desc or ">" in desc:
        errors.append("'description' contains angle brackets (< or >)")

    first_word = re.findall(r"[A-Za-z]+", desc)
    if first_word and first_word[0].lower() in IMPERATIVE_STARTERS:
        errors.append(
            f"'description' starts with imperative verb '{first_word[0]}' instead of third-person (e.g. '{first_word[0]}s...')"
        )
    if not re.search(r"\buse\s+(?:when|after|before|for|to)\b", desc, re.IGNORECASE):
        errors.append("'description' missing explicit trigger guidance ('Use when ...')")
    if len(desc) < 120:
        warnings.append(f"'description' is short ({len(desc)} chars; target 250-650 chars)")
    elif len(desc) > 750:
        warnings.append(f"'description' is long ({len(desc)} chars; target 250-650 chars)")


def _check_references_and_links(skill: ParsedSkill, errors: list[str]) -> tuple[int, int]:
    skill_dir = skill.path.parent
    broken_links = 0
    for match in MD_LINK_RE.finditer(skill.body):
        target = match.group(1).strip().split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
            continue
        if target.startswith("${"):
            continue
        resolved = (skill_dir / target).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link: '{target}'")
            broken_links += 1

    missing_tocs = 0
    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        for ref_file in sorted(refs_dir.glob("*.md")):
            ref_lines = ref_file.read_text(encoding="utf-8").splitlines()
            if len(ref_lines) > 100:
                head = "\n".join(ref_lines[:30])
                if not re.search(r"(?i)(^#+\s*(table of )?contents\b|^contents:\s)", head, re.MULTILINE):
                    errors.append(
                        f"Reference over 100 lines missing TOC in first 30 lines: references/{ref_file.name} ({len(ref_lines)} lines)"
                    )
                    missing_tocs += 1
    return broken_links, missing_tocs


def lint_skill(skill: ParsedSkill, profile: str = "hybrid") -> dict[str, Any]:
    errors: list[str] = list(skill.parse_errors)
    warnings: list[str] = []

    fm = skill.frontmatter
    if profile == "portable":
        allowed_keys = STRICT_PORTABLE_KEYS
    elif profile == "standard":
        allowed_keys = STANDARD_KEYS
    else:
        allowed_keys = HYBRID_KEYS
    non_standard = sorted(k for k in fm.keys() if k not in allowed_keys)
    if non_standard:
        errors.append(f"Non-standard frontmatter keys ({profile} profile): {', '.join(non_standard)}")

    if profile == "hybrid":
        model_val = fm.get("model")
        if model_val is not None and isinstance(model_val, str) and model_val.strip() not in VALID_MODELS:
            errors.append(f"Invalid 'model' value '{model_val}' (expected one of {sorted(VALID_MODELS)})")
        tools_val = fm.get("allowed-tools")
        tools_str = " ".join(tools_val) if isinstance(tools_val, list) else (str(tools_val) if tools_val else "")
        if re.search(r"\bTask\b", tools_str):
            errors.append("Legacy 'Task' tool in allowed-tools (use 'Agent')")
        if re.search(r"\bTodoWrite\b", tools_str):
            errors.append("Deprecated 'TodoWrite' tool in allowed-tools")
        ctx_val = fm.get("context")
        if isinstance(ctx_val, str) and ctx_val.strip() == "fork" and re.search(r"\bAskUserQuestion\b", tools_str):
            errors.append("'context: fork' cannot be combined with 'AskUserQuestion' in allowed-tools")

    name = fm.get("name", "")
    if not name or not isinstance(name, str):
        errors.append("Missing 'name' field")
    else:
        if len(name) > 64:
            errors.append(f"'name' exceeds 64 chars ({len(name)})")
        if not KEBAB_RE.match(name):
            errors.append(f"'name' is not lowercase kebab-case: '{name}'")
        if name != skill.folder:
            errors.append(f"'name' ('{name}') does not match folder name ('{skill.folder}')")
        for rw in RESERVED_WORDS:
            if rw in name.lower():
                errors.append(f"'name' contains reserved word '{rw}': '{name}'")

    desc = fm.get("description", "")
    if isinstance(desc, str):
        _check_description(desc, errors, warnings)
    else:
        errors.append("'description' must be a string")

    compat = fm.get("compatibility")
    if compat is not None and isinstance(compat, str) and len(compat) > 500:
        errors.append(f"'compatibility' exceeds 500 chars ({len(compat)})")

    metadata = fm.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict):
            errors.append("'metadata' must be a flat string-to-string map")
        else:
            for mk, mv in metadata.items():
                if not isinstance(mv, str):
                    errors.append(f"'metadata.{mk}' must be a string value")

    total_lines = len(skill.raw.splitlines())
    if total_lines > 500:
        errors.append(f"SKILL.md exceeds 500 lines ({total_lines} lines)")

    claude_hits: list[str] = []
    for label, pattern in CLAUDE_PROPRIETARY_PATTERNS:
        matches = pattern.findall(skill.body)
        if matches:
            claude_hits.append(f"{label} ({len(matches)}x)")
            errors.append(f"Claude-proprietary/stale syntax in body: {label} ({len(matches)}x)")

    broken_links, missing_tocs = _check_references_and_links(skill, errors)

    shout_count = len(SHOUT_RE.findall(skill.body))
    if shout_count >= 5:
        warnings.append(f"High shouted-caps count ({shout_count} occurrences of ALWAYS/NEVER/MUST/etc.)")

    word_count = len(skill.body.split())
    avg_sent = _avg_sentence_length(skill.body)
    if avg_sent > 26:
        warnings.append(f"Long average sentence length ({avg_sent} words)")

    return {
        "skill": skill.folder,
        "lines": total_lines,
        "words": word_count,
        "description_chars": len(desc) if isinstance(desc, str) else 0,
        "avg_sentence_words": avg_sent,
        "shout_count": shout_count,
        "claude_hits": len(claude_hits),
        "broken_links": broken_links,
        "missing_tocs": missing_tocs,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "non_standard_keys": non_standard,
    }


def find_description_collisions(skills: list[ParsedSkill], threshold: float = 0.42) -> list[dict[str, Any]]:
    collisions = []
    token_map = {}
    for s in skills:
        desc = s.frontmatter.get("description", "")
        if isinstance(desc, str):
            # Exclude negative trigger clause ("Do not use for ...") when measuring positive collision
            pos_part = re.split(r"\bdo not use\b", desc, flags=re.IGNORECASE)[0]
            token_map[s.folder] = _content_tokens(pos_part)
    names = sorted(token_map)
    for idx, a in enumerate(names):
        ta = token_map[a]
        if not ta:
            continue
        for b in names[idx + 1 :]:
            tb = token_map[b]
            if not tb:
                continue
            inter = len(ta & tb)
            union = len(ta | tb)
            jacc = inter / union if union else 0.0
            if jacc >= threshold:
                collisions.append({"pair": [a, b], "jaccard": round(jacc, 3), "shared_count": inter})
    collisions.sort(key=lambda x: -x["jaccard"])
    return collisions


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Agent Skills against agentskills.io & readability rules")
    parser.add_argument("--skills-dir", default="skills", help="Directory containing skill folders")
    parser.add_argument(
        "--profile",
        choices=["portable", "standard", "hybrid"],
        default="portable",
        help="Frontmatter profile: portable (strict agentskills.io, default), standard (+ allowed-tools), hybrid (+ Claude Code FM)",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--json-out", help="Write JSON report to path while printing text summary")
    args = parser.parse_args()

    skills_dir = Path(args.skills_dir)
    if not skills_dir.is_dir():
        print(f"Error: skills directory not found: {skills_dir}", file=sys.stderr)
        return 2

    skills = load_skills(skills_dir)
    results = [lint_skill(s, profile=args.profile) for s in skills]
    collisions = find_description_collisions(skills)

    # Detect duplicate skill names across skills/ and plugins/*/skills/
    seen_names: dict[str, list[Path]] = {}
    for s in skills:
        seen_names.setdefault(s.folder, []).append(s.path)
    duplicate_errors = [
        f"Duplicate skill '{name}' found at: {', '.join(str(p) for p in paths)}"
        for name, paths in sorted(seen_names.items())
        if len(paths) > 1
    ]

    # Each skill is installed on its own, so a shared reference is a copy. The copies must not drift.
    copies: dict[str, list[str]] = {}
    for fp in sorted(skills_dir.glob("*/references/design-docs.md")):
        copies.setdefault(fp.read_text(encoding="utf-8"), []).append(str(fp))
    if len(copies) > 1:
        odd = min(copies.values(), key=len)
        duplicate_errors.append(f"references/design-docs.md differs between skills: {', '.join(odd)}")

    # Check software-factory anchor headings across skills/ and sibling plugins/*/skills/
    anchor_errors: list[str] = list(duplicate_errors)
    plugins_dir = skills_dir.parent / "plugins"
    for rel_path, heading in FACTORY_ANCHOR_HEADINGS:
        candidates: list[Path] = []
        direct = skills_dir / rel_path
        if direct.exists():
            candidates.append(direct)
        elif skills_dir.name == "skills" and plugins_dir.is_dir():
            candidates.extend(sorted(plugins_dir.glob(f"*/skills/{rel_path}")))
        for fp in candidates:
            lines = fp.read_text(encoding="utf-8").splitlines()
            if not any(ln.strip() == heading for ln in lines):
                anchor_errors.append(f"Missing factory anchor heading in {fp}: '{heading}'")

    summary = {
        "skills_dir": str(skills_dir),
        "total_skills": len(results),
        "skills_with_errors": sum(1 for r in results if r["error_count"] > 0),
        "total_errors": sum(r["error_count"] for r in results),
        "total_warnings": sum(r["warning_count"] for r in results),
        "total_lines": sum(r["lines"] for r in results),
        "avg_lines": round(sum(r["lines"] for r in results) / len(results), 1) if results else 0,
        "total_words": sum(r["words"] for r in results),
        "total_shouts": sum(r["shout_count"] for r in results),
        "total_claude_pattern_hits": sum(r["claude_hits"] for r in results),
        "total_non_standard_key_skills": sum(1 for r in results if r["non_standard_keys"]),
        "total_broken_links": sum(r["broken_links"] for r in results),
        "total_missing_tocs": sum(r["missing_tocs"] for r in results),
        "avg_description_chars": round(sum(r["description_chars"] for r in results) / len(results), 1) if results else 0,
        "avg_sentence_words": round(sum(r["avg_sentence_words"] for r in results) / len(results), 1) if results else 0,
        "description_collisions": collisions,
        "factory_anchor_errors": anchor_errors,
        "results": results,
    }

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Skills dir: {skills_dir} ({summary['total_skills']} skills)")
        print(
            f"Errors: {summary['total_errors']} across {summary['skills_with_errors']} skills | "
            f"Warnings: {summary['total_warnings']} | "
            f"Non-standard FM skills: {summary['total_non_standard_key_skills']} | "
            f"Claude-isms: {summary['total_claude_pattern_hits']} | "
            f"Missing TOCs: {summary['total_missing_tocs']} | "
            f"Broken links: {summary['total_broken_links']}"
        )
        print(
            f"Readability: total_lines={summary['total_lines']} (avg {summary['avg_lines']}), "
            f"avg_desc={summary['avg_description_chars']} chars, "
            f"avg_sentence={summary['avg_sentence_words']} words, "
            f"shouted_caps={summary['total_shouts']}"
        )
        if collisions:
            print(f"Description collisions (Jaccard >= 0.42): {len(collisions)}")
            for col in collisions[:10]:
                print(f"  - {col['pair'][0]} <-> {col['pair'][1]}: {col['jaccard']} ({col['shared_count']} shared)")
        for r in results:
            if r["errors"]:
                print(f"\n[FAIL] {r['skill']} ({r['lines']} lines, {r['description_chars']} desc chars):")
                for err in r["errors"]:
                    print(f"  ERROR: {err}")
                for warn in r["warnings"]:
                    print(f"  WARN:  {warn}")
            elif r["warnings"]:
                print(f"\n[WARN] {r['skill']} ({r['lines']} lines, {r['description_chars']} desc chars):")
                for warn in r["warnings"]:
                    print(f"  WARN:  {warn}")

        if anchor_errors:
            print(f"\n[FAIL] Software-factory anchor headings ({len(anchor_errors)} missing):")
            for ae in anchor_errors:
                print(f"  ERROR: {ae}")

    return 1 if (summary["total_errors"] > 0 or anchor_errors) else 0


if __name__ == "__main__":
    raise SystemExit(main())
