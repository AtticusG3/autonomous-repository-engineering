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
        encoding="utf-8",
        errors="surrogateescape",
        check=True,
    )
    return res.stdout.strip()


def run_script(script_name: str, *args: str, cwd: Path, python_flags: list[str] | None = None) -> tuple[int, dict]:
    cmd = [sys.executable, *(python_flags or []), str(SCRIPTS / script_name), *args]
    res = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
    )
    return res.returncode, json.loads(res.stdout)


class ScriptTests(unittest.TestCase):
    def make_repo(self, tmp: Path, name: str = "repo") -> tuple[Path, str]:
        repo = tmp / name
        repo.mkdir()
        git(repo, "init")
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "Test User")
        (repo / "README.md").write_text("hello\n", encoding="utf-8")
        git(repo, "add", "README.md")
        git(repo, "commit", "-m", "init")
        head = git(repo, "rev-parse", "HEAD")
        return repo, head

    def test_check_clean_worktree_pass_fail_spaces_renames_and_non_ascii(self):
        with tempfile.TemporaryDirectory() as td:
            repo, _ = self.make_repo(Path(td))
            code, data = run_script("check_clean_worktree.py", cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])

            # Untracked file with spaces and non-ASCII filename (tested with -X utf8=0).
            (repo / "file with spaces.txt").write_text("x\n", encoding="utf-8")
            (repo / "Á.txt").write_text("non-ascii\n", encoding="utf-8")
            git(repo, "mv", "README.md", "renamed doc.md")
            code, data = run_script("check_clean_worktree.py", cwd=repo, python_flags=["-X", "utf8=0"])
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertIn("file with spaces.txt", data["untracked"])
            self.assertIn("Á.txt", data["untracked"])
            self.assertIn("README.md -> renamed doc.md", data["modified_or_staged"])

    def test_check_head_matches_pass_fail_short_sha_and_remote(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            repo, head = self.make_repo(tmp, "repo")
            code, data = run_script("check_head_matches.py", head, cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertEqual(data["scope"], "local")
            self.assertEqual(data["actual_sha"], head)

            # Option-injecting positional ref fails fast with exit 2 and creates no file.
            out_file = tmp / "injected-head.txt"
            code, data = run_script("check_head_matches.py", "--", head, f"--output={out_file}", cwd=repo)
            self.assertEqual(code, 2)
            self.assertFalse(data["ok"])
            self.assertIn("must not start with '-'", data["error"])
            self.assertFalse(out_file.exists())

            # Short SHA fails fast with exit 2.
            code, data = run_script("check_head_matches.py", head[:12], cwd=repo)
            self.assertEqual(code, 2)
            self.assertIn("40-hex", data["error"])

            # Set up a bare remote and a second clone that pushes a new commit.
            bare = tmp / "remote.git"
            git(tmp, "init", "--bare", str(bare))
            branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
            git(repo, "remote", "add", "origin", str(bare))
            git(repo, "push", "-u", "origin", branch)

            other = tmp / "other"
            git(tmp, "clone", str(bare), str(other))
            git(other, "config", "user.email", "test@example.com")
            git(other, "config", "user.name", "Test User")
            (other / "README.md").write_text("remote move\n", encoding="utf-8")
            git(other, "add", "README.md")
            git(other, "commit", "-m", "remote move")
            git(other, "push", "origin", branch)

            # Malformed or option-injecting --remote fails fast with exit 2.
            for bad_remote in ("/main", "origin/", "origin/--upload-pack=evil"):
                code, data = run_script("check_head_matches.py", head, "--remote", bad_remote, cwd=repo)
                self.assertEqual(code, 2, bad_remote)
                self.assertFalse(data["ok"])

            # Local HEAD is stale so --remote catches the move.
            code, data = run_script("check_head_matches.py", head, "--remote", f"origin/{branch}", cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertEqual(data["scope"], "remote")
            self.assertNotEqual(data["actual_sha"], head)

    def test_check_state_not_staged_outside_gitdir_ignored_unignored_and_branch_history(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            repo, base_sha = self.make_repo(tmp)

            # Omitting --base fails with exit 2 (Finding 3).
            missing_base = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_state_not_staged.py"), "execution-state.md"],
                cwd=str(repo),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(missing_base.returncode, 2)

            # Option-injecting --base fails fast with exit 2 and creates no file.
            out_file = tmp / "injected-base.txt"
            code, data = run_script(
                "check_state_not_staged.py",
                "execution-state.md",
                f"--base=--output={out_file}",
                cwd=repo,
            )
            self.assertEqual(code, 2)
            self.assertFalse(data["ok"])
            self.assertIn("must not start with '-'", data["error"])
            self.assertFalse(out_file.exists())

            # Outside repo -> pass
            outside_state = tmp / "execution-state.md"
            outside_state.write_text("state\n", encoding="utf-8")
            code, data = run_script("check_state_not_staged.py", str(outside_state), "--base", base_sha, cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertTrue(data["outside_repo"])

            # Inside .git/ -> pass (Finding 4)
            gitdir_state = repo / ".git" / "ares-state.md"
            gitdir_state.write_text("state\n", encoding="utf-8")
            code, data = run_script("check_state_not_staged.py", ".git/ares-state.md", "--base", base_sha, cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertTrue(data["in_git_dir"])

            # Untracked, NOT git-ignored inside repo -> fail (N2)
            inside_state = repo / "execution-state.md"
            inside_state.write_text("state\n", encoding="utf-8")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", "--base", base_sha, cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertFalse(data["ignored"])

            # Git-ignored inside repo -> pass
            (repo / ".gitignore").write_text("execution-state.md\n", encoding="utf-8")
            git(repo, "add", ".gitignore")
            git(repo, "commit", "-m", "ignore state")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", "--base", base_sha, cwd=repo)
            self.assertEqual(code, 0)
            self.assertTrue(data["ok"])
            self.assertTrue(data["ignored"])

            # Force-added, committed, then removed on branch -> still caught in branch history with --base (N3)
            git(repo, "add", "-f", "execution-state.md")
            git(repo, "commit", "-m", "accidentally commit state")
            git(repo, "rm", "--cached", "execution-state.md")
            git(repo, "commit", "-m", "remove state from index")
            code, data = run_script("check_state_not_staged.py", "execution-state.md", "--base", base_sha, cwd=repo)
            self.assertEqual(code, 1)
            self.assertFalse(data["ok"])
            self.assertFalse(data["tracked"])
            self.assertTrue(data["in_branch_history"])


if __name__ == "__main__":
    unittest.main()
