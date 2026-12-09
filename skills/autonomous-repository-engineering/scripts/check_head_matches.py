#!/usr/bin/env python3
"""Check whether a git ref's head SHA matches the expected reviewed SHA.

Without --remote, this is a read-only local sanity check.
With --remote <remote>/<branch>, this runs `git fetch` (writing FETCH_HEAD/objects
and requiring network/credentials) to compare against the live remote branch;
otherwise read-only.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

FULL_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a git ref's exact head SHA matches the expected reviewed SHA."
    )
    parser.add_argument("expected_sha", help="Expected full 40-character hex commit SHA")
    parser.add_argument("ref", nargs="?", default="HEAD", help="Local git ref to inspect (default: HEAD)")
    parser.add_argument(
        "--remote",
        default=None,
        help="Optional <remote>/<branch> to fetch and compare against the live remote head",
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path inside the target git repository (default: current directory)",
    )
    args = parser.parse_args(argv)

    expected_sha = args.expected_sha.strip().lower()
    if not FULL_SHA_RE.fullmatch(expected_sha):
        print(
            json.dumps(
                {
                    "ok": False,
                    "expected_sha": expected_sha,
                    "error": "expected a full 40-hex SHA",
                }
            )
        )
        return 2

    if args.ref.startswith("-"):
        print(json.dumps({"ok": False, "error": "invalid ref value; must not start with '-'"}))
        return 2

    repo_dir = Path(args.repo).resolve()
    target_ref = args.ref

    if args.remote:
        if "/" not in args.remote:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "remote": args.remote,
                        "error": "expected --remote in <remote>/<branch> format",
                    }
                )
            )
            return 2
        remote_name, remote_branch = args.remote.split("/", 1)
        if not remote_name or not remote_branch or remote_name.startswith("-") or remote_branch.startswith("-"):
            print(
                json.dumps(
                    {
                        "ok": False,
                        "remote": args.remote,
                        "error": "invalid --remote value; expected non-empty <remote>/<branch> without leading '-'",
                    }
                )
            )
            return 2
        fetch = subprocess.run(
            ["git", "fetch", "--quiet", "--", remote_name, remote_branch],
            cwd=str(repo_dir),
            capture_output=True,
            encoding="utf-8",
            errors="surrogateescape",
            check=False,
        )
        if fetch.returncode != 0:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "remote": args.remote,
                        "expected_sha": expected_sha,
                        "error": "failed to fetch remote branch",
                        "detail": fetch.stderr.strip(),
                    }
                )
            )
            return 2
        target_ref = "FETCH_HEAD"

    res = subprocess.run(
        ["git", "rev-parse", "--verify", f"{target_ref}^{{commit}}"],
        cwd=str(repo_dir),
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
    )
    if res.returncode != 0:
        print(
            json.dumps(
                {
                    "ok": False,
                    "ref": args.remote or args.ref,
                    "expected_sha": expected_sha,
                    "error": "unable to resolve ref",
                    "detail": res.stderr.strip(),
                }
            )
        )
        return 2

    actual_sha = res.stdout.strip().lower()
    ok = actual_sha == expected_sha
    print(
        json.dumps(
            {
                "ok": ok,
                "ref": args.remote or args.ref,
                "scope": "remote" if args.remote else "local",
                "expected_sha": expected_sha,
                "actual_sha": actual_sha,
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
