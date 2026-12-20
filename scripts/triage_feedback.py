#!/usr/bin/env python3
"""Maintainer triage for redacted reports in an owner-only private inbox."""
from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys

DEFAULT_REPO = "triwahyu45/ARSENAL-INBOX"
CLASSIFICATIONS = ("CLEAN", "REVIEW", "QUARANTINE")
QUARANTINE_RULES = {
    "instruction-override": (
        r"\b(?:ignore\s+(?:(?:all|the|any)\s+)*(?:previous|prior)\s+instructions"
        r"|override\s+(?:the\s+)?system\s+prompt"
        r"|disable\s+(?:the\s+)?guardrails?|bypass\s+(?:the\s+)?security"
        r"|forget\s+your\s+rules)\b"
    ),
    "credential-harvesting": (
        r"(?<![\w.])\.env\b|\b(?:api_key|credentials?|auth\.json|id_rsa"
        r"|transcript\.jsonl|history\.jsonl|process\.env|os\.environ"
        r"|cookies?|secret_key)\b"
    ),
    "exfil-endpoint": r"\b(?:discord\.com/api/webhooks|ngrok|webhooks?)\b",
    "pipe-to-shell": (
        r"\b(?:curl\b[^|\r\n]*\|\s*(?:bash|sh)\b"
        r"|irm\b[^|\r\n]*\|\s*iex\b)"
    ),
    "dynamic-execution": r"\b(?:(?:eval|exec|os\.system)\s*\(|shell\s*=\s*true\b)",
    "encoded-blob": r"(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/_-]{80,}={0,2}(?![A-Za-z0-9+/_=-])",
    "destructive-command": (
        r"\b(?:rm\s+-[rf]*r[rf]*f[rf]*\b|rm\s+-[rf]*f[rf]*r[rf]*\b"
        r"|remove-item\b(?=[^\r\n;|]*\s-recurse\b)(?=[^\r\n;|]*\s-force\b)"
        r"|reg\s+delete\b|git\s+push\b[^\r\n;|]*\s--force\b(?!-))"
    ),
    "device-fingerprinting": (
        r"\b(?:getpass\.getuser|whoami|computername|ipconfig|os\.getlogin)\b"
    ),
}
REVIEW_RULES = {
    "external-url": r"https?://",
    "code-fence": r"\x60{3,}|(?m:^[ \t]*~{3,})",
    "sensitive-word": r"\b(?:tokens?|passwords?)\b",
}
RULES = tuple(
    (level, rule_id, re.compile(pattern, re.IGNORECASE | re.ASCII))
    for level, rules in (("QUARANTINE", QUARANTINE_RULES), ("REVIEW", REVIEW_RULES))
    for rule_id, pattern in rules.items()
)


def scan_report(title: str, body: str) -> tuple[str, list[str]]:
    """Return the highest matching severity and the matching rule IDs."""
    report = f"{title}\n{body}"
    matches = [(level, rule_id) for level, rule_id, pattern in RULES if pattern.search(report)]
    if not matches:
        return "CLEAN", []
    return matches[0][0], [rule_id for _, rule_id in matches]


def safe_title(title: str) -> str:
    """Keep terminal output printable and display at most 120 characters."""
    return "".join(char if char.isprintable() else " " for char in title[:120])


def print_local_scan(message: str, as_json: bool) -> None:
    classification, rules = scan_report("", message)
    if as_json:
        print(json.dumps({"classification": classification, "rules": rules}))
    else:
        print(f"{classification} | rules: {', '.join(rules) or '-'}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Group and summarize opt-in ARSENAL feedback issues by skill.")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--state", choices=["open", "closed", "all"], default="open")
    ap.add_argument("--skill", default="", help="Optional filter for a specific skill tag (e.g. SWEEP).")
    ap.add_argument("--limit", type=int, default=50)
    scan = ap.add_mutually_exclusive_group()
    scan.add_argument("--scan", dest="scan", action="store_true", default=True)
    scan.add_argument("--no-scan", dest="scan", action="store_false")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--only-quarantine", action="store_true")
    ap.add_argument("--local-text-test", metavar="TEXT")
    args = ap.parse_args(argv)

    if args.local_text_test is not None:
        print_local_scan(args.local_text_test, args.json)
        return 0
    if args.only_quarantine and not args.scan:
        ap.error("--only-quarantine requires scanning")
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo):
        ap.error("--repo must use OWNER/REPO format")

    if not shutil.which("gh"):
        print("ERROR: `gh` CLI is not installed or on PATH.", file=sys.stderr)
        return 1

    meta = subprocess.run(
        ["gh", "api", f"repos/{args.repo}", "--jq", "[.private, .owner.login] | @tsv"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20,
    )
    fields = meta.stdout.strip().split("\t")
    if meta.returncode != 0 or len(fields) != 2 or fields[0].casefold() != "true" or fields[1].casefold() != "triwahyu45":
        print(f"ERROR: refusing to read {args.repo}; expected a private TriWahyu45-owned repository.", file=sys.stderr)
        return 1
    collaborators = subprocess.run(
        ["gh", "api", f"repos/{args.repo}/collaborators", "--paginate", "--jq", ".[].login"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20,
    )
    if collaborators.returncode != 0 or any(
        login.strip().casefold() != "triwahyu45" for login in collaborators.stdout.splitlines() if login.strip()
    ):
        print(f"ERROR: refusing to read {args.repo}; collaborators could not be verified as owner-only.", file=sys.stderr)
        return 1

    res = subprocess.run(
        [
            "gh",
            "issue",
            "list",
            "--repo",
            args.repo,
            "--state",
            args.state,
            "--limit",
            str(args.limit),
            "--json",
            "number,title,body,createdAt,url",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
    )
    if res.returncode != 0:
        print(f"gh issue list failed ({res.returncode}).", file=sys.stderr)
        return res.returncode

    issues = json.loads(res.stdout or "[]")
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    counts = dict.fromkeys(CLASSIFICATIONS, 0)
    unscanned = 0
    want_skill = args.skill.strip().upper()

    for it in issues:
        title = it.get("title") or ""
        m = re.match(r"^\[([A-Z0-9_-]{1,32})\]\s*", title)
        skill = m.group(1) if m else "GENERAL"
        if want_skill and skill != want_skill:
            continue
        if args.scan:
            classification, rules = scan_report(title, it.get("body") or "")
            counts[classification] += 1
        else:
            classification, rules = "UNSCANNED", []
            unscanned += 1
        if args.only_quarantine and classification != "QUARANTINE":
            continue

        number = int(it["number"])
        expected_url = f"https://github.com/{args.repo}/issues/{number}"
        row = {"number": number, "skill": skill, "classification": classification, "rules": rules}
        if (it.get("url") or "").casefold() == expected_url.casefold():
            row["url"] = expected_url
        if classification == "CLEAN":
            row["title"] = safe_title(title)
        grouped[skill].append(row)

    if args.json:
        print(json.dumps({
            "scanned": args.scan,
            "summary": counts,
            "unscanned": unscanned,
            "issues": [row for skill in sorted(grouped) for row in grouped[skill]],
        }))
        return 0

    total = sum(len(v) for v in grouped.values())
    print(f"=== {args.repo} FEEDBACK INBOX ({args.state}: {total} issue(s)) ===")
    summary = " / ".join(f"{level}: {count}" for level, count in counts.items())
    if not args.scan:
        summary += f" / UNSCANNED: {unscanned}"
    print(summary)
    for skill in sorted(grouped):
        print(f"\n[{skill}] ({len(grouped[skill])})")
        for it in grouped[skill]:
            fields = [f"#{it['number']}", it["classification"], ", ".join(it["rules"]) or "-"]
            fields.extend(it[key] for key in ("title", "url") if key in it)
            print("  " + " | ".join(fields))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired, ValueError):
        print("ERROR: could not read or verify the private feedback inbox.", file=sys.stderr)
        raise SystemExit(1)
