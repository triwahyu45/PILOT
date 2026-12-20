---
name: pilot
description: Workspace Cleanliness, Cross-Session Continuity & Pre-Push Security Gate enforcing zero root clutter, state handoffs, and two-layer secret + SkillSpector audits before GitHub pushes. Use when organizing workspaces, resuming multi-session projects, or auditing skills before push. Do NOT use for token-diet response compression (use razor).
license: MIT
compatibility: Windows/Cross-platform, Python 3.10+, Git, gh CLI, SkillSpector
---

# Workspace Autopilot

Combines **Workspace Cleanliness** (`references/cleanliness-rules.md`) with **Cross-Session Continuity** (`references/continuity-protocol.md`) so every project stays clutter-free and resumable across chat sessions.

---

## Core Rules & One-Click Audit

- **Mandatory Pre-Install Security Gate**: Before installing or enabling any third-party skill, plugin, MCP server, or CLI (`npx`, `pip`, `uv tool`, `cli-hub install`, `agy plugin install`), verify repo/license/source (`cli-hub info <app>`), scan skills/plugins with **NVIDIA SkillSpector** (`skillspector scan <path> --no-llm`), and abort on any unreviewed `CRITICAL`/`HIGH` finding.
- **Mandatory Two-Layer Pre-Push Gate**: Before ANY public GitHub push, run `python scripts/sync_skills.py --skill <NAME> --skillspector` (deep secret/token/path scan + NVIDIA SkillSpector 0 `CRITICAL`/`HIGH` audit; add `--allow-vendored-ae1` only for `SAMURAI`).
- **Full Sync Verification**: Run `python scripts/sync_skills.py --check-github` to validate all 23 flagship skills + `NINGYO` against GitHub.
- **Private Maintainer Feedback Inbox**: Run `python -B scripts/triage_feedback.py` (with `--scan` quarantine screening) to list and group redacted opt-in reports from the owner-only private `triwahyu45/ARSENAL-INBOX`. `triage_feedback.py` quarantines malicious/prompt-injection/exfiltration/credential-harvesting reports before manual review and never auto-merges. The reporter verifies repository privacy and owner-only access; if no private inbox exists, reports remain local. Never use public ARSENAL issues as a fallback for private reports.
- **Continuous Skill Learning & Eval Loop**: Run `python -B scripts/distill_lessons.py` to mine `lessons.jsonl`, `corrections-inbox.jsonl`, `skill-usage.json`, and `opencode.db` tool errors into flagship Pitfall upgrades, apply [`references/recursive-harnessing.md`](references/recursive-harnessing.md) (Contrastive Propose–Probe–Compose across the 8 harness components + `(cue, lesson, evidence)` reflection on hard tasks), and run `python -B scripts/eval_skills.py --audit --check-evals` (or `--live --skill <NAME>`) to verify trigger hygiene, structural completeness, and `evals/evals.json` benchmarks.
- **Sync `ARSENAL` Hub**: Whenever adding a new flagship skill or shipping a major upgrade, update `triwahyu45/ARSENAL` (`README.md`, `install.ps1`, `install.sh`) so installers and catalog stay in sync.

1. **Zero Root Clutter**: Never drop temporary `.py`, `.ps1`, `.bat`, `.sh`, or test artifacts into workspace roots; isolate them in the designated scratch directory.
2. **Session Continuity & Multi-Agent Bridge**: On new chats in an active project, check `.agents/WORKSPACE_STATE.md`, `AGENTS.md`, and current project files before acting. Use the portable protocol in [`references/agent-bridge.md`](../arsenal/references/agent-bridge.md) for handoffs among Codex, Antigravity, Claude Code, OpenCode, DeepSeek Harness, and other agents. Add `orbit-bridge`, `antigravity-recall`, `notebooklm-memory`, or `graphify` only when their specific capability is useful; none is a required dependency. On milestones, update project state so another agent can resume from verified facts and an actionable next step.
3. **Skill Routing & Short Flagship Naming**: Merge domain knowledge into the matching 1-word UPPERCASE flagship skill (`references/`) when relevant; **create a new standalone 1-word ALL-CAPS flagship skill** whenever a learned domain is genuinely unrelated to all existing skills (never create long hyphenated standalone global skill folders).
4. **Mandatory Post-Study Media & Clone Cleanup**: Immediately delete temporary downloaded study videos/audio (`.mp4`, `.wav`, raw frames, `.info.json`) and temporary `gh_push*` git clone directories after finishing skill absorption or push so disk stays clean.
5. **Surgical Minimal-Diff Discipline**: Prefer the smallest reversible change that fully solves the task with zero speculative abstractions or unrelated edits *(pairs with installed local `karpathy-guidelines` & `ponytail` kits)*.
6. **Background Log & SSD Wear Hygiene (Issue #1641)**: Never leave noisy dev servers, watchers, or unbounded stdout commands running in background tasks; silence progress output or redirect to a dedicated file (`> run.log 2>&1`) so agent task logs stay `< 100 KB` and avoid quadratic SSD write amplification.

---

## Mandatory Self-Audit Gate

Before declaring any workspace cleanup, handoff, or skill push complete:
1. Verify workspace root has zero stray temporary scripts/media/clones and `WORKSPACE_STATE.md` reflects actual verified milestones.
2. Run `python -B scripts/sync_skills.py --skill <NAME> --skillspector` and confirm 0 secret/path hits and 0 CRITICAL/actionable HIGH findings.

## Weekly Update Check (Read-Only)

At most once every 7 days, if `~/.config/arsenal/check_updates.py` exists, run `python -B ~/.config/arsenal/check_updates.py --quiet`. It compares local commit SHAs against public `triwahyu45/ARSENAL/skills.lock` over HTTPS with zero telemetry, zero user/device identifiers, and never auto-overwrites files. When an update exists, notify the user with the manual update command (`git pull --ff-only` or re-run the installer); stay silent otherwise. Disable anytime with `--disable`.

## Optional Skill Feedback (One-Time Consent)

The ARSENAL installer asks once (default **off**). Standalone setup may offer the same choice once during installation. During tasks, missing or outdated `~/.config/arsenal/feedback.json` means off. Never interrupt work for feedback or queue reports without opt-in. Consent applies across ARSENAL skills and can be revoked with `python -B ~/.config/arsenal/report_feedback.py --consent off`.

When the user explicitly reports a problem, correction, or improvement to this skill, an opted-in agent may submit only the skill name, category, concise generalized summary, and optional verified fix. Never copy raw prompts, transcripts, files, user/account identifiers, credentials, or passive usage data. Do not ask again for each report after consent.

Use `python -B ~/.config/arsenal/report_feedback.py --skill SKILL --kind correction|bug|feature|learning --title "short title" --summary "sanitized summary" [--fix "verified fix"] --submit`. The helper verifies an owner-only private inbox; if it is unavailable, it keeps the redacted report in the local outbox. Never submit to a public repo, issue, discussion, or URL. If the helper is missing, do not create a public fallback.

