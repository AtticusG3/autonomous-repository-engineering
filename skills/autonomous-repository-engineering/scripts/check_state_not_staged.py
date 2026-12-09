#!/usr/bin/env python3
"""Read-only check: fail if an execution-state file is tracked, staged, unignored inside the repo, or present in branch history."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
    )


def is_under(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify an execution-state file is outside the repo, inside .git, or git-ignored, and not tracked, staged, or in branch history."
    )
    parser.add_argument("state_path", help="Path to the execution-state file")
    parser.add_argument(
        "--base",
        required=True,
        help="Base ref to check branch commit history (<base>..HEAD)",
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path inside the target git repository (default: current directory)",
    )
    args = parser.parse_args(argv)

    if args.base.startswith("-"):
        print(json.dumps({"ok": False, "error": "invalid --base value; must not start with '-'"}))
        return 2

    repo_dir = Path(args.repo).resolve()
    top = run_git(["rev-parse", "--show-toplevel"], repo_dir)
    if top.returncode != 0:
        print(json.dumps({"ok": False, "error": "not a git repository", "detail": top.stderr.strip()}))
        return 2

    repo_root = Path(top.stdout.strip()).resolve()
    raw_state = Path(args.state_path)
    # Normalize without following the final symlink so a symlink inside the repo
    # pointing outside cannot bypass containment checks.
    if raw_state.is_absolute():
        state_abs = Path(os.path.normpath(str(raw_state)))
    else:
        state_abs = Path(os.path.normpath(str(repo_dir / raw_state)))

    # Check if state_abs is inside the git directory (.git or common git dir).
    for flag in ("--git-dir", "--git-common-dir"):
        gd = run_git(["rev-parse", flag], repo_dir)
        if gd.returncode == 0 and gd.stdout.strip():
            gd_path = Path(gd.stdout.strip())
            if not gd_path.is_absolute():
                gd_path = (repo_dir / gd_path).resolve()
            else:
                gd_path = gd_path.resolve()
            if is_under(state_abs, gd_path):
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "state_path": str(state_abs),
                            "outside_repo": False,
                            "in_git_dir": True,
                            "ignored": True,
                            "tracked": False,
                            "staged": False,
                            "in_branch_history": False,
                        }
                    )
                )
                return 0

    try:
        rel_path = state_abs.relative_to(repo_root).as_posix()
    except ValueError:
        print(
            json.dumps(
                {
                    "ok": True,
                    "state_path": str(state_abs),
                    "outside_repo": True,
                    "in_git_dir": False,
                    "ignored": True,
                    "tracked": False,
                    "staged": False,
                    "in_branch_history": False,
                }
            )
        )
        return 0

    tracked = run_git(["ls-files", "--error-unmatch", "--", rel_path], repo_root).returncode == 0
    staged_out = run_git(["diff", "--cached", "--name-only", "--", rel_path], repo_root).stdout.strip()
    staged = bool(staged_out)
    ignored = run_git(["check-ignore", "-q", "--", rel_path], repo_root).returncode == 0

    log_res = run_git(["log", "--format=%H", f"{args.base}..HEAD", "--", rel_path], repo_root)
    if log_res.returncode != 0:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": f"failed to inspect branch history against base {args.base}",
                    "detail": log_res.stderr.strip(),
                }
            )
        )
        return 2
    in_branch_history = bool(log_res.stdout.strip())

    ok = ignored and not (tracked or staged or in_branch_history)
    print(
        json.dumps(
            {
                "ok": ok,
                "state_path": rel_path,
                "outside_repo": False,
                "in_git_dir": False,
                "ignored": ignored,
                "tracked": tracked,
                "staged": staged,
                "in_branch_history": in_branch_history,
            }
        )
    )
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    try:
        return run(argv)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
