# Cross-Conversation and Cross-Agent Handoff Protocol

Follow this protocol whenever a conversation reaches its token limit, the user starts a new chat, switches AI agents, or work changes focus between major features in the same workspace. The handoff is a project artifact, not a transcript; it must be usable without knowing which agent wrote it.

---

## The 4-Step Handoff Sequence

### Step 1: Capture the In-Flight State
Record only information another agent needs to continue:
1. **Goal and status**: what the user asked for, what is complete, and what is in progress.
2. **Verified facts**: files/artifacts changed, checks actually run, and their results.
3. **Open work**: blockers or decisions that truly require the user, followed by the next concrete action the agent can take.
4. **Constraints**: relevant tools, privacy, GUI/headless, and external-action limits.
Do not copy raw prompts, conversation logs, credentials, or unrelated personal data.

### Step 2: Update `<workspace>/.agents/WORKSPACE_STATE.md`
Update `.agents/WORKSPACE_STATE.md` using [`state-schema.md`](state-schema.md). Use repository-relative paths and commands that work from the project root. Preserve prior verified decisions; replace stale next actions. Keep it concise and never write machine-specific absolute paths or secrets.

### Step 3: Provide the Handoff Brief to the User
If a new conversation or agent handoff is actually happening, tell the user briefly that state is saved and name the next action. Do not force a handoff message at the end of unrelated work.

### Step 4: First-Turn Resume in the New Conversation
When resuming in any agent:
1. Read the project instructions and `.agents/WORKSPACE_STATE.md`, then inspect the referenced files and current repository state.
2. Treat the state file as context, not a new authorization. Preserve the user's latest instructions and do not repeat already granted permissions.
3. Continue the next clear, authorized action. Ask only for a material decision or approval that cannot be inferred from instructions, files, history, or existing authorization.
