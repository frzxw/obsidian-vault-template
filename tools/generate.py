#!/usr/bin/env python3
"""Generate the vault's machine-readable artifacts from System/schema.yaml.

Outputs (stdlib only; run from the vault root, or pass --root DIR):

- .obsidian/types.json: Obsidian's property type registry. Every
  property in the schema (shared plus per-type, one name carrying one
  kind by schema discipline) mapped to the Obsidian property type its
  schema kind corresponds to.
- System/index.json: a machine-readable index for agents, one entry per
  markdown note with its path, type, status and summary when present,
  and its outgoing wikilink targets.

`--check` regenerates both payloads in memory and exits nonzero when a
committed file differs, printing which file drifted. CI runs the check
so the generated files can never quietly go stale.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint_vault  # noqa: E402  (frontmatter parser and schema loader)

# Schema kind to Obsidian property type. Obsidian has no wikilink
# property type; a single link is stored as text and a list of links
# as a list of text values.
OBSIDIAN_TYPES = {
    "text": "text",
    "number": "number",
    "date": "date",
    "datetime": "datetime",
    "checkbox": "checkbox",
    "wikilink": "text",
    "list of wikilink": "multitext",
    "list of text": "multitext",
    "enum": "text",
}

# Properties Obsidian registers under a dedicated type regardless of kind.
OBSIDIAN_SPECIAL = {
    "tags": "tags",
    "aliases": "aliases",
    "cssclasses": "aliases",
}


def build_types_json(root: Path) -> str:
    lint_vault.ROOT = root
    _shared, _types, _waivers = lint_vault.load_schema_yaml()
    if lint_vault.errors:
        raise SystemExit(
            "cannot generate: " + "; ".join(lint_vault.errors)
        )
    schema = lint_vault.parse_yaml_file(root / "System" / "schema.yaml")
    kinds: dict[str, str] = {}

    def collect(raw) -> None:
        if not isinstance(raw, dict):
            return
        for name, entry in raw.items():
            if isinstance(entry, dict):
                kind = lint_vault.scalar(entry, "kind")
                if kind and name not in kinds:
                    kinds[name] = kind

    collect(schema.get("shared"))
    raw_types = schema.get("types")
    if isinstance(raw_types, dict):
        for tentry in raw_types.values():
            if isinstance(tentry, dict):
                collect(tentry.get("properties"))
    registry = {
        name: OBSIDIAN_SPECIAL.get(name, OBSIDIAN_TYPES.get(kind, "text"))
        for name, kind in sorted(kinds.items())
    }
    return json.dumps({"types": registry}, indent=2, sort_keys=True) + "\n"


def build_index_json(root: Path) -> str:
    md_files = sorted(
        p for p in root.rglob("*.md")
        if not any(
            str(p.relative_to(root)).startswith(s)
            for s in lint_vault.SKIP_PREFIXES
        )
    )
    entries = []
    for path in md_files:
        rel = str(path.relative_to(root))
        text = path.read_text(encoding="utf-8", errors="replace")
        props, body = lint_vault.split_frontmatter(text)
        props = props or {}
        entry: dict[str, object] = {"path": rel}
        entry["type"] = lint_vault.scalar(props, "type") or None
        if lint_vault.scalar(props, "status"):
            entry["status"] = lint_vault.scalar(props, "status")
        if lint_vault.scalar(props, "summary"):
            entry["summary"] = lint_vault.scalar(props, "summary")
        entry["links"] = sorted(set(lint_vault.extract_links(props, body)))
        entries.append(entry)
    return json.dumps(entries, indent=2) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate .obsidian/types.json and System/index.json."
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Vault root (default: the current directory).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Do not write; exit nonzero when a generated file differs.",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve() if args.root else Path.cwd()

    outputs = {
        root / ".obsidian" / "types.json": build_types_json(root),
        root / "System" / "index.json": build_index_json(root),
    }
    drifted = []
    for path, payload in outputs.items():
        current = (
            path.read_text(encoding="utf-8") if path.exists() else None
        )
        if current != payload:
            drifted.append(path)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(payload, encoding="utf-8")
    if args.check:
        for path in drifted:
            print(f"DRIFT: {path.relative_to(root)} is out of date; "
                  "run python3 tools/generate.py")
        if drifted:
            return 1
        print("Generated files are up to date.")
        return 0
    for path in outputs:
        state = "updated" if path in drifted else "unchanged"
        print(f"{state}: {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
