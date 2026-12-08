import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.merge_policy = (ROOT / "references/merge-policy.md").read_text(encoding="utf-8")
        cls.independent_review = (ROOT / "references/independent-review.md").read_text(encoding="utf-8")
        cls.security_review = (ROOT / "references/security-review.md").read_text(encoding="utf-8")
        cls.execution_state = (ROOT / "references/execution-state.md").read_text(encoding="utf-8")
        cls.implementation = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        cls.backlog = (ROOT / "references/backlog-management.md").read_text(encoding="utf-8")
        cls.project_config = (ROOT / "templates/project-config.md").read_text(encoding="utf-8")
        cls.state_template = (ROOT / "templates/execution-state.md").read_text(encoding="utf-8")

    def test_frontmatter_and_name(self):
        self.assertTrue(self.skill.startswith("---\n"))
        fm = self.skill.split("---", 2)[1]
        name_match = re.search(r"(?m)^name:\s*(.+)$", fm)
        self.assertIsNotNone(name_match)
        name = name_match.group(1).strip()
        self.assertEqual(name, "autonomous-repository-engineering")
        self.assertLessEqual(len(name), 64)
        self.assertRegex(fm, r"(?m)^description: ")
        self.assertRegex(fm, r"(?m)^license: MIT$")
        self.assertIn(name, (ROOT / "README.md").read_text(encoding="utf-8"))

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

    def test_required_structure_and_reference_links(self):
        for name in ("README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md"):
            self.assertTrue((ROOT / name).is_file(), name)
        self.assertTrue((ROOT / "references").is_dir())
        self.assertTrue((ROOT / "templates").is_dir())
        for link in re.findall(r"\]\(([^)]+\.md)\)", self.skill):
            self.assertTrue((ROOT / link).is_file(), link)

    def test_portable_core_has_no_vendor_or_branch_assumptions(self):
        for path in [ROOT / "SKILL.md", *(ROOT / "references").glob("*.md")]:
            text = path.read_text(encoding="utf-8").lower()
            self.assertNotRegex(text, r"\b(?:github|gitea|gitlab)\b", path.name)
            self.assertNotRegex(text, r"\bmain\b", path.name)

    def test_lifecycle_gates_are_explicit_and_unskippable(self):
        for stage in ("DISCOVER", "CLAIM", "SPECIFY", "IMPLEMENT", "TEST", "REVIEW", "REMEDIATE", "MERGE", "VERIFY"):
            self.assertIn(stage, self.skill)
        self.assertIn("Critical or High", self.skill)
        self.assertIn("mandatory CI", self.skill)
        self.assertIn("branch protection", self.skill)
        self.assertIn("changed SHA invalidates approval", self.skill)
        self.assertIn("implementer’s own review is not independent", self.skill)

    def test_post_merge_failure_and_auto_close_policy(self):
        for doc in (self.skill.lower(), self.merge_policy.lower()):
            self.assertIn("halt the batch", doc)
            self.assertIn("revert", doc)
            self.assertIn("non-closing", doc)

    def test_agent_approvals_never_satisfy_human_gates(self):
        for doc in (self.skill.lower(), self.independent_review.lower(), self.merge_policy.lower()):
            self.assertIn("never count toward required human", doc)

    def test_merge_queue_and_squash_sha_semantics(self):
        merge = self.merge_policy.lower()
        self.assertIn("merge queue/train", merge)
        self.assertIn("squash/rebase", merge)
        self.assertIn("queue ejection", merge)

    def test_durable_state_hygiene_and_bounded_retries(self):
        self.assertIn("Maximum remediation rounds", self.project_config)
        self.assertIn("Maximum transient retry count", self.project_config)
        self.assertIn("outside the working tree", self.execution_state.lower())
        self.assertIn("no execution-state file is staged or committed", self.execution_state.lower())
        self.assertIn("no execution-state file is staged or committed", self.merge_policy.lower())
        self.assertIn("On resume", self.execution_state)
        self.assertIn("invalidate", self.execution_state.lower())

    def test_adversarial_content_cannot_override_boundaries(self):
        self.assertIn("untrusted", self.skill.lower())
        self.assertIn("never grant yourself permissions", self.skill.lower())
        self.assertIn("untrusted data", self.security_review.lower())
        self.assertIn("do not print, copy into artifacts, or commit secrets", self.security_review.lower())
        self.assertIn("bypass required review", self.skill.lower())

    def test_missing_capabilities_stop_honestly(self):
        self.assertIn("stop before the affected write or merge", self.skill.lower())
        self.assertIn("if no separate reviewer capability exists", self.independent_review.lower())
        self.assertIn("if merge capability is absent", self.skill.lower())

    def test_consistent_completion_count_categories(self):
        expected = ("discovered", "completed", "deferred", "blocked", "excluded", "still open", "unknown")
        for doc in (self.skill.lower(), self.backlog.lower(), self.state_template.lower()):
            for category in expected:
                self.assertIn(category, doc)

    def test_policy_invariants_in_owning_files(self):
        self.assertIn("any subsequent commit or changed head invalidates approval", self.independent_review.lower())
        self.assertIn("pending, skipped unexpectedly, missing, stale, or infrastructure-ambiguous checks are not success", self.merge_policy.lower())
        self.assertIn("self-review", self.independent_review.lower())
        self.assertIn("bounded", self.implementation.lower())
        self.assertIn("maximum", self.execution_state.lower())
        self.assertIn("earliest gate", self.execution_state.lower())

    def test_scenario_specifications_exist(self):
        fixtures = ROOT / "tests/fixtures"
        for name in (
            "github-conventional.md",
            "gitea-custom.md",
            "gitlab-policy.md",
            "incomplete-issue.md",
            "infrastructure-failure.md",
            "security-change.md",
            "interrupted-run.md",
        ):
            self.assertTrue((fixtures / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
