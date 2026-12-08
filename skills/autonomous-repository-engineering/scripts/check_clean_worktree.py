#!/usr/bin/env python3
"""Read-only check: report untracked or modified files in the git worktree."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def parse_porcelain_z(raw: str) -> tuple[list[str], list[str]]:
    untracked: list[str] = []
    modified_or_staged: list[str] = []
    tokens = raw.split("\0")
    i = 0
    while i < len(tokens):
        entry = tokens[i]
        i += 1
        if not entry:
            continue
        status = entry[:2]
        path = entry[3:]
        if status == "??":
            untracked.append(path)
        elif "R" in status or "C" in status:
            orig_path = tokens[i] if i < len(tokens) else ""
            i += 1
            modified_or_staged.append(f"{orig_path} -> {path}" if orig_path else path)
        else:
            modified_or_staged.append(path)
    return untracked, modified_or_staged


def run(argv: list[str] | None = None) -> int:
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
        ["git", "status", "--porcelain=v1", "-z"],
        cwd=str(repo_dir),
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
    )
    if res.returncode != 0:
        print(json.dumps({"ok": False, "error": "not a git repository", "detail": res.stderr.strip()}))
        return 2

    untracked, modified_or_staged = parse_porcelain_z(res.stdout)
    ok = not untracked and not modified_or_staged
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


def main(argv: list[str] | None = None) -> int:
    try:
        return run(argv)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
