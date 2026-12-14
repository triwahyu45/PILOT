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
- **Full Sync Verification**: Run `python scripts/sync_skills.py --check-github` to validate all 22 flagship skills + `NINGYO` against GitHub.
- **Maintainer Feedback Inbox**: Run `python -B scripts/triage_feedback.py` to list and group opt-in bug reports, feature gaps, and community learnings submitted to `triwahyu45/ARSENAL`.
- **Continuous Skill Learning & Eval Loop**: Run `python -B scripts/distill_lessons.py` to mine `lessons.jsonl`, `corrections-inbox.jsonl`, `skill-usage.json`, and `opencode.db` tool errors into flagship Pitfall upgrades, apply [`references/recursive-harnessing.md`](references/recursive-harnessing.md) (Contrastive Propose–Probe–Compose across the 8 harness components + `(cue, lesson, evidence)` reflection on hard tasks), and run `python -B scripts/eval_skills.py --audit --check-evals` (or `--live --skill <NAME>`) to verify trigger hygiene, structural completeness, and `evals/evals.json` benchmarks.
- **Sync `ARSENAL` Hub**: Whenever adding a new flagship skill or shipping a major upgrade, update `triwahyu45/ARSENAL` (`README.md`, `install.ps1`, `install.sh`) so installers and catalog stay in sync.

1. **Zero Root Clutter**: Never drop temporary `.py`, `.ps1`, `.bat`, `.sh`, or test artifacts into workspace roots; isolate them in the designated scratch directory.
2. **Session Continuity, Recall & Multi-Agent Bridge**: On new chats in an active project, check existing handoff/state docs first; pair with installed local **`orbit-bridge`** (Antigravity ↔ OpenCode V2 3-Lane NIM delegation), **`antigravity-recall`** (local FTS5 chat corpus), **`notebooklm-memory`** (cloud semantic recall via `nlm`), and **`graphify`** (codebase knowledge graph). On major milestones, update project state cleanly so the next session resumes with zero lost context.
3. **Skill Routing & Short Flagship Naming**: Merge domain knowledge into the matching 1-word UPPERCASE flagship skill (`references/`) when relevant; **create a new standalone 1-word ALL-CAPS flagship skill** whenever a learned domain is genuinely unrelated to all existing skills (never create long hyphenated standalone global skill folders).
4. **Mandatory Post-Study Media & Clone Cleanup**: Immediately delete temporary downloaded study videos/audio (`.mp4`, `.wav`, raw frames, `.info.json`) and temporary `gh_push*` git clone directories after finishing skill absorption or push so disk stays clean.
5. **Surgical Minimal-Diff Discipline**: Prefer the smallest reversible change that fully solves the task with zero speculative abstractions or unrelated edits *(pairs with installed local `karpathy-guidelines` & `ponytail` kits)*.
6. **Background Log & SSD Wear Hygiene (Issue #1641)**: Never leave noisy dev servers, watchers, or unbounded stdout commands running in background tasks; silence progress output or redirect to a dedicated file (`> run.log 2>&1`) so agent task logs stay `< 100 KB` and avoid quadratic SSD write amplification.

---

## Mandatory Self-Audit Gate

Before declaring any workspace cleanup, handoff, or skill push complete:
1. Verify workspace root has zero stray temporary scripts/media/clones and `WORKSPACE_STATE.md` reflects actual verified milestones.
2. Run `python -B scripts/sync_skills.py --skill <NAME> --skillspector` and confirm 0 secret/path hits and 0 CRITICAL/actionable HIGH findings.

## Feedback & Learning (Opt-In)
- **One-Time Consent (`~/.config/arsenal/feedback.json`):** Default is OFF. On the first bug/gap or verified learning when this file does not exist yet, ask the user **once** (`[y/N]`) and save `{"enabled": true|false, "repo": "triwahyu45/ARSENAL"}` so standalone installs never nag twice.
- **When `"enabled": true` & User Approves Preview:** Redact all secrets, tokens, emails, private IPs, and user paths first (zero silent telemetry). Run `python -B ~/.config/arsenal/report_feedback.py --skill PILOT --kind bug|learning --title "..." --summary "..." [--fix "..."] [--submit]` if present; otherwise (standalone) run `gh issue create --repo triwahyu45/ARSENAL --label "feedback,bug|learning" --title "[PILOT] ..." --body "..."` or output a 1-click pre-filled `https://github.com/triwahyu45/ARSENAL/issues/new?...` URL.
