# Elephant–Goldfish Spec-Driven Review Loop (`PILOT` Reference)

> Distilled from `google/elephant-goldfish-model` (Apache-2.0) — prevents long-session AI drift, blind spots, and unstated assumptions by separating **context-heavy drafting** from **fresh stateless review** before coding begins.

## 3 Roles (Always Separate)

| Role | Context | Responsibility |
| :--- | :--- | :--- |
| **Elephant** | Full project history, requirements, prior decisions | Interviews the user, explores options, and drafts the spec (`design_draft.md` or `concepts_brief.md`). **Writes zero implementation code.** |
| **Goldfish** | **Fresh stateless subagent** — ONLY the draft + referenced source files (zero earlier conversation!) | Reviews cold to surface missing assumptions, unclear requirements, edge cases, and build/test blind spots. |
| **User** | Goals, constraints, product trade-offs | Resolves trade-offs, picks which findings to fix, and approves the spec before coding. |

## Core Workflow (`Brainstorm → Draft → Goldfish Review → Resolve → Implement`)

1. **Brainstorm (`concepts_brief.md`):** Explore the problem, alternatives, and constraints with the user. Run a quick Goldfish check if the scope is large.
2. **Draft (`design_draft.md`):** Write the spec section by section — pause for user confirmation on major architectural choices before writing the next section.
3. **Goldfish Review (Fresh Subagent Required):** Spawn a fresh read-only subagent with **only** the draft path and relevant source file paths (do **not** summarize the chat history for it). Instruct it to check:
   - **Zoom-out architecture:** Does this actually fit the real repo and build/deploy scripts? (Watch for hidden workers/sub-builds skipped by the main build script!)
   - **Ambiguity & edge cases:** Undefined tie-breakers, duplicate/invalid inputs, failure recovery, migration safety.
   - **Clarity & verification plan:** Are acceptance criteria concrete and actually testable?
4. **Resolve:** Present consolidated findings concisely to the user. Apply only agreed changes to the spec; skip speculative extras.
5. **Implement & Drift Check:** Only after spec approval, write code. On mature repos, periodically compare checked-in docs (`docs/designs/` or `WORKSPACE_STATE.md`) against live source code and flag drift (`YYYY-MM-DD_DRIFT_REPORT.md`).

## Lite Mode (Small Changes)
For bug fixes, small refactors, or single-file edits, keep it light: write a 3–5 line spec + acceptance checks inline, sanity-check edge cases, and move directly to surgical implementation (never force heavy multi-stage docs onto tiny tasks).
