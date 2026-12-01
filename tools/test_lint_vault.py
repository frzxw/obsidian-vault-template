#!/usr/bin/env python3
"""Regression tests for tools/lint_vault.py (stdlib unittest only).

Each test points the linter at one fixture mini-vault under
tools/fixtures/ with --root and checks the exit code and the messages.
The fixtures are small vaults with their own System/Schema.md,
System/Tags.md, and System/Templates/, so the tests also prove that the
linter derives its rules from those files instead of a hand-kept copy.

Run from anywhere:  python3 tools/test_lint_vault.py
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
LINTER = TOOLS / "lint_vault.py"
FIXTURES = TOOLS / "fixtures"


def run_linter(case: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(LINTER), "--root", str(FIXTURES / case)],
        capture_output=True,
        text=True,
    )


def load_linter_module():
    spec = importlib.util.spec_from_file_location("lint_vault", LINTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FixtureTests(unittest.TestCase):
    def test_block_list_ok(self):
        # Block-style lists and a list of maps parse, so a valid meeting
        # written the way Obsidian's Properties UI writes it passes.
        result = run_linter("block-list-ok")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PASS", result.stdout)

    def test_block_list_bad_tag(self):
        # The same block-style list with an unregistered tag is caught;
        # a parser that reads block lists as empty would miss it.
        result = run_linter("block-list-bad-tag")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("tag 'not-a-tag' is not registered", result.stdout)

    def test_waiting_on(self):
        result = run_linter("waiting-on")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("'waiting-on'", result.stdout)

    def test_unknown_property(self):
        result = run_linter("unknown-property")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("unknown property 'statsu'", result.stdout)

    def test_bad_date(self):
        result = run_linter("bad-date")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("created", result.stdout)
        self.assertIn("YYYY-MM-DD", result.stdout)

    def test_duplicate_stems(self):
        # Two notes share the file name Shared.md. The graph is keyed by
        # path, so only the unlinked one is reported isolated.
        result = run_linter("duplicate-stems")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("FolderB/Shared.md", result.stdout)
        self.assertIn("isolated note", result.stdout)
        error_lines = [
            line for line in result.stdout.splitlines() if "ERROR" in line
        ]
        self.assertFalse(
            any("FolderA" in line for line in error_lines),
            result.stdout,
        )

    def test_reachability(self):
        # Leaf is reachable only through the untyped Middle note, and
        # FromPrompt only through NEXT SESSION PROMPT.md, which carries
        # no frontmatter. Neither may be warned. The Loop pair links
        # only to itself, so both are warned, as warnings only.
        result = run_linter("reachability")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("LoopA.md: not reachable", result.stdout)
        self.assertIn("LoopB.md: not reachable", result.stdout)
        self.assertNotIn("Leaf.md: not reachable", result.stdout)
        self.assertNotIn("FromPrompt.md: not reachable", result.stdout)

    def test_unknown_tag_from_prose(self):
        # The word retired is backticked in the Rules prose of the
        # fixture Tags.md but never registered, so using it as a tag
        # fails. A registry scraped from every backticked word would
        # accept it.
        result = run_linter("unknown-tag-from-prose")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("tag 'retired' is not registered", result.stdout)

    def test_heading_missing(self):
        result = run_linter("heading-missing")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("missing its template heading 'Related'", result.stdout)

    def test_heading_order(self):
        result = run_linter("heading-order")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("out of template order", result.stdout)

    def test_schema_drift(self):
        # The fixture schema.yaml names a knowledge property that
        # Schema.md does not: the human and machine schemas disagree.
        result = run_linter("schema-drift")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("drift with System/Schema.md", result.stdout)
        self.assertIn("bogus-prop", result.stdout)

    def test_base_unknown_field(self):
        # A Bases view orders by a field the schema does not have.
        result = run_linter("base-unknown-field")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("field 'nonsense-field' is not a schema property",
                      result.stdout)

    def test_coverage_missing_example(self):
        # The snippet type has a template and a query but no example
        # note, and schema.yaml grants it no waiver.
        result = run_linter("coverage-missing-example")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(
            "coverage: type 'snippet' has no example note", result.stdout)

    def test_routine_missing_skill(self):
        # A routine names a skill that has no folder in .agents/skills/.
        result = run_linter("routine-missing-skill")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("names skill 'vault-ghost'", result.stdout)

    def test_deprecated_alias(self):
        # The singular alias property was dropped in Obsidian 1.9.
        result = run_linter("deprecated-alias")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("deprecated property 'alias'", result.stdout)


class ParserTests(unittest.TestCase):
    def test_block_list_of_maps(self):
        module = load_linter_module()
        text = (
            "---\n"
            "type: meeting\n"
            "attendees:\n"
            '  - "[[Example Person]]"\n'
            '  - name: "[[Example Person]]"\n'
            "    role: Chair\n"
            "tags:\n"
            "  - meeting\n"
            "---\n"
            "\n"
            "# Example Meeting\n"
        )
        props, _body = module.split_frontmatter(text)
        self.assertIsNotNone(props)
        attendees = props["attendees"]
        self.assertEqual(attendees[0], "[[Example Person]]")
        self.assertEqual(attendees[1]["name"], "[[Example Person]]")
        self.assertEqual(attendees[1]["role"], "Chair")
        self.assertEqual(props["tags"], ["meeting"])

    def test_dates_stay_strings(self):
        module = load_linter_module()
        props, _body = module.split_frontmatter(
            "---\ntype: daily\ndate: 2026-01-06\n---\n\n# Day\n"
        )
        self.assertEqual(props["date"], "2026-01-06")
        self.assertIsInstance(props["date"], str)


if __name__ == "__main__":
    unittest.main()
