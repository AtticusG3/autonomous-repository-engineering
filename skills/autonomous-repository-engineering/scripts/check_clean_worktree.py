#!/usr/bin/env python3
"""Read-only check: report untracked or modified files in the git worktree."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify the git worktree has no untracked, modified, or staged files."
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path inside the target git repository (default: current directory)",
    )
    args = parser.parse_args(argv)

    repo_dir = Path(args.repo).resolve()
    res = subprocess.run(
        ["git", "status", "--porcelain=v1"],
        cwd=str(repo_dir),
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print(json.dumps({"ok": False, "error": "not a git repository", "detail": res.stderr.strip()}))
        return 2

    entries = [line for line in res.stdout.splitlines() if line.strip()]
    untracked = [line[3:] for line in entries if line.startswith("?? ")]
    modified_or_staged = [line[3:] for line in entries if not line.startswith("?? ")]
    ok = len(entries) == 0
    print(
        json.dumps(
            {
                "ok": ok,
                "untracked": untracked,
                "modified_or_staged": modified_or_staged,
            }
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
