#!/usr/bin/env python3
"""Maintainer triage inbox for opt-in community feedback & learnings on triwahyu45/ARSENAL."""
from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys

DEFAULT_REPO = "triwahyu45/ARSENAL"


def main() -> int:
    ap = argparse.ArgumentParser(description="Group and summarize opt-in ARSENAL feedback issues by skill.")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--state", choices=["open", "closed", "all"], default="open")
    ap.add_argument("--skill", default="", help="Optional filter for a specific skill tag (e.g. SWEEP).")
    ap.add_argument("--limit", type=int, default=50)
    args = ap.parse_args()

    if not shutil.which("gh"):
        print("ERROR: `gh` CLI is not installed or on PATH.", file=sys.stderr)
        return 1

    res = subprocess.run(
        [
            "gh",
            "issue",
            "list",
            "--repo",
            args.repo,
            "--label",
            "feedback",
            "--state",
            args.state,
            "--limit",
            str(args.limit),
            "--json",
            "number,title,labels,author,createdAt,url,body",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        print(f"gh issue list failed ({res.returncode}): {res.stderr.strip()}", file=sys.stderr)
        return res.returncode

    issues = json.loads(res.stdout or "[]")
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    want_skill = args.skill.strip().upper()

    for it in issues:
        title = it.get("title", "")
        m = re.match(r"^\[([A-Z0-9_-]+)\]\s*", title)
        skill = m.group(1) if m else "GENERAL"
        if want_skill and skill != want_skill:
            continue
        grouped[skill].append(it)

    if not grouped:
        print(f"No matching '{args.state}' feedback issues in {args.repo}.")
        return 0

    total = sum(len(v) for v in grouped.values())
    print(f"=== {args.repo} FEEDBACK INBOX ({args.state}: {total} issue(s)) ===")
    for skill in sorted(grouped):
        print(f"\n[{skill}] ({len(grouped[skill])})")
        for it in grouped[skill]:
            labels = [lb.get("name", "") for lb in it.get("labels", []) if lb.get("name") != "feedback"]
            kind = ",".join(labels) or "feedback"
            author = (it.get("author") or {}).get("login", "unknown")
            print(f"  #{it['number']} | {kind:<8} | {it.get('title', '')} | @{author} | {it.get('url', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
