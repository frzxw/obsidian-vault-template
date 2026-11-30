#!/usr/bin/env python3
"""Lint an agent-managed Obsidian vault against its own rulebook.

Checks (stdlib only, run from the vault root):

1. Every typed note uses a `type` from the closed schema (System/Schema.md).
2. Enum properties (status, period, category, kind, severity, priority)
   stay inside their allowed values.
3. Required properties per type are present.
4. Tags come only from the closed registry (System/Tags.md).
5. No secret-shaped strings anywhere in the vault.
6. Wikilinks in note bodies resolve to a real note (warning only).
7. Orphan notes are reported (warning only).

Files without frontmatter are skipped when they are known prose documents
(README, AGENTS, conventions, GitHub health files, and similar).

Exit code: 1 when any error is found, 0 otherwise. Warnings never fail.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SKIP_PREFIXES = (".git/", ".github/", ".obsidian/", "Attachments/")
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
    checked = 0

    for path in md_files:
        rel = str(path.relative_to(ROOT))
        text = path.read_text(encoding="utf-8", errors="replace")

        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: possible secret matched pattern {pattern.pattern[:40]}...")

        props = parse_frontmatter(text)
        if props is None:
            if rel not in SKIP_FILES:
                warnings.append(f"{rel}: no frontmatter (skipped type checks)")
            continue
        if "type" not in props:
            if rel not in SKIP_FILES:
                warnings.append(f"{rel}: frontmatter without a type")
            continue

        checked += 1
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

        if not rel.startswith(TEMPLATE_PREFIX):
            for req in REQUIRED.get(ntype, []):
                if req not in props:
                    errors.append(f"{rel}: type {ntype} is missing required property '{req}'")

        for tag in parse_list(props.get("tags", "")):
            if tag and tag not in registry:
                errors.append(f"{rel}: tag '{tag}' is not registered in System/Tags.md")

        if not rel.startswith(TEMPLATE_PREFIX) and rel != "System/Schema.md":
            body = text.split("---", 2)[-1]
            links = re.findall(r"\[\[([^\]|#]+)", body)
            links += re.findall(r"\[\[([^\]|#]+)", " ".join(props.values()))
            for link in links:
                target = link.strip()
                resolved = (
                    target in note_names
                    or Path(target).stem in note_names
                    or target in all_files
                    or f"{target}.md" in all_files
                )
                if target and not resolved:
                    warnings.append(f"{rel}: unresolved wikilink [[{link}]]")
            if not links and ntype not in {"daily", "moc", "dashboard"}:
                warnings.append(f"{rel}: orphan note (no outgoing wikilinks)")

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
