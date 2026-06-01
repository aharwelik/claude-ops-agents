import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from claudeops import parse_frontmatter, validate_agent_text, validate_dir  # noqa: E402

HERE = os.path.dirname(__file__)
AGENTS = os.path.abspath(os.path.join(HERE, "..", "agents"))
FIX = os.path.join(HERE, "fixtures")

GOOD = """---
name: my-agent
description: Use this agent to review diffs and report findings with evidence.
tools: Read, Bash
model: sonnet
---

This is a sufficiently long body that instructs the agent to show the command
output as evidence rather than asserting success.
"""


class TestFrontmatter(unittest.TestCase):
    def test_parse(self):
        meta, body = parse_frontmatter(GOOD)
        self.assertEqual(meta["name"], "my-agent")
        self.assertEqual(meta["tools"], "Read, Bash")
        self.assertIn("evidence", body)

    def test_no_frontmatter(self):
        meta, body = parse_frontmatter("just text")
        self.assertEqual(meta, {})


class TestValidateText(unittest.TestCase):
    def test_good(self):
        errors, _ = validate_agent_text(GOOD, "my-agent")
        self.assertEqual(errors, [])

    def test_name_mismatch(self):
        errors, _ = validate_agent_text(GOOD, "other-name")
        self.assertTrue(any("does not match" in e for e in errors))

    def test_missing_tools(self):
        text = GOOD.replace("tools: Read, Bash\n", "")
        errors, _ = validate_agent_text(text, "my-agent")
        self.assertTrue(any("tools" in e for e in errors))

    def test_short_description(self):
        text = GOOD.replace(
            "Use this agent to review diffs and report findings with evidence.", "do it"
        )
        errors, _ = validate_agent_text(text, "my-agent")
        self.assertTrue(any("description" in e for e in errors))

    def test_missing_frontmatter(self):
        errors, _ = validate_agent_text("just prose, no fences", "x")
        self.assertTrue(any("frontmatter" in e for e in errors))


class TestBundledAgents(unittest.TestCase):
    def test_all_bundled_agents_valid(self):
        reports = validate_dir(AGENTS)
        self.assertGreaterEqual(len(reports), 6)
        bad = [(r.path, r.errors) for r in reports if not r.ok]
        self.assertEqual(bad, [], f"bundled agents must be valid: {bad}")

    def test_expected_agents_present(self):
        names = {os.path.splitext(os.path.basename(r.path))[0] for r in validate_dir(AGENTS)}
        for expected in {"proof-gate", "blast-radius-auditor", "change-reverser",
                         "intune-conflict-judge", "netconfig-verifier", "import-verifier"}:
            self.assertIn(expected, names)


class TestFixturesFail(unittest.TestCase):
    def test_missing_tools_fixture(self):
        reports = validate_dir(FIX)
        by = {os.path.basename(r.path): r for r in reports}
        self.assertFalse(by["missing-tools.md"].ok)
        self.assertFalse(by["no-frontmatter.md"].ok)


class TestCli(unittest.TestCase):
    def test_validate_agents_exit_zero(self):
        repo = os.path.abspath(os.path.join(HERE, ".."))
        proc = subprocess.run(
            [sys.executable, "-m", "claudeops", "validate", "agents"],
            capture_output=True, text=True, cwd=repo,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_validate_fixtures_exit_one(self):
        repo = os.path.abspath(os.path.join(HERE, ".."))
        proc = subprocess.run(
            [sys.executable, "-m", "claudeops", "validate", "tests/fixtures"],
            capture_output=True, text=True, cwd=repo,
        )
        self.assertEqual(proc.returncode, 1)


if __name__ == "__main__":
    unittest.main()
