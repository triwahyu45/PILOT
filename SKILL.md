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
- **Standard Project Layouts**: All ARSENAL skills use [the six folder blueprints](references/project-folder-blueprints.md) when starting a project.
- **Golden Starter**: [`templates/WORKSPACE_STATE.template.md`](templates/WORKSPACE_STATE.template.md) (concise cross-session handoff template, zero secrets).

- **Mandatory Pre-Install Security Gate**: Before installing or enabling any third-party skill, plugin, MCP server, or CLI (`npx`, `pip`, `uv tool`, `cli-hub install`, `agy plugin install`), verify repo/license/source (`cli-hub info <app>`), scan skills/plugins with **NVIDIA SkillSpector** (`skillspector scan <path> --no-llm`), and abort on any unreviewed `CRITICAL`/`HIGH` finding.
- **Mandatory Two-Layer Pre-Push Gate**: Before ANY public GitHub push, run `python scripts/sync_skills.py --skill <NAME> --skillspector` (deep secret/token/path scan + NVIDIA SkillSpector 0 `CRITICAL`/`HIGH` audit; add `--allow-vendored-ae1` only for `SAMURAI`).
- **Full Sync Verification**: Run `python scripts/sync_skills.py --check-github` to validate all 25 flagship skills + `NINGYO` against GitHub.
- **Private Maintainer Feedback Inbox**: Run `python -B scripts/triage_feedback.py` (with `--scan` quarantine screening) to list and group redacted opt-in reports from the owner-only private `triwahyu45/ARSENAL-INBOX`. `triage_feedback.py` quarantines malicious/prompt-injection/exfiltration/credential-harvesting reports before manual review and never auto-merges. The reporter verifies repository privacy and owner-only access; if no private inbox exists, reports remain local. Never use public ARSENAL issues as a fallback for private reports.
- **Continuous Skill Learning & Eval Loop**: Run `python -B scripts/distill_lessons.py` to mine `lessons.jsonl`, `corrections-inbox.jsonl`, `skill-usage.json`, and `opencode.db` tool errors into flagship Pitfall upgrades, apply [`references/recursive-harnessing.md`](references/recursive-harnessing.md) (Contrastive Propose–Probe–Compose across the 8 harness components + `(cue, lesson, evidence)` reflection on hard tasks), and run `python -B scripts/eval_skills.py --audit --check-evals` (or `--live --skill <NAME>`) to verify trigger hygiene, structural completeness, and `evals/evals.json` benchmarks.
- **Sync `ARSENAL` Hub**: Whenever adding a new flagship skill or shipping a major upgrade, update `triwahyu45/ARSENAL` (`README.md`, `install.ps1`, `install.sh`) so installers and catalog stay in sync.

1. **Zero Root Clutter**: Never drop temporary `.py`, `.ps1`, `.bat`, `.sh`, or test artifacts into workspace roots; isolate them in the designated scratch directory.
2. **Session Continuity & Multi-Agent Bridge**: On new chats in an active project, check `.agents/WORKSPACE_STATE.md`, `AGENTS.md`, and current project files before acting. Use the portable protocol in [`ARSENAL/references/agent-bridge.md`](https://github.com/triwahyu45/ARSENAL/blob/main/references/agent-bridge.md) for handoffs among Codex, Antigravity, Claude Code, OpenCode, DeepSeek Harness, and other agents. Add `orbit-bridge`, `antigravity-recall`, `notebooklm-memory`, or `graphify` only when their specific capability is useful; none is a required dependency. On milestones, update project state so another agent can resume from verified facts and an actionable next step.
3. **Skill Routing & Short Flagship Naming**: Merge domain knowledge into the matching 1-word UPPERCASE flagship skill (`references/`) when relevant; **create a new standalone 1-word ALL-CAPS flagship skill** whenever a learned domain is genuinely unrelated to all existing skills (never create long hyphenated standalone global skill folders).
4. **Mandatory Post-Study Media & Clone Cleanup**: Immediately delete temporary downloaded study videos/audio (`.mp4`, `.wav`, raw frames, `.info.json`) and temporary `gh_push*` git clone directories after finishing skill absorption or push so disk stays clean.
5. **Surgical Minimal-Diff Discipline**: Prefer the smallest reversible change that fully solves the task with zero speculative abstractions or unrelated edits *(pairs with installed local `karpathy-guidelines` & `ponytail` kits)*.
   - **Elephant–Goldfish Spec Review Loop**: For multi-file features or risky changes, follow [`references/elephant-goldfish-spec-review.md`](references/elephant-goldfish-spec-review.md) (*Elephant* drafts the spec without coding → fresh stateless *Goldfish* subagent reviews draft + live code cold → user approves before implementation).
6. **Background Log & SSD Wear Hygiene (Issue #1641)**: Never leave noisy dev servers, watchers, or unbounded stdout commands running in background tasks; silence progress output or redirect to a dedicated file (`> run.log 2>&1`) so agent task logs stay `< 100 KB` and avoid quadratic SSD write amplification.

---

## Manifest-Tagging Character Consistency & Token-Saving Skill Splitting

Absorbed from `@teguh_adhan` Threads post (`teguh@bays.digital`): character-consistent studio design where **base plain character is never built directly** — it must always be called from a codebase template. Metadata parameter mismatch triggers an error and forces a rebuild, keeping every character aligned with existing guidelines no matter how many are produced. Paired with **manifest tagging**: skills are split into small focused pieces so agents read only what is in use, minimizing token usage instead of loading everything upfront.

Add these as enforced rules when building character studios, AI agents, or multi-skill toolchains:

- **Base Plain Character Ban**: Never construct a base plain character/agent directly. Always instantiate from a codebase template that locks guidelines.
- **Metadata Mismatch = Rebuild**: Any parameter/metadata mismatch must raise an error and force a full rebuild before proceeding — never silently drift.
- **Manifest Tagging**: Tag each skill/agent with its domain scope; agents load only tagged skills currently in use to minimize token consumption.

## Quick Workflow

0. Run `python -B scripts/scaffold_project.py init <path> --type <type>` at project start and `python -B scripts/scaffold_project.py audit <path> --type <type> --strict` before handoff or push.
1. Read `.agents/WORKSPACE_STATE.md` (or copy `templates/WORKSPACE_STATE.template.md` if missing) before acting.
2. Keep temporary scripts/media/clones strictly inside scratch dirs — zero root clutter.
3. Run `python -B scripts/sync_skills.py --skill <NAME> --skillspector` before any public GitHub push.
4. Update `WORKSPACE_STATE.md` and commit verified changes cleanly.

## Top Pitfalls

- **Pushing before Layer 1+2 gate:** Never push without 0 secret hits and 0 CRITICAL/HIGH SkillSpector findings.
- **Root clutter & stale clones:** Delete temp study videos and `gh_push*` dirs right after finishing.
- **Noisy background logs:** Redirect long command stdout to a file so task logs stay `< 100 KB`.
- **Silent metadata drift:** Rebuild from template whenever manifest parameters mismatch.

## Example Prompt → Output

- *Prompt:* "Audit and prepare the `PILOT` skill for push to GitHub."
- *Output:* Clean workspace root, updated `WORKSPACE_STATE.md`, and `sync_skills.py --skill PILOT --skillspector` exit `0`.

## Mandatory Self-Audit Gate

Before declaring any workspace cleanup, handoff, or skill push complete:
1. Verify workspace root has zero stray temporary scripts/media/clones and `WORKSPACE_STATE.md` reflects actual verified milestones.
2. Run `python -B scripts/sync_skills.py --skill <NAME> --skillspector` and confirm 0 secret/path hits and 0 CRITICAL/actionable HIGH findings.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. repo layout (`single / monorepo`), agent target (`AGENTS.md` + pointers), and handoff depth) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: PILOT` (or `Skill: PILOT (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary/secret `.gitignore` (heavy media, caches, builds, scratch/clones, logs, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified feature, bugfix, or state iteration (`references/auto-git-code-skills-audit.md`).

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill PILOT --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).