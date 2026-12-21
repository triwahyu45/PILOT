# PILOT — Workspace Cleanliness & Cross-Session Continuity

![PILOT preview](social-preview.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Enforces strict scratch/temp file isolation so project roots stay clean, and preserves milestones, state schemas, and handoff continuity across chat sessions.

---

## Quick Install (Claude Code / Codex / Antigravity)

Clone this skill into your agent's global or project skills directory:

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/PILOT` |
| **Claude Code** | `~/.claude/skills/PILOT` | `.claude/skills/PILOT` |
| **OpenAI Codex** | `~/.codex/skills/PILOT` | `.agents/skills/PILOT` |

```bash
# Example (Antigravity / Claude Code / Codex — pick your path):
git clone https://github.com/triwahyu45/PILOT.git ~/.claude/skills/PILOT
```

---

## Requirements & Dependencies (For Agents)

- **Runtime / Tools**: None (100% workflow & governance skill)
- **MCP Servers**: None required
- **Related Skills**: None required
- **API Keys / Secrets**: None

---

## Included Files

- `SKILL.md` — Core workspace & continuity rules
- `scripts/sync_skills.py` — Two-layer pre-push security gate (deep secret/path scan + `--skillspector` audit) & `--check-github` sync checker for all 14 flagship skills + `NINGYO`
- `references/cleanliness-rules.md` — Scratch isolation & zero root-clutter rules
- `references/continuity-protocol.md` — Session start/milestone sync workflow
- `references/handoff-protocol.md`, `references/state-schema.md`, & `references/query-conversations.md`

## When to Trigger / Search Keywords

`pilot`, `workspace cleanliness`, `clean root`, `handoff`, `session continuity`, `what did we do last time`, `project state`

## Optional support

ARSENAL skills are free and open source under the MIT License. If you'd like to support maintenance, use [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).
