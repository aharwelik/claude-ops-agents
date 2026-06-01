#!/usr/bin/env python3
"""Command line interface for claude-ops-agents.

    python -m claudeops validate [agents-dir]    # default: agents

Validates every .md subagent definition in the directory against the design
rules. Exit code 1 if any file has an error, 0 otherwise, 2 on usage error.
"""
from __future__ import annotations

import sys

from . import validate_dir


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 2
    if not argv or argv[0] != "validate":
        print(__doc__)
        return 2
    directory = argv[1] if len(argv) > 1 else "agents"

    reports = validate_dir(directory)
    if not reports:
        print(f"no agent .md files found in {directory}")
        return 2

    failed = 0
    for r in reports:
        status = "OK" if r.ok else "FAIL"
        print(f"[{status}] {r.path}")
        for e in r.errors:
            print(f"    error: {e}")
            failed += 1
        for w in r.warnings:
            print(f"    warn:  {w}")
    print(f"\n{len(reports)} agent(s), {failed} error(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
