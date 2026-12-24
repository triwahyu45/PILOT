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

## Optional Support (Global & Indonesia)

All ARSENAL skills are **100% free & open source (MIT License)**. If this skill saved you time or helped your project, any optional tip genuinely helps keep it maintained and free for everyone!

| Platform | Best For | Payment Methods |
| :--- | :--- | :--- |
| **Direct QRIS** | **Indonesia · 0% Fee (Scan below)** | All m-Banking & E-Wallets (GoPay · DANA · OVO · ShopeePay) |
| [**SociaBuzz TRIBE**](https://sociabuzz.com/triwahyu45/tribe) | **Global / International** | PayPal · Visa · Mastercard · Amex · UnionPay · Apple Pay · Google Pay |
| [**Trakteer**](https://trakteer.id/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · Bank Transfer |
| [**Saweria**](https://saweria.co/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · ShopeePay · Virtual Account |

<p align="center">
  <img src="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png" width="220" alt="Direct QRIS DETRONICS ID - ELECTRONICS NMID ID1026581652942" /><br />
  <sub><b>DETRONICS ID - ELECTRONICS</b> · NMID: <code>ID1026581652942</code> · <a href="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png">Download QRIS</a></sub>
</p>

More skills, live demos & audio: [**ARSENAL Launcher**](https://triwahyu45.github.io/ARSENAL/#support-hub) · [**GitHub Hub**](https://github.com/triwahyu45/ARSENAL)
