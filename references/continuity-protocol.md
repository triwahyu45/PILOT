---
name: workspace-continuity
description: Preserves, discovers, and synchronizes project state and conversation handoffs across multiple chat sessions in the same workspace. Triggers whenever starting a new conversation in an active project workspace, asking "what did we do last time", handing off tasks to a fresh chat, or updating workspace milestones.
---

# Workspace Continuity & Cross-Agent Handoff

Maintains continuity across conversations and AI runtimes using portable project files. The project state is the common record; chat databases are optional recall sources and are never required for another agent to resume.

---

## Scope & Trigger Context

- **Trigger Keywords**: "lanjutkan", "terakhir kita ngapain", "apa konteks workspace ini", "pindah chat", "ganti conversation", "new chat handoff", "workspace state", "resume previous work".
- **Trigger Events**:
  1. **Session Start (Turn 1)** in any workspace that has existing files or `.agents/WORKSPACE_STATE.md`.
  2. **Session Handoff**: When user prepares to open a fresh conversation or compact context.
  3. **Milestone Reached**: When major architectural decisions, bug fixes, or features are completed.

---

## Verified Paths, Commands & Schemas

| Purpose | Verified Path / Command | Behavior |
| :--- | :--- | :--- |
| **Workspace State File** | `<workspace>/.agents/WORKSPACE_STATE.md` | Persistent project memory loaded across chats |
| **Fallback Workspace Rules** | `<workspace>/AGENTS.md` or `.agents/rules/*.md` | Directory-level guidance |
| **Optional Antigravity Conversation DB** | Local Antigravity installation only | Private recall source when specifically useful; other runtimes cannot be assumed to have access |
| **Optional Workspace Summary Query** | See [references/query-conversations.md](./references/query-conversations.md) | Use only when the user references an Antigravity conversation and local recall is available |

---

## Proven Fast-Path Workflows

### 1. Turn-1 Context Discovery (When starting a new conversation)
1. Check `<workspace>/AGENTS.md` and `<workspace>/.agents/WORKSPACE_STATE.md`:
   - If state **exists**: Read the goal, verified facts, constraints, and next action; inspect referenced files/current repo state; then continue the next authorized action. Do not ask whether to execute when the task is already clear or authorized.
2. If **not found** but workspace has files:
   - Inspect project files and version-control state first. If the user explicitly refers to a prior Antigravity conversation, query local recall only when available; do not require it for other agents.
   - Bootstrap `.agents/WORKSPACE_STATE.md` from verified project artifacts using [references/state-schema.md](./references/state-schema.md), without inventing progress or copying transcripts.
   - Continue when intent is clear; ask only if a missing decision materially changes the deliverable and cannot be inferred from instructions, history, or files.

### 2. Live Milestone Sync (During ongoing conversation)
- Whenever a major component, migration, or fix is verified:
  - Update the current task, completed/verified work, and next actionable step in `<workspace>/.agents/WORKSPACE_STATE.md`.
  - Use repository-relative paths and keep it concise; include verification results and relevant constraints.

### 3. Pre-Handoff Bridge (Before user switches to a fresh chat)
- When conversation context is getting long or user says *"kita lanjut di chat baru"*:
  1. Run the cross-agent handoff routine in [references/handoff-protocol.md](./references/handoff-protocol.md).
  2. Write verified progress, real blockers, constraints, and the next concrete action into `<workspace>/.agents/WORKSPACE_STATE.md`.
  3. Briefly tell the user where state is saved when an actual handoff is happening. Do not force a handoff message for unrelated work.

---

## Dead-Ends, Pitfalls & Verified Fixes

- `[Dumping whole past transcripts]` -> `[Context bloat & token waste]` -> `[Only read/write concise 15-20 line state summaries in .agents/WORKSPACE_STATE.md]`.
- `[Relying only on in-memory chat history]` -> `[Lost completely on new conversation click]` -> `[Always persist state to disk inside <workspace>/.agents/]`.
- `[Assuming another runtime can read a private chat database]` -> `[Handoff fails outside that runtime]` -> `[Keep portable project state as the source; use private recall only as an optional supplement]`.
- `[Manual user copying between chats]` -> `[High friction and forgotten details]` -> `[Read project state on pickup and sync verified milestones before an actual handoff]`.

---

## Token-Saving Shortcuts

- **Lazy Read:** Read only the first 50 lines of `.agents/WORKSPACE_STATE.md` during Turn 1.
- **Selective SQLite Query:** When checking past chats, query only `title`, `preview`, and `last_modified_time` for the active workspace URI; never dump raw chat logs.

---

## Reference Sub-Modules

- [references/state-schema.md](./references/state-schema.md) — Standard markdown schema for `WORKSPACE_STATE.md`.
- [references/query-conversations.md](./references/query-conversations.md) — Fast SQLite query script for past workspace conversations.
- [references/handoff-protocol.md](./references/handoff-protocol.md) — Step-by-step protocol for cleanly switching conversations.
