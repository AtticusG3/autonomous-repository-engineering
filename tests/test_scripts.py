import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "autonomous-repository-engineering" / "scripts"


def git(cwd: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout.strip()


def run_script(script_name: str, *args: str, cwd: Path) -> tuple[int, dict]:
    res = subprocess.run(
        [sys.executable, str(SCRIPTS / script_name), *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )
    return res.returncode, json.loads(res.stdout)


class ScriptTests(unittest.TestCase):
    def make_repo(self, tmp: Path) -> tuple[Path, str]:
        repo = tmp / "repo"
        repo.mkdir()
        git(repo, "init")
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "Test User")
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        git(repo, "add", "README.md")
        git(repo, "commit", "-m", "init")
        head = git(repo, "rev-parse", "HEAD")
        return repo, head

    def test_check_clean_worktree_pass_and_fail(self):
        with tempfile.TemporaryDirectory() as td:
            repo, _ = self.make_repo(Path(td))
            code, data = run_script("check_clean_worktree.py", cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])

            (repo / "untracked.txt").write_text("x\n", encoding="utf-8")
            code, data = run_script("check_clean_worktree.py", cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertIn("untracked.txt", data["untracked"])

    def test_check_head_matches_pass_and_fail(self):
        with tempfile.TemporaryDirectory() as td:
            repo, head = self.make_repo(Path(td))
            code, data = run_script("check_head_matches.py", head, cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertEqual(data["actual_sha"], head)

            (repo / "README.md").write_text("changed\n", encoding="utf-8")
            git(repo, "add", "README.md")
            git(repo, "commit", "-m", "second")
            code, data = run_script("check_head_matches.py", head, cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertNotEqual(data["actual_sha"], head)

    def test_check_state_not_staged_outside_repo_and_staged_and_in_diff(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            repo, base_sha = self.make_repo(tmp)

            # Outside repo -> pass
            outside_state = tmp / "execution-state.md"
            outside_state.write_text("state\n", encoding="utf-8")
            code, data = run_script("check_state_not_staged.py", str(outside_state), cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertTrue(data["outside_repo"])

            # Untracked inside repo -> pass
            inside_state = repo / "execution-state.md"
            inside_state.write_text("state\n", encoding="utf-8")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])

            # Staged inside repo -> fail
            git(repo, "add", "execution-state.md")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertTrue(data["staged"])

            # Committed in branch diff vs base -> fail
            git(repo, "commit", "-m", "accidentally commit state")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", "--base", base_sha, cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertTrue(data["tracked"])
            self.assertTrue(data["in_branch_diff"])


if __name__ == "__main__":
    unittest.main()
