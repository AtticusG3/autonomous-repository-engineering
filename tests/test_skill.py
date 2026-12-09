import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "autonomous-repository-engineering"


class SkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.discovery = (SKILL_ROOT / "references/discovery.md").read_text(encoding="utf-8")
        cls.merge_policy = (SKILL_ROOT / "references/merge-policy.md").read_text(encoding="utf-8")
        cls.independent_review = (SKILL_ROOT / "references/independent-review.md").read_text(encoding="utf-8")
        cls.reviewer_brief = (SKILL_ROOT / "references/reviewer-brief.md").read_text(encoding="utf-8")
        cls.security_review = (SKILL_ROOT / "references/security-review.md").read_text(encoding="utf-8")
        cls.execution_state = (SKILL_ROOT / "references/execution-state.md").read_text(encoding="utf-8")
        cls.implementation = (SKILL_ROOT / "references/implementation.md").read_text(encoding="utf-8")
        cls.failure_diagnosis = (SKILL_ROOT / "references/failure-diagnosis.md").read_text(encoding="utf-8")
        cls.autonomy = (SKILL_ROOT / "references/autonomy.md").read_text(encoding="utf-8")
        cls.backlog = (SKILL_ROOT / "references/backlog-management.md").read_text(encoding="utf-8")
        cls.project_config = (SKILL_ROOT / "templates/project-config.md").read_text(encoding="utf-8")
        cls.state_template = (SKILL_ROOT / "templates/execution-state.md").read_text(encoding="utf-8")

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
        # Claude Code hint (ignored by other hosts) to enforce explicit invocation only.
        self.assertRegex(fm, r"(?m)^disable-model-invocation: true$")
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

    def test_plugin_and_marketplace_manifests_and_version_consistency(self):
        manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

        self.assertEqual(manifest["name"], "autonomous-repository-engineering")
        self.assertEqual(manifest["license"], "MIT")
        self.assertIn("description", manifest)
        self.assertIn("author", manifest)
        self.assertIsInstance(manifest["agents"], list)
        self.assertGreater(len(manifest["agents"]), 0)
        for agent_path in manifest["agents"]:
            self.assertIsInstance(agent_path, str)
            self.assertTrue(agent_path.endswith(".md"), agent_path)
            self.assertTrue((ROOT / agent_path).is_file(), agent_path)

        self.assertEqual(marketplace["name"], "autonomous-repository-engineering")
        self.assertEqual(marketplace["plugins"][0]["name"], "autonomous-repository-engineering")

        skill_ver_match = re.search(r'(?m)^  version:\s*"([^"]+)"$', self.skill.split("---", 2)[1])
        changelog_ver_match = re.search(r"(?m)^##\s+([0-9]+\.[0-9]+\.[0-9]+)\b", changelog)
        self.assertIsNotNone(skill_ver_match)
        self.assertIsNotNone(changelog_ver_match)
        skill_ver = skill_ver_match.group(1)
        changelog_ver = changelog_ver_match.group(1)

        self.assertEqual(skill_ver, manifest["version"])
        self.assertEqual(skill_ver, marketplace["plugins"][0]["version"])
        self.assertEqual(skill_ver, changelog_ver)

    def test_required_structure_and_reference_links(self):
        for name in ("README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md"):
            self.assertTrue((ROOT / name).is_file(), name)
        self.assertTrue((SKILL_ROOT / "references").is_dir())
        self.assertTrue((SKILL_ROOT / "templates").is_dir())
        self.assertTrue((SKILL_ROOT / "scripts").is_dir())
        for link in re.findall(r"\]\(([^)]+\.md)\)", self.skill):
            self.assertTrue((SKILL_ROOT / link).is_file(), link)
        for link in re.findall(r"\]\(([^)]+\.md)\)", (ROOT / "README.md").read_text(encoding="utf-8")):
            self.assertTrue((ROOT / link).is_file(), link)
        for ref_file in (SKILL_ROOT / "references").glob("*.md"):
            for link in re.findall(r"\]\(([^)]+\.md)\)", ref_file.read_text(encoding="utf-8")):
                self.assertTrue((ref_file.parent / link).is_file(), f"{ref_file.name}: {link}")

    def test_portable_core_has_no_vendor_or_branch_assumptions(self):
        # Scan SKILL.md and top-level references/*.md, excluding references/hosts/.
        core_files = [SKILL_ROOT / "SKILL.md", *(SKILL_ROOT / "references").glob("*.md")]
        for path in core_files:
            text = path.read_text(encoding="utf-8").lower()
            # Allow standard instruction/CI config paths and env token names without relaxing host checks.
            cleaned = text.replace(".github/copilot-instructions.md", "")
            if path.name == "autonomy.md":
                for token in (
                    ".github/workflows",
                    ".gitea/workflows",
                    ".gitlab-ci.yml",
                    "github_token",
                    "gitea_token",
                    "gitlab_token",
                ):
                    cleaned = cleaned.replace(token, "")
            self.assertNotRegex(cleaned, r"\b(?:github|gitea|gitlab)\b", path.name)
            self.assertNotRegex(text, r"\bmain\b", path.name)

    def test_host_references_exist(self):
        hosts_dir = SKILL_ROOT / "references/hosts"
        for name in ("github.md", "gitlab.md", "gitea.md"):
            self.assertTrue((hosts_dir / name).is_file(), name)

    def test_discovery_lists_instruction_files(self):
        for instr in ("AGENTS.md", "CLAUDE.md", ".cursor/rules/", ".github/copilot-instructions.md", "CONTRIBUTING.md"):
            self.assertIn(instr, self.discovery)
        self.assertIn("references/hosts/", self.discovery)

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

    def test_agent_approvals_never_satisfy_human_gates_unconditionally(self):
        phrase = "even when posting is configured, an approval posted by the agent, its subagents, or any account it controls never satisfies a required human/maintainer approval gate"
        for doc in (self.skill.lower(), self.independent_review.lower(), self.merge_policy.lower()):
            self.assertIn(phrase, doc)

    def test_reviewer_brief_and_claude_code_adapters(self):
        self.assertIn("reviewer-brief.md", self.skill)
        self.assertIn("reviewer-brief.md", self.independent_review)
        self.assertIn("reviewer-brief.md", self.security_review)
        self.assertIn("adversarial security variant", self.reviewer_brief.lower())
        agents_dir = ROOT / "adapters/claude-code/agents"
        for name in ("independent-reviewer.md", "security-reviewer.md", "ci-diagnoser.md"):
            content = (agents_dir / name).read_text(encoding="utf-8")
            self.assertIn("tools: Read, Grep, Glob", content, name)
        self.assertFalse((agents_dir / "implementer.md").exists())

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
        self.assertIn("no execution-state file is staged, committed, or present in branch history", self.merge_policy.lower())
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
        self.assertIn("failure-diagnosis.md", self.implementation)
        self.assertIn("infrastructure failure", self.failure_diagnosis.lower())
        self.assertIn("maximum", self.execution_state.lower())
        self.assertIn("earliest gate", self.execution_state.lower())

    def test_autonomy_policy_invariants(self):
        autonomy = self.autonomy.lower()
        skill = self.skill.lower()
        merge = self.merge_policy.lower()
        config = self.project_config.lower()

        # CI required when present; no-CI fallback still requires exact-SHA local suite + independent review.
        self.assertIn("every discovered ci gate is mandatory", autonomy)
        self.assertIn("only when discovery proves no ci exists", autonomy)
        self.assertIn("full discovered local test suite passing on the exact candidate head sha in a clean worktree", autonomy)
        self.assertIn("plus independent review", autonomy)
        self.assertIn("never edit or disable ci configuration", autonomy)
        self.assertIn("only when discovery proves no ci exists", merge)

        # Self-merge only when green.
        self.assertIn("when every gate is green, merge the change yourself", skill)
        self.assertIn("do not wait for a human or an outside bot unless repository protection requires one", skill)

        # Bounded CI wait.
        self.assertIn("60 minutes per run; never unlimited", autonomy)
        self.assertIn("maximum wait for a pending ci run before the item is blocked", config)

        # No fork reviewer.
        self.assertIn("never use `fork`", autonomy)

        # Token never printed/logged/persisted/committed.
        self.assertIn("never print, log, persist in state files, or commit any token", autonomy)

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
