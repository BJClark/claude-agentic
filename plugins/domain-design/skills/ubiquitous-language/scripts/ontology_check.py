"""Gate 1 for the glossary and decision log: is every file well formed?

Standard library only. Reads glossary scheme files (research/glossary/*.yml),
the glossary index (index.yml), and decision records (research/decisions/*.md),
and validates them against ../ontology/taxonomy.schema.json.

The YAML reader accepts the subset described in references/ontology-contract.md
(block mappings and sequences, flow lists, quoted and plain scalars, | and >
block scalars). Anything outside it is reported as an error rather than guessed.
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "..", "ontology", "taxonomy.schema.json")

MADR_REQUIRED_SECTIONS = ["Context and Problem Statement", "Decision Outcome"]


class YamlError(Exception):
    def __init__(self, line, message):
        super().__init__(f"line {line}: {message}")
        self.line = line


# ---------------------------------------------------------------- YAML subset

def _is_skippable(raw):
    stripped = raw.strip()
    return stripped == "" or stripped.startswith("#")


def _indent_of(raw, lineno):
    prefix = raw[: len(raw) - len(raw.lstrip(" \t"))]
    if "\t" in prefix:
        raise YamlError(lineno, "tab in indentation")
    return len(prefix)


def _find_colon(text):
    """Index of the mapping colon in text, or -1. Ignores colons inside quotes."""
    quote = None
    for j, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'" and (j == 0 or text[j - 1] in " [,"):
            quote = ch
        elif ch == "#" and j > 0 and text[j - 1] == " ":
            return -1
        elif ch == ":" and (j == len(text) - 1 or text[j + 1] == " "):
            return j
    return -1


def _strip_comment(text):
    quote = None
    for j, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'" and (j == 0 or text[j - 1] in " [,"):
            quote = ch
        elif ch == "#" and (j == 0 or text[j - 1] == " "):
            return text[:j].rstrip()
    return text.rstrip()


def _unquote(text, lineno):
    if text[0] == '"':
        if len(text) < 2 or not text.endswith('"'):
            raise YamlError(lineno, f"unterminated double-quoted string: {text}")
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise YamlError(lineno, f"bad double-quoted string: {exc}")
    if len(text) < 2 or not text.endswith("'"):
        raise YamlError(lineno, f"unterminated single-quoted string: {text}")
    return text[1:-1].replace("''", "'")


def _split_flow(inner, lineno):
    items, buf, quote = [], "", None
    for ch in inner:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'" and buf.strip() == "":
            quote = ch
            buf += ch
        elif ch == ",":
            items.append(buf.strip())
            buf = ""
        elif ch in "[]{}":
            raise YamlError(lineno, "nested flow collections are not supported")
        else:
            buf += ch
    if quote:
        raise YamlError(lineno, "unterminated quote in flow list")
    if buf.strip():
        items.append(buf.strip())
    elif items:
        raise YamlError(lineno, "trailing comma in flow list")
    return items


def _scalar(text, lineno):
    text = _strip_comment(text).strip()
    if text == "" or text in ("~", "null"):
        return None
    if text[0] in "&*!|>%@`":
        raise YamlError(lineno, f"unsupported YAML syntax: {text}")
    if text == "{}":
        return {}
    if text[0] == "{":
        raise YamlError(lineno, "flow mappings are not supported; use a block mapping")
    if text[0] == "[":
        if not text.endswith("]"):
            raise YamlError(lineno, f"unterminated flow list: {text}")
        return [_scalar(item, lineno) for item in _split_flow(text[1:-1], lineno)]
    if text[0] in "\"'":
        return _unquote(text, lineno)
    if _find_colon(text) != -1:
        raise YamlError(lineno, f"plain value contains ': ' (quote it): {text}")
    if text in ("true", "false"):
        return text == "true"
    return text


class _Reader:
    def __init__(self, text, first_line=1):
        self.lines = text.split("\n")
        self.first_line = first_line

    def lineno(self, i):
        return i + self.first_line

    def next_content(self, i):
        while i < len(self.lines) and _is_skippable(self.lines[i]):
            i += 1
        return i

    def parse(self):
        i = self.next_content(0)
        if i >= len(self.lines):
            return None
        if self.lines[i].strip() == "---":
            i = self.next_content(i + 1)
        indent = _indent_of(self.lines[i], self.lineno(i))
        value, i = self.block(i, indent)
        i = self.next_content(i)
        if i < len(self.lines):
            raise YamlError(self.lineno(i), "unexpected content (check indentation)")
        return value

    def block(self, i, indent):
        content = self.lines[i].strip()
        if content == "-" or content.startswith("- "):
            return self.sequence(i, indent)
        return self.mapping(i, indent)

    def _child(self, i, parent_indent, allow_same_indent_seq):
        j = self.next_content(i)
        if j >= len(self.lines):
            return None, j
        child_indent = _indent_of(self.lines[j], self.lineno(j))
        content = self.lines[j].strip()
        is_seq = content == "-" or content.startswith("- ")
        if child_indent > parent_indent:
            return self.block(j, child_indent)
        if allow_same_indent_seq and child_indent == parent_indent and is_seq:
            return self.sequence(j, child_indent)
        return None, j

    def block_scalar(self, i, header, parent_indent):
        style, chomp = header[0], header[1:].strip()
        if chomp not in ("", "-", "+"):
            raise YamlError(self.lineno(i - 1), f"unsupported block scalar header: {header}")
        collected, block_indent = [], None
        while i < len(self.lines):
            raw = self.lines[i]
            if raw.strip() == "":
                collected.append("")
                i += 1
                continue
            ind = _indent_of(raw, self.lineno(i))
            if ind <= parent_indent:
                break
            if block_indent is None:
                block_indent = ind
            if ind < block_indent:
                raise YamlError(self.lineno(i), "block scalar line is less indented than its first line")
            collected.append(raw[block_indent:])
            i += 1
        while collected and collected[-1] == "" and chomp != "+":
            collected.pop()
        if style == "|":
            text = "\n".join(collected)
        else:
            paragraphs, current = [], []
            for line in collected:
                if line == "":
                    paragraphs.append(" ".join(current))
                    current = []
                else:
                    current.append(line.strip())
            paragraphs.append(" ".join(current))
            text = "\n".join(paragraphs)
        if chomp != "-" and text:
            text += "\n"
        return text, i

    def _value_after_key(self, i, rest, indent):
        rest_clean = _strip_comment(rest).strip()
        if rest_clean == "":
            return self._child(i + 1, indent, allow_same_indent_seq=True)
        if rest_clean[0] in "|>":
            return self.block_scalar(i + 1, rest_clean, indent)
        return _scalar(rest, self.lineno(i)), i + 1

    def mapping(self, i, indent, first_override=None):
        result = {}
        first = True
        while True:
            i = self.next_content(i)
            if i >= len(self.lines):
                return result, i
            raw = self.lines[i]
            ind = _indent_of(raw, self.lineno(i))
            content = raw.strip() if not (first and first_override) else first_override
            if not (first and first_override):
                if ind < indent:
                    return result, i
                if ind > indent:
                    raise YamlError(self.lineno(i), "unexpected indentation (to wrap a long value, use '>' and indent the text)")
                if content == "-" or content.startswith("- "):
                    return result, i
                if content == "---":
                    raise YamlError(self.lineno(i), "multiple YAML documents are not supported")
            first = False
            colon = _find_colon(content)
            if colon == -1:
                raise YamlError(self.lineno(i), f"expected 'key: value', got: {content}")
            key = content[:colon].strip()
            if key and key[0] in "\"'":
                key = _unquote(key, self.lineno(i))
            if key in result:
                raise YamlError(self.lineno(i), f"duplicate key: {key}")
            result[key], i = self._value_after_key(i, content[colon + 1:], indent)

    def sequence(self, i, indent):
        result = []
        while True:
            i = self.next_content(i)
            if i >= len(self.lines):
                return result, i
            raw = self.lines[i]
            ind = _indent_of(raw, self.lineno(i))
            content = raw.strip()
            if ind < indent or not (content == "-" or content.startswith("- ")):
                if ind > indent:
                    raise YamlError(self.lineno(i), "unexpected indentation")
                return result, i
            if ind > indent:
                raise YamlError(self.lineno(i), "unexpected indentation")
            item = content[1:]
            body = item.lstrip(" ")
            item_indent = indent + 1 + (len(item) - len(body))
            body_clean = _strip_comment(body).strip()
            if body_clean == "":
                value, i = self._child(i + 1, indent, allow_same_indent_seq=False)
            elif body_clean.startswith("- ") or body_clean == "-":
                raise YamlError(self.lineno(i), "nested inline sequences are not supported")
            elif body_clean[0] not in "[\"'{" and _find_colon(body) != -1:
                value, i = self.mapping(i, item_indent, first_override=body)
            elif body_clean[0] in "|>":
                value, i = self.block_scalar(i + 1, body_clean, indent)
            else:
                value, i = _scalar(body, self.lineno(i)), i + 1
            result.append(value)


def parse_yaml(text, first_line=1):
    return _Reader(text, first_line).parse()


def split_frontmatter(text):
    """Return (frontmatter_text, body_text, body_first_line) or (None, text, 1)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text, 1
    for k in range(1, len(lines)):
        if lines[k].strip() == "---":
            return "\n".join(lines[1:k]), "\n".join(lines[k + 1:]), k + 2
    return None, text, 1


# ------------------------------------------------------- JSON Schema subset

class Validator:
    """The JSON Schema 2020-12 keywords taxonomy.schema.json uses, and no more."""

    def __init__(self, schema):
        self.root = schema

    def resolve(self, ref):
        if not ref.startswith("#/"):
            raise ValueError(f"only local $ref is supported: {ref}")
        node = self.root
        for part in ref[2:].split("/"):
            node = node[part]
        return node

    def errors(self, value, schema, path=""):
        if "$ref" in schema:
            yield from self.errors(value, self.resolve(schema["$ref"]), path)
            return
        where = path or "(top level)"
        if "const" in schema and value != schema["const"]:
            yield where, f"must be {schema['const']!r}, got {value!r}"
            return
        if "enum" in schema and value not in schema["enum"]:
            allowed = ", ".join(str(v) for v in schema["enum"])
            yield where, f"{value!r} is not one of: {allowed}"
            return
        expected = schema.get("type")
        if expected and not _type_ok(value, expected):
            yield where, f"must be {expected}, got {_type_name(value)} {value!r}"
            return
        if isinstance(value, str):
            if len(value.strip()) < schema.get("minLength", 0):
                yield where, "must not be empty"
            pattern = schema.get("pattern")
            if pattern and not re.search(pattern, value):
                yield where, f"{value!r} does not match {pattern}"
        if isinstance(value, list):
            if schema.get("uniqueItems"):
                seen = set()
                for item in value:
                    marker = json.dumps(item, sort_keys=True)
                    if marker in seen:
                        yield where, f"duplicate item {item!r}"
                    seen.add(marker)
            if "items" in schema:
                for k, item in enumerate(value):
                    yield from self.errors(item, schema["items"], f"{path}[{k}]")
        if isinstance(value, dict):
            props = schema.get("properties", {})
            for name in schema.get("required", []):
                if name not in value or value[name] is None:
                    yield _join(path, name), "missing required field"
            for name, item in value.items():
                if name in props:
                    if item is not None:
                        yield from self.errors(item, props[name], _join(path, name))
                elif schema.get("additionalProperties") is False:
                    yield _join(path, name), "unknown field (check spelling against the contract)"


def _join(path, name):
    return f"{path}.{name}" if path else name


def _type_name(value):
    if value is None:
        return "null"
    return {bool: "boolean", int: "integer", str: "string", list: "array", dict: "object"}.get(type(value), type(value).__name__)


def _type_ok(value, expected):
    names = expected if isinstance(expected, list) else [expected]
    actual = _type_name(value)
    return actual in names or (actual == "integer" and "number" in names)


# -------------------------------------------------------------- file checks

def classify(path):
    base = os.path.basename(path)
    parent = os.path.basename(os.path.dirname(os.path.abspath(path)))
    if base.endswith((".yml", ".yaml")):
        if base in ("index.yml", "index.yaml"):
            return "index"
        return "scheme"
    if base.endswith(".md") and base.lower() not in ("readme.md", "index.md"):
        if parent == "decisions":
            return "decision"
        with open(path, encoding="utf-8") as handle:
            head = handle.read(2000)
        front, _, _ = split_frontmatter(head + "\n---")
        if front and re.search(r"(?m)^kind:\s*decision\s*$", front):
            return "decision"
    return None


def check_scheme(data):
    problems = []
    scheme = data.get("scheme") if isinstance(data, dict) else None
    concepts = data.get("concepts") if isinstance(data, dict) else None
    if not isinstance(scheme, str) or not isinstance(concepts, list):
        return problems
    seen = {}
    for k, concept in enumerate(concepts):
        if not isinstance(concept, dict):
            continue
        cid = concept.get("id")
        if not isinstance(cid, str):
            continue
        where = f"concepts[{k}].id"
        if "/" in cid and cid.split("/", 1)[0] != scheme:
            problems.append((where, f"{cid!r} is not in scheme {scheme!r}; ids must start with '{scheme}/'"))
        if cid in seen:
            problems.append((where, f"duplicate id {cid!r} (also concepts[{seen[cid]}])"))
        seen.setdefault(cid, k)
    return problems


def check_decision(path, data, body):
    problems = []
    if isinstance(data, dict) and isinstance(data.get("id"), str):
        stem = os.path.splitext(os.path.basename(path))[0]
        if data["id"] != stem:
            problems.append(("id", f"{data['id']!r} must match the file name {stem!r}"))
    headings = {m.strip() for m in re.findall(r"(?m)^##\s+(.+?)\s*$", body)}
    for section in MADR_REQUIRED_SECTIONS:
        if section not in headings:
            problems.append(("body", f"missing MADR section '## {section}'"))
    return problems


def check_file(path, kind, validator):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    body = ""
    try:
        if kind == "decision":
            front, body, _ = split_frontmatter(text)
            if front is None:
                return [("frontmatter", "decision records need a '---' YAML frontmatter block")]
            data = parse_yaml(front, first_line=2)
        else:
            data = parse_yaml(text)
    except YamlError as exc:
        return [("yaml", str(exc))]
    if not isinstance(data, dict):
        return [("(top level)", "must be a YAML mapping")]
    problems = list(validator.errors(data, validator.resolve(f"#/$defs/{kind}")))
    if kind == "scheme":
        problems += check_scheme(data)
    if kind == "decision":
        problems += check_decision(path, data, body)
    return problems


def check_indexes(files):
    """Every scheme file sits in its directory's index.yml, and every listed file exists."""
    problems = {}
    by_dir = {}
    for path, kind in files:
        by_dir.setdefault(os.path.dirname(os.path.abspath(path)), []).append((path, kind))
    for directory, entries in by_dir.items():
        index = next((p for p, k in entries if k == "index"), None)
        if index is None:
            for name in ("index.yml", "index.yaml"):
                if os.path.isfile(os.path.join(directory, name)):
                    index = os.path.join(directory, name)
        schemes = [p for p, k in entries if k == "scheme"]
        if index is None:
            for path in schemes:
                problems.setdefault(path, []).append(("(file)", "not listed in an index.yml in its directory"))
            continue
        try:
            data = parse_yaml(open(index, encoding="utf-8").read())
        except YamlError:
            continue
        listed = {}
        for k, entry in enumerate((data or {}).get("schemes") or []):
            if isinstance(entry, dict) and isinstance(entry.get("file"), str):
                listed[entry["file"]] = (k, entry.get("scheme"))
        for name, (k, scheme) in listed.items():
            target = os.path.join(directory, name)
            if not os.path.isfile(target):
                problems.setdefault(index, []).append((f"schemes[{k}].file", f"{name!r} does not exist"))
                continue
            try:
                actual = (parse_yaml(open(target, encoding="utf-8").read()) or {}).get("scheme")
            except YamlError:
                continue
            if actual != scheme:
                problems.setdefault(index, []).append((f"schemes[{k}].scheme", f"{scheme!r} but {name} declares scheme {actual!r}"))
        for path in schemes:
            if os.path.basename(path) not in listed:
                problems.setdefault(path, []).append(("(file)", f"not listed in {os.path.basename(index)}"))
    return problems


def collect(paths):
    found = []
    for target in paths:
        if os.path.isfile(target):
            kind = classify(target)
            if kind:
                found.append((target, kind))
            continue
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            in_glossary = "glossary" in os.path.abspath(dirpath).split(os.sep)
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                if name.endswith((".yml", ".yaml")) and not in_glossary:
                    continue
                kind = classify(full)
                if kind:
                    found.append((full, kind))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ontology-check",
        description="Validate glossary schemes, the glossary index, and decision records.",
    )
    parser.add_argument("paths", nargs="+", help="files or directories (e.g. research/ or .jeff/)")
    parser.add_argument("--gate", choices=["1", "2", "all"], default="1",
                        help="1 = well formed (default); 2 = shapes and claims (SHACL/SPARQL)")
    args = parser.parse_args(argv)

    if args.gate == "2":
        print("ontology-check: Gate 2 (SHACL/SPARQL) is not available yet.", file=sys.stderr)
        return 2
    if args.gate == "all":
        print("ontology-check: Gate 2 is not available yet; running Gate 1 only.", file=sys.stderr)

    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        validator = Validator(json.load(handle))

    missing = [p for p in args.paths if not os.path.exists(p)]
    if missing:
        print("ontology-check: path not found (check the working directory): " + " ".join(missing))
        return 2

    files = collect(args.paths)
    if not files:
        print("ontology-check: no glossary or decision files found under: " + " ".join(args.paths))
        return 0

    failed = 0
    counts = {"scheme": 0, "index": 0, "decision": 0}
    index_problems = check_indexes(files)
    for path, kind in files:
        counts[kind] += 1
        problems = check_file(path, kind, validator) + index_problems.get(path, [])
        if problems:
            failed += 1
            for where, message in problems:
                print(f"{path}: {where}: {message}")

    summary = ", ".join(f"{n} {k}{('es' if k == 'index' else 's') if n != 1 else ''}" for k, n in counts.items() if n)
    if failed:
        print(f"Gate 1 FAILED: {failed} of {len(files)} files have problems ({summary}).")
        return 1
    print(f"Gate 1 passed: {len(files)} files well formed ({summary}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
