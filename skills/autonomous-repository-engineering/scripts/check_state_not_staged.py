#!/usr/bin/env python3
"""Read-only check: fail if an execution-state file is tracked, staged, or in the branch diff."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify an execution-state file is not tracked, staged, or in the branch diff."
    )
    parser.add_argument("state_path", help="Path to the execution-state file")
    parser.add_argument(
        "--base",
        default=None,
        help="Optional base ref to check branch diff (<base>...HEAD)",
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path inside the target git repository (default: current directory)",
    )
    args = parser.parse_args(argv)

    repo_dir = Path(args.repo).resolve()
    top = run_git(["rev-parse", "--show-toplevel"], repo_dir)
    if top.returncode != 0:
        print(json.dumps({"ok": False, "error": "not a git repository", "detail": top.stderr.strip()}))
        return 2

    repo_root = Path(top.stdout.strip()).resolve()
    state_abs = Path(args.state_path)
    if not state_abs.is_absolute():
        state_abs = (repo_dir / state_abs).resolve()
    else:
        state_abs = state_abs.resolve()

    try:
        rel_path = state_abs.relative_to(repo_root).as_posix()
    except ValueError:
        print(
            json.dumps(
                {
                    "ok": True,
                    "state_path": str(state_abs),
                    "outside_repo": True,
                    "tracked": False,
                    "staged": False,
                    "in_branch_diff": False,
                }
            )
        )
        return 0

    tracked = run_git(["ls-files", "--error-unmatch", "--", rel_path], repo_root).returncode == 0
    staged_out = run_git(["diff", "--cached", "--name-only", "--", rel_path], repo_root).stdout.strip()
    staged = bool(staged_out)

    in_branch_diff = False
    if args.base:
        diff_res = run_git(["diff", "--name-only", f"{args.base}...HEAD", "--", rel_path], repo_root)
        if diff_res.returncode != 0:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": f"failed to diff against base {args.base}",
                        "detail": diff_res.stderr.strip(),
                    }
                )
            )
            return 2
        in_branch_diff = bool(diff_res.stdout.strip())

    ok = not (tracked or staged or in_branch_diff)
    print(
        json.dumps(
            {
                "ok": ok,
                "state_path": rel_path,
                "outside_repo": False,
                "tracked": tracked,
                "staged": staged,
                "in_branch_diff": in_branch_diff,
            }
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
