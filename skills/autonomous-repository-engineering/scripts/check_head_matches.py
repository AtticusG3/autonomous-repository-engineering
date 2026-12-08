#!/usr/bin/env python3
"""Read-only check: fail if a git ref's head SHA does not match the expected reviewed SHA."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a git ref's exact head SHA matches the expected reviewed SHA."
    )
    parser.add_argument("expected_sha", help="Expected full 40-character commit SHA")
    parser.add_argument("ref", nargs="?", default="HEAD", help="Git ref to inspect (default: HEAD)")
    parser.add_argument(
        "--repo",
        default=".",
        help="Path inside the target git repository (default: current directory)",
    )
    args = parser.parse_args(argv)

    repo_dir = Path(args.repo).resolve()
    res = subprocess.run(
        ["git", "rev-parse", "--verify", f"{args.ref}^{{commit}}"],
        cwd=str(repo_dir),
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print(
            json.dumps(
                {
                    "ok": False,
                    "ref": args.ref,
                    "expected_sha": args.expected_sha,
                    "error": "unable to resolve ref",
                    "detail": res.stderr.strip(),
                }
            )
        )
        return 2

    actual_sha = res.stdout.strip().lower()
    expected_sha = args.expected_sha.strip().lower()
    ok = actual_sha == expected_sha
    print(
        json.dumps(
            {
                "ok": ok,
                "ref": args.ref,
                "expected_sha": expected_sha,
                "actual_sha": actual_sha,
            }
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
