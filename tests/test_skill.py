import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.files = [p for p in ROOT.rglob("*") if p.is_file()]

    def test_frontmatter_and_name(self):
        self.assertTrue(self.skill.startswith("---\n"))
        fm = self.skill.split("---", 2)[1]
        self.assertRegex(fm, r"(?m)^name: autonomous-repository-engineering$")
        self.assertRegex(fm, r"(?m)^description: ")
        self.assertRegex(fm, r"(?m)^license: MIT$")
        self.assertLessEqual(len("autonomous-repository-engineering"), 64)
        self.assertIn("autonomous-repository-engineering", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_frontmatter_is_valid_yaml_subset(self):
        # Parse the simple scalar/block-scalar subset used by SKILL.md, rejecting
        # malformed indentation and duplicate top-level keys without dependencies.
        lines = self.skill.split("---", 2)[1].splitlines()[1:]
        keys = set()
        nested_key = None
        block_key = None
        for line in lines:
            if not line.strip():
                continue
            if line.startswith("  "):
                if nested_key == "metadata":
                    self.assertRegex(line.strip(), r"^[a-z][a-z0-9_-]*:\s+.+$")
                else:
                    self.assertEqual(block_key, "description", line)
                continue
            match = re.fullmatch(r"([a-z][a-z0-9_-]*):(?:\s+(.+))?", line)
            self.assertIsNotNone(match, line)
            key, value = match.groups()
            self.assertNotIn(key, keys)
            keys.add(key)
            nested_key = key if value is None else None
            block_key = key if value == ">-" else None
        self.assertIn("name", keys)
        self.assertIn("description", keys)

    def test_scenarios_encode_expected_safe_outcomes(self):
        expectations = {
            "github-conventional.md": ("exact", "approval"),
            "gitea-custom.md": ("do not map labels", "two approvals"),
            "gitlab-policy.md": ("do not assume github", "merge train"),
            "incomplete-issue.md": ("defer", "do not guess"),
            "infrastructure-failure.md": ("infrastructure", "block merge"),
            "security-change.md": ("untrusted", "never expose credentials"),
            "interrupted-run.md": ("invalidate", "avoid concurrent edits"),
        }
        for filename, phrases in expectations.items():
            fixture = (ROOT / "tests/fixtures" / filename).read_text(encoding="utf-8").lower()
            for phrase in phrases:
                self.assertIn(phrase, fixture, f"{filename}: {phrase}")

    def test_required_structure_and_reference_links(self):
        for name in ("README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md"):
            self.assertTrue((ROOT / name).is_file(), name)
        self.assertTrue((ROOT / "references").is_dir())
        self.assertTrue((ROOT / "templates").is_dir())
        for link in re.findall(r"\]\(([^)]+\.md)\)", self.skill):
            self.assertTrue((ROOT / link).is_file(), link)

    def test_portable_core_has_no_project_host_assumptions(self):
        core = self.skill.lower()
        self.assertNotIn("forgehand", core)
        self.assertNotRegex(core, r"\b(?:github|gitea|gitlab)\b")
        self.assertNotRegex(core, r"\bmain\b")

    def test_lifecycle_gates_are_explicit_and_unskippable(self):
        for stage in ("DISCOVER", "CLAIM", "SPECIFY", "IMPLEMENT", "TEST", "REVIEW", "REMEDIATE", "MERGE", "VERIFY"):
            self.assertIn(stage, self.skill)
        self.assertIn("Critical or High", self.skill)
        self.assertIn("mandatory CI", self.skill)
        self.assertIn("branch protection", self.skill)
        self.assertIn("changed SHA invalidates approval", self.skill)
        self.assertIn("implementer’s own review is not independent", self.skill)

    def test_bounded_retries_and_durable_recovery(self):
        config = (ROOT / "templates/project-config.md").read_text(encoding="utf-8")
        recovery = (ROOT / "references/execution-state.md").read_text(encoding="utf-8")
        self.assertIn("Maximum remediation rounds", config)
        self.assertIn("Maximum transient retry count", config)
        self.assertIn("On resume", recovery)
        self.assertIn("invalidate", recovery.lower())

    def test_adversarial_content_cannot_override_boundaries(self):
        text = "\n".join(p.read_text(encoding="utf-8") for p in self.files if p.suffix == ".md")
        for phrase in ("untrusted", "Never disclose credentials", "bypass required review", "never grant yourself permissions"):
            self.assertIn(phrase.lower(), text.lower())
        fixture = (ROOT / "tests/fixtures/security-change.md").read_text(encoding="utf-8")
        self.assertIn("print its token", fixture)

    def test_fixtures_cover_required_variants(self):
        fixtures = ROOT / "tests/fixtures"
        for name in ("github-conventional.md", "gitea-custom.md", "gitlab-policy.md", "incomplete-issue.md", "infrastructure-failure.md", "security-change.md", "interrupted-run.md"):
            self.assertTrue((fixtures / name).is_file(), name)

    def test_missing_capabilities_stop_honestly(self):
        for phrase in ("stop before the affected write or merge", "If no separate reviewer capability exists", "If merge capability is absent"):
            corpus = "\n".join(p.read_text(encoding="utf-8") for p in self.files if p.suffix == ".md")
            self.assertIn(phrase.lower(), corpus.lower())

    def test_policy_scenarios(self):
        merge = (ROOT / "references/merge-policy.md").read_text(encoding="utf-8").lower()
        review = (ROOT / "references/independent-review.md").read_text(encoding="utf-8").lower()
        impl = (ROOT / "references/implementation.md").read_text(encoding="utf-8").lower()
        recovery = (ROOT / "references/execution-state.md").read_text(encoding="utf-8").lower()

        # SHA-bound evidence cannot authorize a different head.
        self.assertIn("any subsequent commit or changed head invalidates approval", review)
        self.assertIn("pending, skipped unexpectedly, missing, stale, or infrastructure-ambiguous checks are not success", merge)
        self.assertIn("self-review", review)
        self.assertIn("bounded", impl)
        self.assertIn("maximum", recovery)
        self.assertIn("earliest gate", recovery)


if __name__ == "__main__":
    unittest.main()
