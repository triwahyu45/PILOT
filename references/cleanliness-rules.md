---
name: agent-workspace-cleanliness
description: Enforces strict directory isolation for agent scratch files, test scripts (.ps1, .py, .bat, .sh), experimental programs, and installers. Ensures the workspace root and user directories are never cluttered with loose temporary files.
---

# Agent Workspace Cleanliness & Experiment Isolation

This skill defines mandatory hygiene standards for creating and managing files during agent tasks, experiments, automation runs, and testing.

## Core Rules

### 1. Root Directory Protection
- **Never write loose scripts or artifacts to the workspace root directory.**
- Extensions that must NEVER be dumped loose into root:
  - Scripts: `.ps1`, `.bat`, `.cmd`, `.py`, `.sh`, `.js`
  - Binaries / Packages: `.exe`, `.msi`, `.apk`, `.deb`, `.dex`
  - Temporary test logs & dumps: `*.log`, `*_dump.txt`, `TEST_*.md`, `scratch.*`

### 2. Isolation of Experiments & Automation
- When writing automation scripts, proofs of concept, or exploratory tests, always create a dedicated subfolder:
  ```
  _Agent_Experiments/
    ├── <Topic_Name>/
    │     ├── scripts/
    │     ├── tests/
    │     └── README.md
  ```
- If the work belongs to an existing subproject (e.g. `Detronics`, `AbhinayaUNY_Web`), keep all scripts within that project's existing folder structure (e.g., `Detronics/scripts/`).

### 3. Installer Management
- All downloaded or utility installers must be stored in `_Master_Installer/`:
  - `_Master_Installer/*.exe`
  - `_Master_Installer/*.msi`
- Do not let installers linger loose in the root folder alongside documents or projects.

### 4. Cleanup After Completion
- Before concluding a task, review files created during execution.
- Immediately delete temporary downloaded reference videos/audio (`.mp4`, `.wav`, raw frame dumps, `.info.json`) and temporary `gh_push*` staging clones after skill absorption or GitHub push completes (keep only lightweight contact sheets referenced by active user-facing artifacts).
- Delete one-off throwaway test scripts with user consent, or move persistent tools into the appropriate project/experiments subfolder.

---

## Verified Pitfalls & Hygiene Guardrails

1. **Bare-Filename Root Clutter Trap (`workspace-bare-filename-trap`)**:
   - Never save debug outputs with bare relative filenames (e.g. `im.save("cand_s03.png")`) from the workspace root CWD — subagents and scripts will scatter loose PNG/log files across the root directory.
   - Always resolve debug crops/artifacts into a dedicated project debug subfolder (`<ProjectFolder>/debug/` or `_Agent_Experiments/`) or OS temp dir (`tempfile.gettempdir()`), clean them up after inspection, and enforce a write/shell safety gate (`BARE_WRITE_RE`) against bare root writes.
2. **Teammate & Upstream Repo Isolation (`teammate-repo-isolation`)**:
   - Keep teammate-owned or upstream-synced repositories completely untouched in their tracked files so team syncs (e.g. shared firmware/Mini-PC repos) are never overwritten or conflicted.
   - Place all custom code, probes, and experiments in separate untracked directories, external scripts, or dedicated isolated branches.
3. **Binary Version-Drift & Reproducibility Check (`opt-exe-divergence`)**:
   - When compiled helper binaries exist in both a shared `scripts/` folder and a copied run directory, verify SHA-256 hash parity before and after runs, always launch the runner from the exact directory whose binary was audited, and log the producing binary's SHA-256 alongside results.
4. **Windows Node.js ESM Path & Output-Dir Redirection (`esm-output-isolation`)**:
   - On Windows, Node.js ESM rejects raw absolute drive-letter imports (`d:/...` throws `ERR_UNSUPPORTED_ESM_URL_SCHEME`); always use relative paths or `pathToFileURL()`.
   - When copying runner scripts into an isolated run directory (e.g. `seeds/`), update both top-level and inline worker imports plus hardcoded `OUT_DIR` constants so shared baseline skeletons stay strictly read-only and all writes land inside the isolated folder.

