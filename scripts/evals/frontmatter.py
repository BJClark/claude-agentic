"""Stdlib-only YAML frontmatter parser for Agent Skills (SKILL.md).

Supports the subset of YAML used by the agentskills.io specification and
legacy Claude Code skills:
- Single-line scalar values (unquoted, single-quoted, double-quoted)
- Folded and literal block scalars (>, >-, |, |-)
- Flat nested string maps (e.g. metadata:) and simple lists/nested blocks
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ParsedSkill:
    path: Path
    folder: str
    raw: str
    frontmatter_raw: str = ""
    frontmatter: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    parse_errors: list[str] = field(default_factory=list)


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        inner = value[1:-1]
        return inner.replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == "'" and value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def _strip_inline_comment(value: str) -> str:
    """Remove unquoted trailing YAML comment (# ...)."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(value):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or value[idx - 1].isspace():
                return value[:idx].rstrip()
    return value.rstrip()


def parse_frontmatter_yaml(text: str) -> tuple[dict[str, Any], list[str]]:
    """Parse a restricted YAML mapping from frontmatter text."""
    lines = text.splitlines()
    data: dict[str, Any] = {}
    errors: list[str] = []
    i = 0

    while i < len(lines):
        raw_line = lines[i]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        if raw_line[0].isspace():
            errors.append(f"Unexpected indentation at frontmatter line {i + 1}: {raw_line!r}")
            i += 1
            continue

        if ":" not in raw_line:
            errors.append(f"Missing ':' at frontmatter line {i + 1}: {raw_line!r}")
            i += 1
            continue

        key, rest = raw_line.split(":", 1)
        key = key.strip()
        if not key:
            errors.append(f"Empty key at frontmatter line {i + 1}")
            i += 1
            continue

        if key in data:
            errors.append(f"Duplicate frontmatter key: '{key}'")

        val_part = _strip_inline_comment(rest.strip())

        if val_part in (">", ">-", "|", "|-"):
            fold = val_part.startswith(">")
            block_lines: list[str] = []
            i += 1
            base_indent: int | None = None
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    block_lines.append("")
                    i += 1
                    continue
                indent = len(nxt) - len(nxt.lstrip(" "))
                if indent == 0:
                    break
                if base_indent is None:
                    base_indent = indent
                block_lines.append(nxt[base_indent:].rstrip())
                i += 1
            # Trim trailing empty lines
            while block_lines and block_lines[-1] == "":
                block_lines.pop()
            if fold:
                paragraphs: list[str] = []
                cur: list[str] = []
                for bl in block_lines:
                    if bl == "":
                        if cur:
                            paragraphs.append(" ".join(cur))
                            cur = []
                    else:
                        cur.append(bl.strip())
                if cur:
                    paragraphs.append(" ".join(cur))
                data[key] = "\n\n".join(paragraphs)
            else:
                data[key] = "\n".join(block_lines)
            continue

        if val_part == "":
            # Nested mapping or list (e.g. metadata:, hooks:)
            nested_lines: list[tuple[int, str]] = []
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip() or nxt.lstrip().startswith("#"):
                    i += 1
                    continue
                indent = len(nxt) - len(nxt.lstrip(" "))
                if indent == 0:
                    break
                nested_lines.append((indent, nxt))
                i += 1

            if not nested_lines:
                data[key] = ""
                continue

            first_indent = min(ind for ind, _ in nested_lines)
            first_content = nested_lines[0][1].strip()
            if first_content.startswith("- "):
                items = [ln.strip()[2:].strip() for ind, ln in nested_lines if ind == first_indent and ln.strip().startswith("- ")]
                data[key] = [_strip_quotes(item) for item in items]
            else:
                mapping: dict[str, Any] = {}
                for ind, ln in nested_lines:
                    if ind == first_indent:
                        sub = ln.strip()
                        if ":" in sub:
                            sk, sr = sub.split(":", 1)
                            mapping[sk.strip()] = _strip_quotes(_strip_inline_comment(sr.strip()))
                        else:
                            errors.append(f"Invalid nested entry under '{key}': {sub!r}")
                    else:
                        # Deeper nesting (e.g. legacy hooks:); record placeholder without crashing
                        mapping.setdefault("_nested", []).append(ln.strip())
                data[key] = mapping
            continue

        data[key] = _strip_quotes(val_part)
        i += 1

    return data, errors


def parse_skill_file(path: Path) -> ParsedSkill:
    raw = path.read_text(encoding="utf-8")
    folder = path.parent.name
    parsed = ParsedSkill(path=path, folder=folder, raw=raw)

    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        parsed.parse_errors.append("Missing opening YAML frontmatter delimiter '---'")
        parsed.body = raw
        return parsed

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break

    if end_idx is None:
        parsed.parse_errors.append("Missing closing YAML frontmatter delimiter '---'")
        parsed.body = raw
        return parsed

    parsed.frontmatter_raw = "\n".join(lines[1:end_idx])
    parsed.body = "\n".join(lines[end_idx + 1 :])
    fm, errs = parse_frontmatter_yaml(parsed.frontmatter_raw)
    parsed.frontmatter = fm
    parsed.parse_errors.extend(errs)
    return parsed


def discover_skill_paths(skills_dir: Path) -> list[Path]:
    """Discover SKILL.md files under skills_dir and sibling plugins/*/skills/."""
    found: list[Path] = list(skills_dir.glob("*/SKILL.md"))
    plugins_dir = skills_dir.parent / "plugins"
    if skills_dir.name == "skills" and plugins_dir.is_dir():
        found.extend(plugins_dir.glob("*/skills/*/SKILL.md"))
    found.sort(key=lambda p: (p.parent.name, str(p)))
    return found


def load_skills(skills_dir: Path) -> list[ParsedSkill]:
    return [parse_skill_file(p) for p in discover_skill_paths(skills_dir)]
