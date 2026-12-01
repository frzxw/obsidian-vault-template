#!/usr/bin/env python3
"""Lint an agent-managed Obsidian vault against its own rulebook.

Checks (stdlib only; run from the vault root, or pass --root DIR):

1. Every typed note uses a `type` from the closed schema. The machine
   schema is System/schema.yaml (canonical for machines); System/Schema.md
   is the human document, and the two must name the same types and
   properties (drift between them is an error).
2. Property names are validated against System/schema.yaml: the allowed
   set for a note is the shared properties plus its type's properties. An
   unknown property is an error. The deprecated singular names `tag`,
   `alias`, and `cssclass` are errors of their own (Obsidian 1.9 dropped
   them; the schema uses `tags`, `aliases`, `cssclasses`).
3. Enum properties stay inside the values System/schema.yaml allows for
   them, including the shared judgment enums (sensitivity, confidence,
   source-type, review).
4. Required properties per type are present. The required set comes from
   System/schema.yaml: a property is required when its entry says so.
   Conditionally required properties (a feature that is Waiting must name
   waiting-on) are checked against their condition.
5. Value formats follow System/schema.yaml: date properties hold
   YYYY-MM-DD, wikilink properties hold "[[Name]]", numeric properties
   parse as numbers.
6. Tags come only from the closed registry (System/Tags.md). The registry
   is parsed from the registry definition lines of that file, never from
   words that happen to be backticked in its prose.
7. Note content is written in English (conventions section 6): a body that
   uses three or more distinct Indonesian stopwords fails.
8. Typed notes keep the headings of their template (conventions section
   6): the required headings are read from the type's template file in
   System/Templates/ at runtime, and both the exact heading text and
   their order are checked. Headings that contain a Templater expression
   are rendered per note, so they are not part of the static contract.
   Types without a template are skipped.
9. Graph standard (conventions section 9): every content note links to at
   least one other note or is linked from one. Isolated notes fail. The
   graph is keyed by relative path, so two notes that share a file name
   in different folders stay separate nodes.
10. Reachability: every content note is findable from Home.md, NEXT
    SESSION PROMPT.md, or a map in Atlas/Maps/ by following wikilinks.
    The roots count by explicit path whether or not they carry
    frontmatter, and traversal passes through untyped notes too.
11. No secret-shaped strings anywhere in the vault.
12. Wikilinks in note bodies resolve to a real note (warning only).
13. Bases files carry the required `filters:` and `views:` structure.
14. Consumer fields resolve: every field referenced by a Views/*.base
    file (filters, order lists, `property:` values) or by a Dataview
    block in System/Queries.md is a schema property or a known built-in
    (file.*, rows.*, Dataview functions and units). Unknown fields fail.
15. Type coverage: every type has a template in System/Templates/, at
    least one filled example note outside System/, and a read surface
    (a Views/*.base filter or a query in System/Queries.md naming the
    type), unless System/schema.yaml waives that piece for the type.
16. Skill coverage: every skill in .agents/skills/ is named by at least
    one routine in .agents/scheduler/routines.yaml, or its SKILL.md
    carries a "Routines served: none (on-demand)" waiver with a reason.
    Every routine's skill exists on disk.

`--format json` prints the findings as a JSON array of objects with
file, level, and message fields instead of the text report.

Frontmatter is read with a small YAML-subset parser (no dependencies):
block-style and flow-style lists, quoted and plain scalars, dates kept as
strings, and one level of lists of maps (meeting attendees, for example).
Block-style lists are what Obsidian's Properties UI writes, so they must
parse; the previous line-regex parser read them as empty and silently
skipped the checks that depend on them.

Files without frontmatter are skipped when they are known prose documents
(README, AGENTS, conventions, GitHub health files, and similar). System/
files are infrastructure: schema, tag, and secret checks apply to them,
but required-property, template-heading, and graph checks do not (the
System/Memory/ notes are content and keep their required checks).

Exit code: 1 when any error is found, 0 otherwise. Warnings never fail.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SKIP_PREFIXES = (
    ".git/", ".github/", ".obsidian/", ".agents/", "Attachments/",
    # The linter's own tooling and its fixture vaults are not vault notes;
    # the fixtures hold deliberate violations and are linted by the tests
    # through --root instead.
    "tools/",
    # The sync deployment pack is repository tooling, not vault notes.
    "deploy/",
)
SKIP_FILES = {
    "README.md",
    "CHANGELOG.md",
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "LICENSE",
    "NEXT SESSION PROMPT.md",
    "System/conventions.md",
    "Atlas/Decisions/README.md",
}
TEMPLATE_PREFIX = "System/Templates/"
SYSTEM_PREFIX = "System/"
MEMORY_PREFIX = "System/Memory/"

# Types that must be connected to the graph (conventions section 9).
GRAPH_TYPES = {
    "project", "goal", "feature", "task", "habit", "adr", "decision", "bug",
    "meeting", "literature", "knowledge", "area", "person", "retro",
    "snippet", "log", "review",
}

# Distinctively Indonesian function words. Three or more distinct hits in one
# note body mark the note as not written in English (conventions section 6).
INDONESIAN_STOPWORDS = {
    "yang", "dan", "atau", "dengan", "untuk", "adalah", "tidak", "dalam",
    "pada", "dari", "oleh", "sebagai", "juga", "akan", "sudah", "belum",
    "saat", "ketika", "karena", "agar", "contoh", "catatan", "pemilik",
    "keputusan", "sesi", "jangan", "harus", "perlu", "bisa", "masuk",
    "lalu", "diberi", "tinggal", "semua", "setiap", "bila", "bagi",
}

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|secret|password)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']"),
]

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?)?$")

# Singular property names Obsidian 1.9 dropped, mapped to the plural the
# schema uses. Using one is an error with its own message.
DEPRECATED_PROPERTIES = {
    "tag": "tags",
    "alias": "aliases",
    "cssclass": "cssclasses",
}
WIKILINK_RE = re.compile(r"^\[\[[^\]]+\]\]$")
KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$")

errors: list[str] = []
warnings: list[str] = []


# ---------------------------------------------------------------------------
# YAML-subset frontmatter parser
#
# Values come back as str, list, or dict. Scalars are never converted:
# dates, numbers, and booleans stay strings, and the format checks below
# decide what each property may hold.
# ---------------------------------------------------------------------------

def _parse_double_quoted(raw: str) -> str:
    out: list[str] = []
    i = 1
    while i < len(raw):
        ch = raw[i]
        if ch == "\\" and i + 1 < len(raw):
            nxt = raw[i + 1]
            out.append({"n": "\n", "t": "\t"}.get(nxt, nxt))
            i += 2
            continue
        if ch == '"':
            break
        out.append(ch)
        i += 1
    return "".join(out)


def _parse_single_quoted(raw: str) -> str:
    out: list[str] = []
    i = 1
    while i < len(raw):
        ch = raw[i]
        if ch == "'":
            if i + 1 < len(raw) and raw[i + 1] == "'":
                out.append("'")
                i += 2
                continue
            break
        out.append(ch)
        i += 1
    return "".join(out)


def _split_flow(inner: str) -> list[str]:
    """Split a flow collection body on top-level commas."""
    parts: list[str] = []
    depth = 0
    quote: str | None = None
    current: list[str] = []
    i = 0
    while i < len(inner):
        ch = inner[i]
        if quote == '"':
            current.append(ch)
            if ch == "\\" and i + 1 < len(inner):
                current.append(inner[i + 1])
                i += 2
                continue
            if ch == '"':
                quote = None
        elif quote == "'":
            current.append(ch)
            if ch == "'":
                quote = None
        elif ch in "\"'":
            quote = ch
            current.append(ch)
        elif ch in "[{":
            depth += 1
            current.append(ch)
        elif ch in "]}":
            depth -= 1
            current.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
        i += 1
    if current:
        parts.append("".join(current))
    return [p.strip() for p in parts if p.strip() != ""]


def parse_value(raw: str):
    """Parse one inline YAML value: scalar, flow list, or flow map."""
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [parse_value(part) for part in _split_flow(inner)]
    if raw.startswith("{") and raw.endswith("}"):
        inner = raw[1:-1].strip()
        result: dict[str, object] = {}
        if inner:
            for part in _split_flow(inner):
                m = KEY_RE.match(part)
                if m:
                    result[m.group(1)] = parse_value(m.group(2) or "")
        return result
    if raw.startswith('"'):
        return _parse_double_quoted(raw)
    if raw.startswith("'"):
        return _parse_single_quoted(raw)
    return raw


def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _parse_sequence(lines: list[str], i: int, indent: int):
    items: list[object] = []
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        stripped = line.strip()
        if _indent_of(line) != indent or not (
            stripped.startswith("- ") or stripped == "-"
        ):
            break
        item_text = stripped[1:].strip()
        if not item_text:
            items.append("")
            i += 1
            continue
        m = KEY_RE.match(item_text)
        if m:
            # A list of maps: the first entry rides on the dash line, the
            # remaining entries follow on deeper-indented lines.
            entry: dict[str, object] = {}
            entry[m.group(1)] = parse_value(m.group(2) or "")
            i += 1
            while i < n:
                follow = lines[i]
                if not follow.strip():
                    i += 1
                    continue
                if _indent_of(follow) <= indent:
                    break
                m2 = KEY_RE.match(follow.strip())
                if not m2:
                    break
                entry[m2.group(1)] = parse_value(m2.group(2) or "")
                i += 1
            items.append(entry)
        else:
            items.append(parse_value(item_text))
            i += 1
    return items, i


def _parse_mapping(lines: list[str], i: int, indent: int):
    props: dict[str, object] = {}
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if _indent_of(line) < indent:
            break
        if _indent_of(line) > indent:
            i += 1
            continue
        m = KEY_RE.match(line.strip())
        if not m:
            i += 1
            continue
        key, inline = m.group(1), m.group(2)
        if inline is not None and inline.strip():
            props[key] = parse_value(inline)
            i += 1
            continue
        # No inline value: a block sequence, a nested mapping, or empty.
        j = i + 1
        while j < n and (
            not lines[j].strip() or lines[j].lstrip().startswith("#")
        ):
            j += 1
        if j < n:
            j_indent = _indent_of(lines[j])
            j_stripped = lines[j].strip()
            if j_indent > indent or (
                j_indent == indent
                and (j_stripped.startswith("- ") or j_stripped == "-")
            ):
                if j_stripped.startswith("- ") or j_stripped == "-":
                    value, i = _parse_sequence(lines, j, j_indent)
                    props[key] = value
                    continue
                value, i = _parse_mapping(lines, j, j_indent)
                props[key] = value
                continue
        props[key] = ""
        i += 1
    return props, i


def split_frontmatter(text: str):
    """Return (props, body), or (None, text) when there is no frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            props, _ = _parse_mapping(lines[1:idx], 0, 0)
            return props, "\n".join(lines[idx + 1:])
    return None, text


def scalar(props: dict, key: str) -> str:
    value = props.get(key)
    return value if isinstance(value, str) else ""


def as_list(props: dict, key: str) -> list:
    value = props.get(key)
    if isinstance(value, list):
        return value
    if isinstance(value, str) and value:
        return [value]
    return []


def iter_strings(value) -> list[str]:
    """Every string inside a parsed value, at any depth."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            out.extend(iter_strings(item))
        return out
    if isinstance(value, dict):
        out = []
        for item in value.values():
            out.extend(iter_strings(item))
        return out
    return []


def extract_links(props: dict, body: str) -> list[str]:
    text = body + "\n" + "\n".join(
        s for value in props.values() for s in iter_strings(value)
    )
    return [
        link.strip()
        for link in re.findall(r"\[\[([^\]|#]+)", text)
        if link.strip()
    ]


def strip_code(body: str) -> str:
    return re.sub(r"```.*?```", " ", body, flags=re.DOTALL)


# ---------------------------------------------------------------------------
# Schema, tag registry, and template contracts, all read from the vault
# itself so the linter enforces the documents the owner maintains.
# ---------------------------------------------------------------------------

class PropSpec:
    def __init__(self, kind: str, enum: set[str] | None = None,
                 required: bool = False, conditional: tuple | None = None):
        self.kind = kind  # string | date | wikilink | wikilink-list | list | number | bool
        self.enum = enum
        self.required = required
        self.conditional = conditional  # (property, value) that makes this one required


def _spec_from_description(name: str, desc: str) -> PropSpec:
    text = desc.strip()
    low = text.lower()
    enum = None
    kind = "string"
    if name == "tags":
        kind = "list"
    elif low.startswith("enum"):
        kind = "enum"
        enum = {v.strip() for v in re.findall(r"`([^`]+)`", text)}
    elif low.startswith("list[wikilink]"):
        kind = "wikilink-list"
    elif low.startswith("list"):
        kind = "list"
    elif low.startswith("wikilink"):
        kind = "wikilink"
    elif low.startswith("date"):
        kind = "date"
    elif low.startswith("number"):
        kind = "number"
    elif low.startswith("bool"):
        kind = "bool"
    conditional = None
    m = re.search(r"required when ([a-z0-9-]+) is `([^`]+)`", text)
    if m:
        conditional = (m.group(1), m.group(2))
    required = (
        conditional is None
        and "(optional" not in low
        and "(set when" not in low
    )
    return PropSpec(kind, enum, required, conditional)


def _table_rows(lines: list[str], section: str):
    """Yield the cell lists of a markdown table inside one ## section."""
    in_section = False
    for line in lines:
        if line.startswith("## "):
            in_section = line[3:].strip() == section
            continue
        if in_section and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            yield cells


def load_schema_md():
    """Parse System/Schema.md into shared specs and per-type specs.

    Schema.md is the human document. The linter validates notes against
    System/schema.yaml; this parse exists so the drift check can compare
    the names the two files carry.
    """
    schema_file = ROOT / "System" / "Schema.md"
    if not schema_file.exists():
        errors.append("System/Schema.md is missing; the schema is required.")
        return {}, {}
    lines = schema_file.read_text(encoding="utf-8").splitlines()

    shared: dict[str, PropSpec] = {}
    for cells in _table_rows(lines, "Shared properties"):
        if len(cells) < 2:
            continue
        m = re.match(r"^`([a-z0-9-]+)`$", cells[0])
        if m:
            shared[m.group(1)] = _spec_from_description(m.group(1), cells[1])

    types: dict[str, dict[str, PropSpec]] = {}
    for cells in _table_rows(lines, "Note types"):
        if len(cells) < 3:
            continue
        m = re.match(r"^`([a-z0-9-]+)`", cells[0])
        if not m:
            continue
        # The file location cell may itself contain | characters (the
        # review row lists Weekly|Monthly|Quarterly|Yearly), so the
        # properties are always the last cell of the row.
        props: dict[str, PropSpec] = {}
        for segment in cells[-1].split(" · "):
            sm = re.match(r"^`([a-z0-9-]+)`:\s*(.*)$", segment.strip())
            if sm:
                props[sm.group(1)] = _spec_from_description(
                    sm.group(1), sm.group(2)
                )
        types[m.group(1)] = props
    return shared, types


# Kinds as written in System/schema.yaml, mapped to the PropSpec kinds the
# format checks below use.
KIND_MAP = {
    "text": "string",
    "number": "number",
    "date": "date",
    "datetime": "datetime",
    "checkbox": "bool",
    "wikilink": "wikilink",
    "list of wikilink": "wikilink-list",
    "list of text": "list",
    "enum": "enum",
}


def parse_yaml_file(path: Path):
    """Parse a whole YAML-subset file (not frontmatter) into a dict."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    props, _ = _parse_mapping(lines, 0, 0)
    return props


def _spec_from_yaml(entry) -> PropSpec:
    if not isinstance(entry, dict):
        return PropSpec("string")
    kind = KIND_MAP.get(scalar(entry, "kind"), "string")
    enum = None
    if kind == "enum":
        values = entry.get("values")
        enum = (
            {v for v in values if isinstance(v, str)}
            if isinstance(values, list)
            else set()
        )
    conditional = None
    req_if = entry.get("required-if")
    if isinstance(req_if, dict) and scalar(req_if, "property"):
        conditional = (scalar(req_if, "property"), scalar(req_if, "value"))
    return PropSpec(
        kind, enum, scalar(entry, "required") == "true", conditional
    )


def load_schema_yaml():
    """Parse System/schema.yaml: shared specs, per-type specs, waivers.

    schema.yaml is canonical for machines; it is read with the same
    YAML-subset parser as note frontmatter, so no dependency is added.
    """
    schema_file = ROOT / "System" / "schema.yaml"
    if not schema_file.exists():
        errors.append(
            "System/schema.yaml is missing; the machine-readable schema is required."
        )
        return {}, {}, {}
    data = parse_yaml_file(schema_file)
    shared: dict[str, PropSpec] = {}
    raw_shared = data.get("shared")
    if isinstance(raw_shared, dict):
        for name, entry in raw_shared.items():
            shared[name] = _spec_from_yaml(entry)
    types: dict[str, dict[str, PropSpec]] = {}
    waivers: dict[str, dict[str, str]] = {}
    raw_types = data.get("types")
    if isinstance(raw_types, dict):
        for tname, tentry in raw_types.items():
            props: dict[str, PropSpec] = {}
            if isinstance(tentry, dict):
                raw_props = tentry.get("properties")
                if isinstance(raw_props, dict):
                    for pname, pentry in raw_props.items():
                        props[pname] = _spec_from_yaml(pentry)
                raw_waive = tentry.get("waive")
                if isinstance(raw_waive, dict):
                    waivers[tname] = {
                        k: v for k, v in raw_waive.items()
                        if isinstance(v, str) and v
                    }
            types[tname] = props
    return shared, types, waivers


def check_schema_drift(md_shared, md_types, y_shared, y_types):
    """Schema.md (human) and schema.yaml (machine) must agree on the type
    names and property names they carry. Any disagreement is drift."""
    def drift(scope: str, md_names: set, y_names: set):
        errors.append(
            f"System/schema.yaml: drift with System/Schema.md in {scope}: "
            f"only in Schema.md: {sorted(md_names - y_names)}, "
            f"only in schema.yaml: {sorted(y_names - md_names)}"
        )

    if set(md_shared) != set(y_shared):
        drift("shared properties", set(md_shared), set(y_shared))
    if set(md_types) != set(y_types):
        drift("note types", set(md_types), set(y_types))
    for tname in sorted(set(md_types) & set(y_types)):
        if set(md_types[tname]) != set(y_types[tname]):
            drift(
                f"properties of type {tname}",
                set(md_types[tname]),
                set(y_types[tname]),
            )


def load_tag_registry() -> set[str]:
    """Read only the registry definition lines of System/Tags.md.

    A tag is registered by a line that holds nothing but backticked tags
    separated by middle dots, or by the first cell of a table row. Words
    backticked inside prose rules are not registrations.
    """
    tags_file = ROOT / "System" / "Tags.md"
    if not tags_file.exists():
        errors.append("System/Tags.md is missing; the tag registry is required.")
        return set()
    registry: set[str] = set()
    for line in tags_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        m = re.match(r"^\|\s*`([a-z0-9-]+)`\s*\|", stripped)
        if m:
            registry.add(m.group(1))
            continue
        # A definition line holds nothing but backticked tags, middle
        # dots, and whitespace (the list may wrap across two lines, so a
        # trailing dot is fine). Prose lines keep other words and fail
        # this test, which is what keeps the registry closed.
        residue = re.sub(r"`[a-z0-9-]+`|·", "", stripped).strip()
        if stripped and not residue:
            registry.update(re.findall(r"`([a-z0-9-]+)`", stripped))
    return registry


def load_template_headings() -> dict[str, dict[str, list[str]]]:
    """Map each type to {template file name: [static ## headings]}."""
    result: dict[str, dict[str, list[str]]] = {}
    template_dir = ROOT / "System" / "Templates"
    if not template_dir.exists():
        return result
    for path in sorted(template_dir.glob("*.md")):
        props, body = split_frontmatter(
            path.read_text(encoding="utf-8", errors="replace")
        )
        if not props:
            continue
        ntype = scalar(props, "type")
        if not ntype or "<%" in ntype:
            continue
        headings = [
            line[3:].strip()
            for line in body.splitlines()
            if line.startswith("## ") and "<%" not in line
        ]
        result.setdefault(ntype, {})[path.name] = headings
    return result


def required_headings_for(ntype: str, props: dict, templates) -> list[str] | None:
    files = templates.get(ntype)
    if not files:
        return None
    if len(files) == 1:
        return next(iter(files.values()))
    # The review type has two templates; the period picks which one binds.
    if scalar(props, "period") == "weekly":
        for name, headings in files.items():
            if "weekly" in name:
                return headings
    for name, headings in files.items():
        if "weekly" not in name:
            return headings
    return next(iter(files.values()))


# ---------------------------------------------------------------------------
# Consumer lint: fields referenced by Bases views and Dataview queries
# must resolve to schema properties or known built-ins.
# ---------------------------------------------------------------------------

# Dataview and Bases words that are not schema properties: implicit
# objects, query keywords, function names, and duration units.
NON_FIELD_WORDS = {
    "file", "rows", "key", "today",
    "days", "weeks", "months", "years", "hours", "minutes", "seconds",
    "table", "list", "task", "calendar", "from", "where", "sort", "group",
    "by", "asc", "desc", "limit", "flatten", "as", "and", "or", "not",
    "without", "date", "dur", "length", "any", "all", "none", "contains",
    "startswith", "endswith", "round", "floor", "ceil", "min", "max",
    "sum", "avg", "join", "map", "filter", "true", "false", "null",
    "this", "string", "number", "object", "choice", "default", "meta",
    "extract", "dateformat", "typeof",
}

IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")


def expression_fields(expr: str, known: set[str]) -> list[str]:
    """Field names in one expression that resolve to nothing known.

    Quoted strings are stripped first. Dotted chains (file.*, rows.*)
    are built-in access, names followed by a parenthesis are function
    calls, and one-letter names are lambda parameters; none of those
    are field references.
    """
    expr = re.sub(r'"[^"]*"|\'[^\']*\'', " ", expr)
    unknown: list[str] = []
    for m in IDENT_RE.finditer(expr):
        name = m.group(0)
        before = expr[m.start() - 1] if m.start() > 0 else ""
        after = expr[m.end()] if m.end() < len(expr) else ""
        if before == "." or after == ".":
            continue
        if after == "(":
            continue
        if len(name) == 1:
            continue
        if name.lower() in NON_FIELD_WORDS:
            continue
        if name not in known:
            unknown.append(name)
    return unknown


def base_field_references(text: str, known: set[str]) -> list[str]:
    """Unknown fields referenced by one Bases file.

    Field references live in three places: filter expressions (list
    items under a `filters:` key), `order:` list items, and `property:`
    values. View names, group-order values, and directions are values,
    not fields, and are not read as references.
    """
    unknown: list[str] = []
    active: tuple[str, int] | None = None  # (kind, key indent)
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        stripped = raw.strip()
        prop = re.match(r"^property:\s*(\S+)\s*$", stripped)
        if prop:
            unknown.extend(expression_fields(prop.group(1), known))
            continue
        key = re.match(r"^(filters|order):\s*$", stripped)
        if key:
            active = (key.group(1), indent)
            continue
        is_item = stripped.startswith("- ")
        if active and is_item and indent > active[1]:
            unknown.extend(expression_fields(stripped[2:], known))
            continue
        if not is_item and indent <= (active[1] if active else -1):
            active = None
    return unknown


def dataview_field_references(text: str, known: set[str]) -> list[str]:
    """Unknown fields referenced by the Dataview blocks of one file."""
    unknown: list[str] = []
    for block in re.findall(r"```dataview\n(.*?)```", text, flags=re.DOTALL):
        unknown.extend(expression_fields(block, known))
    return unknown


# ---------------------------------------------------------------------------
# Coverage: types, templates, examples, read surfaces, skills, routines
# ---------------------------------------------------------------------------

def check_coverage(type_specs, waivers, templates, parsed):
    """Every type carries a template, an example, and a read surface,
    unless System/schema.yaml waives that piece for the type."""
    examples: dict[str, list[str]] = {}
    for rel, (props, _body) in parsed.items():
        if rel.startswith(SYSTEM_PREFIX):
            continue
        examples.setdefault(scalar(props, "type"), []).append(rel)

    surface_texts: list[str] = []
    for base in sorted(ROOT.rglob("*.base")):
        rel = str(base.relative_to(ROOT))
        if any(rel.startswith(s) for s in SKIP_PREFIXES):
            continue
        surface_texts.append(base.read_text(encoding="utf-8", errors="replace"))
    queries_file = ROOT / "System" / "Queries.md"
    if queries_file.exists():
        surface_texts.append(
            queries_file.read_text(encoding="utf-8", errors="replace")
        )
    surfaces: set[str] = set()
    for text in surface_texts:
        surfaces.update(re.findall(r'type\s*==?\s*"([a-z0-9-]+)"', text))

    for tname in sorted(type_specs):
        waived = waivers.get(tname, {})
        if "template" not in waived and tname not in templates:
            errors.append(
                f"System/schema.yaml: coverage: type '{tname}' has no "
                "template in System/Templates/ and no waiver in "
                "System/schema.yaml"
            )
        if "example" not in waived and not examples.get(tname):
            errors.append(
                f"System/schema.yaml: coverage: type '{tname}' has no "
                "example note outside System/ and no waiver in "
                "System/schema.yaml"
            )
        if "read-surface" not in waived and tname not in surfaces:
            errors.append(
                f"System/schema.yaml: coverage: type '{tname}' has no "
                "read surface (no Views/*.base filter and no query in "
                "System/Queries.md names it) and no waiver in "
                "System/schema.yaml"
            )


def check_skills_and_routines():
    """Every skill is served by a routine or carries an on-demand
    waiver; every routine names a skill that exists on disk."""
    skills_dir = ROOT / ".agents" / "skills"
    if not skills_dir.is_dir():
        return
    skills = {
        p.parent.name: p for p in sorted(skills_dir.glob("*/SKILL.md"))
    }
    referenced: set[str] = set()
    routines_file = ROOT / ".agents" / "scheduler" / "routines.yaml"
    if routines_file.exists():
        current_id = ""
        for line in routines_file.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines():
            m = re.match(r"^\s*-\s*id:\s*(\S+)", line)
            if m:
                current_id = m.group(1)
                continue
            m = re.match(r"^\s*skill:\s*(\S+)", line)
            if m:
                skill = m.group(1).strip("\"'")
                referenced.add(skill)
                if skill not in skills:
                    errors.append(
                        ".agents/scheduler/routines.yaml: routine "
                        f"'{current_id}' names skill '{skill}', which has "
                        "no folder in .agents/skills/"
                    )
    waiver_head = "Routines served: none (on-demand)"
    for name, skill_md in skills.items():
        if name in referenced:
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        waived = any(
            line.startswith(waiver_head) and len(line) > len(waiver_head) + 3
            for line in text.splitlines()
        )
        if not waived:
            errors.append(
                f".agents/skills/{name}/SKILL.md: skill '{name}' is "
                "served by no routine in .agents/scheduler/routines.yaml "
                "and carries no 'Routines served: none (on-demand)' "
                "waiver with a reason"
            )


# ---------------------------------------------------------------------------
# Main pass
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    global ROOT
    parser = argparse.ArgumentParser(
        description="Lint an agent-managed Obsidian vault."
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Vault root to lint (default: the current directory).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format: the text report (default) or a JSON array "
        "of findings with file, level, and message fields.",
    )
    args = parser.parse_args(argv)
    if args.root:
        ROOT = Path(args.root).resolve()

    registry = load_tag_registry()
    md_shared, md_types = load_schema_md()
    shared_specs, type_specs, waivers = load_schema_yaml()
    if (ROOT / "System" / "schema.yaml").exists():
        check_schema_drift(md_shared, md_types, shared_specs, type_specs)
    else:
        # No machine schema: fall back to the human document so the
        # remaining checks still run (the missing file is itself an
        # error, recorded by load_schema_yaml).
        shared_specs, type_specs = md_shared, md_types
    known_types = set(type_specs)
    templates = load_template_headings()

    md_files = sorted(
        p for p in ROOT.rglob("*.md")
        if not any(str(p.relative_to(ROOT)).startswith(s) for s in SKIP_PREFIXES)
    )
    all_files = {
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*")
        if p.is_file() and not any(
            str(p.relative_to(ROOT)).startswith(s) for s in SKIP_PREFIXES
        )
    }
    stem_to_rels: dict[str, list[str]] = {}
    for path in md_files:
        stem_to_rels.setdefault(path.stem, []).append(
            str(path.relative_to(ROOT))
        )

    def resolve_note(target: str, from_rel: str) -> set[str]:
        """Resolve a wikilink target to note paths, by path then by name."""
        target = target.strip()
        found: set[str] = set()
        for candidate in (target, f"{target}.md"):
            if candidate in all_files and candidate.endswith(".md"):
                found.add(candidate)
        parent = str(Path(from_rel).parent)
        if parent != ".":
            candidate = f"{parent}/{target}.md"
            if candidate in all_files:
                found.add(candidate)
        if not found:
            found.update(stem_to_rels.get(Path(target).stem, []))
        return found

    def link_exists(target: str, from_rel: str) -> bool:
        target = target.strip()
        if resolve_note(target, from_rel):
            return True
        return target in all_files or f"{target}.md" in all_files

    checked = 0
    parsed: dict[str, tuple[dict, str]] = {}
    raw_links: dict[str, list[str]] = {}

    for path in md_files:
        rel = str(path.relative_to(ROOT))
        text = path.read_text(encoding="utf-8", errors="replace")

        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: possible secret matched pattern {pattern.pattern[:40]}...")

        props, body = split_frontmatter(text)
        raw_links[rel] = extract_links(props or {}, body)
        if props is None:
            # Imports are machine-owned and handoffs are plain session prose:
            # neither carries vault frontmatter by design.
            if rel not in SKIP_FILES and not rel.startswith(("Imports/", "Calendar/Handoffs/")):
                warnings.append(f"{rel}: no frontmatter (skipped type checks)")
            continue
        if "type" not in props:
            if rel not in SKIP_FILES and not rel.startswith("Calendar/Handoffs/"):
                warnings.append(f"{rel}: frontmatter without a type")
            continue

        checked += 1
        parsed[rel] = (props, body)
        ntype = scalar(props, "type")
        if ntype not in known_types:
            errors.append(f"{rel}: unknown type '{ntype}' (not in System/schema.yaml)")
            continue

        specs = dict(shared_specs)
        specs.update(type_specs.get(ntype, {}))
        in_template = rel.startswith(TEMPLATE_PREFIX)
        in_system = rel.startswith(SYSTEM_PREFIX)

        # Deprecated singular property names (Obsidian 1.9 dropped them).
        for key in props:
            if key in DEPRECATED_PROPERTIES:
                errors.append(
                    f"{rel}: deprecated property '{key}' (use "
                    f"'{DEPRECATED_PROPERTIES[key]}'; the singular form "
                    "was dropped in Obsidian 1.9)"
                )

        # Property names come from the schema only (audit A3).
        for key in props:
            if key in DEPRECATED_PROPERTIES:
                continue
            if key not in specs:
                errors.append(
                    f"{rel}: unknown property '{key}' "
                    f"(not in System/schema.yaml for type {ntype})"
                )

        # Enum values, from the Schema tables (audit A4).
        for key, value in props.items():
            spec = specs.get(key)
            if spec and spec.enum and isinstance(value, str) and value:
                if value not in spec.enum:
                    errors.append(
                        f"{rel}: {key} '{value}' not in "
                        f"{sorted(spec.enum)} for type {ntype}"
                    )

        # Value formats (audit A4). Templates hold Templater expressions,
        # so format checks apply to real notes only.
        if not in_template:
            for key, value in props.items():
                spec = specs.get(key)
                if spec is None or value == "" or value is None:
                    continue
                if isinstance(value, str) and "<%" in value:
                    continue
                if spec.kind == "date":
                    if not isinstance(value, str) or not DATE_RE.match(value):
                        errors.append(
                            f"{rel}: {key} '{value}' is not a date in "
                            "YYYY-MM-DD form (System/schema.yaml)"
                        )
                elif spec.kind == "datetime":
                    if not isinstance(value, str) or not DATETIME_RE.match(value):
                        errors.append(
                            f"{rel}: {key} '{value}' is not a datetime in "
                            "ISO form (System/schema.yaml)"
                        )
                elif spec.kind == "wikilink":
                    if not isinstance(value, str) or not WIKILINK_RE.match(value):
                        errors.append(
                            f"{rel}: {key} '{value}' is not a wikilink "
                            "in [[Name]] form (System/schema.yaml)"
                        )
                elif spec.kind == "wikilink-list":
                    for item in as_list(props, key):
                        if isinstance(item, dict):
                            ok = any(
                                WIKILINK_RE.match(s)
                                for s in iter_strings(item)
                            )
                        else:
                            ok = isinstance(item, str) and bool(
                                WIKILINK_RE.match(item)
                            )
                        if not ok:
                            errors.append(
                                f"{rel}: {key} entry '{item}' is not a "
                                "wikilink in [[Name]] form (System/schema.yaml)"
                            )
                elif spec.kind == "number":
                    try:
                        float(value)  # type: ignore[arg-type]
                    except (TypeError, ValueError):
                        errors.append(
                            f"{rel}: {key} '{value}' is not a number "
                            "(System/schema.yaml)"
                        )

        # Required properties, from System/schema.yaml (audit A5), and
        # conditional requirements (audit A2). System registry files are
        # infrastructure and exempt, except the Memory notes.
        if not in_template and (not in_system or rel.startswith(MEMORY_PREFIX)):
            for key, spec in type_specs.get(ntype, {}).items():
                if spec.required and key not in props:
                    errors.append(
                        f"{rel}: type {ntype} is missing required property '{key}'"
                    )
                if spec.conditional:
                    cond_prop, cond_value = spec.conditional
                    if scalar(props, cond_prop) == cond_value and not scalar(props, key):
                        errors.append(
                            f"{rel}: type {ntype} with {cond_prop} "
                            f"'{cond_value}' is missing required property '{key}'"
                        )

        for tag in as_list(props, "tags"):
            if tag and tag not in registry:
                errors.append(f"{rel}: tag '{tag}' is not registered in System/Tags.md")

        # Language standard: English only (conventions section 6).
        words = set(re.findall(r"[a-z]+", strip_code(body).lower()))
        hits = words & INDONESIAN_STOPWORDS
        if len(hits) >= 3:
            errors.append(
                f"{rel}: content does not read as English "
                f"(Indonesian stopwords found: {', '.join(sorted(hits))})"
            )

        if not in_template and not in_system and rel != "System/Schema.md":
            for link in extract_links(props, body):
                if not link_exists(link, rel):
                    warnings.append(f"{rel}: unresolved wikilink [[{link}]]")

        # Template contract: the template's headings survive, in order,
        # with their exact text (conventions section 6, audit A10).
        if not in_template and not in_system:
            required = required_headings_for(ntype, props, templates)
            if required:
                note_headings = [
                    line[3:].strip()
                    for line in body.splitlines()
                    if line.startswith("## ")
                ]
                missing = [h for h in required if h not in note_headings]
                for heading in missing:
                    errors.append(
                        f"{rel}: type {ntype} is missing its template heading '{heading}'"
                    )
                if not missing:
                    sequence = [h for h in note_headings if h in required]
                    if sequence != required:
                        errors.append(
                            f"{rel}: type {ntype} headings are out of "
                            "template order (conventions section 6)"
                        )

    # Link graph, keyed by relative path (audit A8). Links are read from
    # every markdown file, typed or not, so traversal and degree counts
    # see the whole vault.
    edges: dict[str, set[str]] = {}
    degree: dict[str, int] = {rel: 0 for rel in raw_links}
    for rel, links in raw_links.items():
        targets: set[str] = set()
        for link in links:
            targets.update(resolve_note(link, rel))
        targets.discard(rel)
        edges[rel] = targets
        degree[rel] = degree.get(rel, 0) + len(targets)
        for target in targets:
            degree[target] = degree.get(target, 0) + 1

    # Graph standard: no isolated content notes (conventions section 9).
    for rel, (props, body) in parsed.items():
        if rel.startswith((TEMPLATE_PREFIX, SYSTEM_PREFIX)) or rel.startswith("Inbox/"):
            continue
        if scalar(props, "type") in GRAPH_TYPES and degree.get(rel, 0) == 0:
            errors.append(
                f"{rel}: isolated note (type {scalar(props, 'type')} has no link to or from any note)"
            )

    # Judgment metadata pairs and uniqueness (conventions section 6).
    seen_ids: dict[str, str] = {}
    for rel, (props, body) in parsed.items():
        if rel.startswith(TEMPLATE_PREFIX):
            continue
        nid = props.get("id")
        if isinstance(nid, str) and nid:
            if nid in seen_ids:
                errors.append(f"{rel}: duplicate id '{nid}' (also in {seen_ids[nid]})")
            seen_ids[nid] = rel
        if as_list(props, "verified") and not scalar(props, "verified-at"):
            warnings.append(
                f"{rel}: 'verified' is set but 'verified-at' is missing; record when it was verified"
            )
        if scalar(props, "type") == "memory":
            start, end = scalar(props, "valid-as-of"), scalar(props, "valid-until")
            if start and end and end < start:
                errors.append(f"{rel}: valid-until {end} is before valid-as-of {start}")

    # Provenance: an agent-written note names its model (conventions section 5).
    for rel, (props, body) in parsed.items():
        if scalar(props, "generated") and not scalar(props, "model"):
            warnings.append(
                f"{rel}: provenance incomplete, 'generated' is set but 'model' is missing"
            )

    # Reachability: every content note is findable from the hub layer
    # (Home, a MOC, or the handoff prompt) by following wikilinks
    # (conventions section 9). The roots are named by explicit path and
    # count whether or not they carry frontmatter (audit A7); traversal
    # passes through untyped notes too. Calendar, Inbox, Imports, and
    # System notes are exempt as targets.
    roots = {
        rel
        for rel in raw_links
        if rel in ("Home.md", "NEXT SESSION PROMPT.md")
        or rel.startswith("Atlas/Maps/")
    }
    reachable = set(roots)
    stack = list(roots)
    while stack:
        current = stack.pop()
        for nxt in edges.get(current, set()):
            if nxt not in reachable:
                reachable.add(nxt)
                stack.append(nxt)
    for rel, (props, body) in parsed.items():
        if rel.startswith(("Calendar/", "Inbox/", "Imports/", SYSTEM_PREFIX)):
            continue
        if scalar(props, "type") in GRAPH_TYPES and rel not in reachable:
            warnings.append(
                f"{rel}: not reachable from Home, a MOC, or NEXT SESSION PROMPT "
                "(link it into its hub or relations)"
            )

    # Bases files: structure, plus every field they reference must
    # resolve to a schema property or a known built-in.
    known_fields = set(shared_specs)
    for props in type_specs.values():
        known_fields.update(props)
    base_files = sorted(
        p for p in ROOT.rglob("*.base")
        if not any(
            str(p.relative_to(ROOT)).startswith(s) for s in SKIP_PREFIXES
        )
    )
    for base in base_files:
        rel = str(base.relative_to(ROOT))
        content = base.read_text(encoding="utf-8", errors="replace")
        if "views:" not in content or "filters:" not in content:
            errors.append(f"{rel}: Bases file is missing 'filters:' or 'views:'")
        for field in base_field_references(content, known_fields):
            errors.append(
                f"{rel}: field '{field}' is not a schema property "
                "(System/schema.yaml) or a known built-in"
            )

    # The Dataview blocks of the query library follow the same rule.
    queries_file = ROOT / "System" / "Queries.md"
    if queries_file.exists():
        content = queries_file.read_text(encoding="utf-8", errors="replace")
        for field in dataview_field_references(content, known_fields):
            errors.append(
                f"System/Queries.md: field '{field}' is not a schema "
                "property (System/schema.yaml) or a known built-in"
            )

    check_coverage(type_specs, waivers, templates, parsed)
    check_skills_and_routines()

    if args.format == "json":
        candidates = set(all_files)
        candidates.update(
            str(p.relative_to(ROOT))
            for p in ROOT.rglob("*")
            if p.is_file()
            and str(p.relative_to(ROOT)).startswith(".agents/")
        )
        candidates.add("System/schema.yaml")
        findings = []
        for level, items in (("warning", warnings), ("error", errors)):
            for item in items:
                file, message = "", item
                for cand in sorted(candidates, key=len, reverse=True):
                    if item.startswith(cand + ": "):
                        file, message = cand, item[len(cand) + 2:]
                        break
                findings.append(
                    {"file": file, "level": level, "message": message}
                )
        print(json.dumps(findings, indent=2))
        return 1 if errors else 0

    print(f"Checked {checked} typed notes, {len(md_files)} markdown files.")
    for w in warnings:
        print(f"  warn: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s).")
        return 1
    print(f"PASS: 0 errors, {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
