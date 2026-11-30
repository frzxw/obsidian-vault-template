#!/usr/bin/env python3
"""Lint an agent-managed Obsidian vault against its own rulebook.

Checks (stdlib only, run from the vault root):

1. Every typed note uses a `type` from the closed schema (System/Schema.md).
2. Enum properties (status, period, category, kind, severity, priority)
   stay inside their allowed values.
3. Required properties per type are present.
4. Tags come only from the closed registry (System/Tags.md).
5. Note content is written in English (conventions section 6): a body that
   uses three or more distinct Indonesian stopwords fails.
6. Typed notes keep the headings of their template (conventions section 6):
   the template's `##` sections are a contract.
7. Graph standard (conventions section 9): every content note links to at
   least one other note or is linked from one. Isolated notes fail.
8. No secret-shaped strings anywhere in the vault.
9. Wikilinks in note bodies resolve to a real note (warning only).
10. Bases files carry the required `filters:` and `views:` structure.

Files without frontmatter are skipped when they are known prose documents
(README, AGENTS, conventions, GitHub health files, and similar). System/
files are infrastructure: schema, tag, and secret checks apply to them,
but template-heading and graph checks do not.

Exit code: 1 when any error is found, 0 otherwise. Warnings never fail.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SKIP_PREFIXES = (".git/", ".github/", ".obsidian/", ".agents/", "Attachments/")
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

KNOWN_TYPES = {
    "project", "goal", "feature", "task", "habit", "adr", "decision", "bug",
    "idea", "daily", "review", "meeting", "snippet", "literature", "knowledge",
    "log", "area", "person", "memory", "retro", "dashboard", "moc",
}

ENUMS = {
    ("project", "status"): {"active", "dormant", "archived"},
    ("goal", "status"): {"active", "achieved", "dropped", "someday"},
    ("feature", "status"): {"Unplanned", "Next", "Doing", "Waiting", "Done"},
    ("task", "status"): {"todo", "doing", "done", "cancelled"},
    ("habit", "status"): {"active", "paused", "retired"},
    ("adr", "status"): {"proposed", "accepted", "rejected", "superseded"},
    ("decision", "status"): {"pending", "accepted", "superseded"},
    ("bug", "status"): {"open", "fixed"},
    ("idea", "status"): {"new", "someday", "promoted", "dropped"},
    ("area", "status"): {"active", "dormant"},
    ("person", "status"): {"active", "dormant", "archived"},
    ("literature", "status"): {"to-read", "reading", "read", "reference"},
    ("review", "period"): {"weekly", "monthly", "quarterly", "annual"},
    ("memory", "category"): {"preferences", "thread", "person", "decision"},
    ("log", "category"): {"health", "finance", "training", "other"},
    ("knowledge", "kind"): {"concept", "statement", "question", "quote"},
    ("bug", "severity"): {"low", "medium", "high", "critical"},
    ("feature", "priority"): {"low", "medium", "high"},
    ("task", "priority"): {"low", "medium", "high"},
}

# Judgment metadata enums, valid on every type (conventions section 6).
GLOBAL_ENUMS = {
    "sensitivity": {"public", "internal", "private", "secret"},
    "confidence": {"low", "medium", "high"},
    "source-type": {"human-stated", "primary-source", "web", "agent-inference", "imported", "synthesized"},
}

REQUIRED = {
    "project": ["status"],
    "goal": ["status"],
    "feature": ["status", "project"],
    "task": ["status"],
    "habit": ["status"],
    "decision": ["date", "status"],
    "daily": ["date"],
    "review": ["date", "period"],
    "meeting": ["date"],
    "person": ["status"],
    "memory": ["category"],
    "log": ["date", "category", "metric", "value"],
}

# The `##` sections each type inherits from its template in System/Templates/.
# A note missing one has broken the template contract (conventions section 6).
REQUIRED_HEADINGS = {
    "project": ["Overview", "Goals", "Stack", "Architecture", "Milestones"],
    "feature": ["Subtasks", "Notes"],
    "adr": ["Context", "Decision", "Alternatives considered", "Consequences"],
    "decision": ["Context", "Decision", "Decision Owner", "Revisit Trigger"],
    "bug": ["Symptom", "Root cause", "Fix"],
    "meeting": ["Agenda", "Notes", "Decisions", "Action items"],
    "literature": ["Key claims", "My take"],
    "knowledge": ["Related"],
    "person": ["Context", "Notes"],
    "area": ["Standard to maintain", "Review rhythm"],
    "goal": ["Why", "Measure of success", "Linked projects"],
    "habit": ["The habit", "Tracking"],
    "log": ["Reading"],
    "daily": ["Focus today", "Log"],
}
REVIEW_HEADINGS_WEEKLY = ["Clear", "Review", "Reflect", "Handoff"]
REVIEW_HEADINGS_PERIOD = ["What changed", "Goals and areas", "Carry forward"]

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

errors: list[str] = []
warnings: list[str] = []


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    props: dict[str, str] = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([a-z0-9-]+):\s*(.*)$", line)
        if m:
            props[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return props


def parse_list(raw: str) -> list[str]:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [item.strip().strip('"').strip("'") for item in inner.split(",")]
    return [raw] if raw else []


def body_of(text: str) -> str:
    return text.split("---", 2)[-1] if text.startswith("---") else text


def strip_code(body: str) -> str:
    return re.sub(r"```.*?```", " ", body, flags=re.DOTALL)


def extract_links(props: dict[str, str], body: str) -> list[str]:
    links = re.findall(r"\[\[([^\]|#]+)", body)
    links += re.findall(r"\[\[([^\]|#]+)", " ".join(props.values()))
    return [link.strip() for link in links if link.strip()]


def load_tag_registry() -> set[str]:
    tags_file = ROOT / "System" / "Tags.md"
    if not tags_file.exists():
        errors.append("System/Tags.md is missing; the tag registry is required.")
        return set()
    return set(re.findall(r"`([a-z0-9-]+)`", tags_file.read_text(encoding="utf-8")))


def main() -> int:
    registry = load_tag_registry()
    md_files = sorted(
        p for p in ROOT.rglob("*.md")
        if not any(str(p.relative_to(ROOT)).startswith(s) for s in SKIP_PREFIXES)
    )
    note_names = {p.stem for p in md_files}
    all_files = {
        str(p.relative_to(ROOT))
        for p in ROOT.rglob("*")
        if p.is_file() and not any(
            str(p.relative_to(ROOT)).startswith(s) for s in SKIP_PREFIXES
        )
    }

    def resolve(target: str) -> str | None:
        if target in note_names:
            return target
        if Path(target).stem in note_names:
            return Path(target).stem
        if target in all_files or f"{target}.md" in all_files:
            return Path(target).stem
        return None

    checked = 0
    parsed: dict[str, tuple[dict[str, str], str, str]] = {}

    for path in md_files:
        rel = str(path.relative_to(ROOT))
        text = path.read_text(encoding="utf-8", errors="replace")

        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: possible secret matched pattern {pattern.pattern[:40]}...")

        props = parse_frontmatter(text)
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
        body = body_of(text)
        parsed[rel] = (props, body, path.stem)
        ntype = props["type"]
        if ntype not in KNOWN_TYPES:
            errors.append(f"{rel}: unknown type '{ntype}' (not in System/Schema.md)")
            continue

        for (etype, prop), allowed in ENUMS.items():
            if etype == ntype and prop in props and props[prop]:
                if props[prop] not in allowed:
                    errors.append(
                        f"{rel}: {prop} '{props[prop]}' not in {sorted(allowed)} for type {ntype}"
                    )

        for prop, allowed in GLOBAL_ENUMS.items():
            if prop in props and props[prop] and props[prop] not in allowed:
                errors.append(
                    f"{rel}: {prop} '{props[prop]}' not in {sorted(allowed)}"
                )

        if not rel.startswith(TEMPLATE_PREFIX):
            for req in REQUIRED.get(ntype, []):
                if req not in props:
                    errors.append(f"{rel}: type {ntype} is missing required property '{req}'")

        for tag in parse_list(props.get("tags", "")):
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

        in_system = rel.startswith(SYSTEM_PREFIX)
        if not rel.startswith(TEMPLATE_PREFIX) and not in_system and rel != "System/Schema.md":
            for link in extract_links(props, body):
                if resolve(link) is None:
                    warnings.append(f"{rel}: unresolved wikilink [[{link}]]")

        # Template contract: required headings survive (conventions section 6).
        if not rel.startswith(TEMPLATE_PREFIX) and not in_system:
            headings = [
                line.lstrip("#").strip().lower()
                for line in body.splitlines()
                if line.startswith("## ")
            ]
            required = list(REQUIRED_HEADINGS.get(ntype, []))
            if ntype == "review":
                required = (
                    REVIEW_HEADINGS_WEEKLY
                    if props.get("period") == "weekly"
                    else REVIEW_HEADINGS_PERIOD
                )
            for req in required:
                if not any(req.lower() in h for h in headings):
                    errors.append(
                        f"{rel}: type {ntype} is missing its template heading '{req}'"
                    )

    # Graph standard: no isolated content notes (conventions section 9).
    degree: dict[str, int] = {}
    for rel, (props, body, stem) in parsed.items():
        degree.setdefault(stem, 0)
        for link in extract_links(props, body):
            target = resolve(link)
            if target and target != stem:
                degree[stem] = degree.get(stem, 0) + 1
                degree[target] = degree.get(target, 0) + 1
    for rel, (props, body, stem) in parsed.items():
        if rel.startswith((TEMPLATE_PREFIX, SYSTEM_PREFIX)) or rel.startswith("Inbox/"):
            continue
        if props["type"] in GRAPH_TYPES and degree.get(stem, 0) == 0:
            errors.append(
                f"{rel}: isolated note (type {props['type']} has no link to or from any note)"
            )

    # Judgment metadata pairs and uniqueness (conventions section 6).
    seen_ids: dict[str, str] = {}
    for rel, (props, body, stem) in parsed.items():
        if rel.startswith(TEMPLATE_PREFIX):
            continue
        nid = props.get("id")
        if nid:
            if nid in seen_ids:
                errors.append(f"{rel}: duplicate id '{nid}' (also in {seen_ids[nid]})")
            seen_ids[nid] = rel
        if props.get("verified") and not props.get("verified-at"):
            warnings.append(
                f"{rel}: 'verified' is set but 'verified-at' is missing; record when it was verified"
            )
        if props.get("type") == "memory":
            start, end = props.get("valid-as-of"), props.get("valid-until")
            if start and end and end < start:
                errors.append(f"{rel}: valid-until {end} is before valid-as-of {start}")

    # Provenance: an agent-written note names its model (conventions section 5).
    for rel, (props, body, stem) in parsed.items():
        if props.get("generated") and not props.get("model"):
            warnings.append(
                f"{rel}: provenance incomplete, 'generated' is set but 'model' is missing"
            )

    # Reachability: every content note is findable from the hub layer
    # (Home, a MOC, or the handoff prompt) by following wikilinks
    # (conventions section 9). Calendar, Inbox, Imports, and System notes
    # are exempt as targets; traversal passes through every note.
    edges: dict[str, set[str]] = {}
    for rel, (props, body, stem) in parsed.items():
        targets = set()
        for link in extract_links(props, body):
            resolved = resolve(link)
            if resolved and resolved != stem:
                targets.add(resolved)
        edges[stem] = targets
    roots = [
        stem
        for rel, (props, body, stem) in parsed.items()
        if rel in ("Home.md", "NEXT SESSION PROMPT.md")
        or rel.startswith("Atlas/Maps/")
    ]
    reachable = set(roots)
    stack = list(roots)
    while stack:
        current = stack.pop()
        for nxt in edges.get(current, set()):
            if nxt not in reachable:
                reachable.add(nxt)
                stack.append(nxt)
    for rel, (props, body, stem) in parsed.items():
        if rel.startswith(("Calendar/", "Inbox/", "Imports/", SYSTEM_PREFIX)):
            continue
        if props.get("type") in GRAPH_TYPES and stem not in reachable:
            warnings.append(
                f"{rel}: not reachable from Home, a MOC, or NEXT SESSION PROMPT "
                "(link it into its hub or relations)"
            )

    for base in sorted(ROOT.rglob("*.base")):
        rel = str(base.relative_to(ROOT))
        content = base.read_text(encoding="utf-8", errors="replace")
        if "views:" not in content or "filters:" not in content:
            errors.append(f"{rel}: Bases file is missing 'filters:' or 'views:'")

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
