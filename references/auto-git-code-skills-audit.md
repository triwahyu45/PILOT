# Auto-Git Standard Audit — All Installed Global Skills

Audit scope: all 39 folders under `skills/` (classified by ownership, primary workload type, `SKILL.md` line count before edit, and Auto-Git applicability).

## Standard Rule Applied

For every handmade code-based flagship skill (and `ARSENAL` hub / local `gravitydex` helper), `SKILL.md` includes a concise **Auto-Git (Mandatory for Code Projects)** block enforcing:
1. Auto `git init` + binary-safe `.gitignore` (ignore heavy renders, proxies, raw media, caches, build artifacts, secrets/`.env`) when creating or entering a code-based project lacking `.git`.
2. Structured `git commit` (`feat:` / `fix:` / `chore:`) after every verified feature, bugfix, or state/config iteration.

All modified `SKILL.md` files remain strictly `<= 200` lines and pass the Two-Layer Pre-Push Gate (`sync_skills.py --skill <LIST> --skillspector`). Third-party skills are strictly untouched and never pushed.

## Full Skill Inventory (39 Skills)

| Slug | Ownership | Repo (`triwahyu45/*`) | Type | Pre-Edit Lines | Auto-Git Applied? | Ignore Notes (Heavy / Secret Files) |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `aegis` | handmade_flagship | `AEGIS` | code_based | 43 | Yes | `node_modules/`, `.venv/`, coverage, `.env`, secrets |
| `arsenal` | handmade_hub | `ARSENAL` | code_based (hub) | 67 | Yes | temp staging/clones, `.env`, local caches |
| `atelier` | handmade_flagship | `ATELIER` | code_based | 64 | Yes | `.blend1`, renders/frames, `.mp4`/`.exr`, logs |
| `director` | handmade_flagship | `DIRECTOR` | code_based (spec/JSON) | 72 | Yes | rendered previews, temp media, downloaded refs |
| `echo` | handmade_flagship | `ECHO` | code_based | 72 | Yes | downloaded `.wav`/`.mp3`/`.flac` beds, cache |
| `forge` | handmade_flagship | `FORGE` | code_based | 87 | Yes | heavy `.step`/`.stl`/`.glb` exports if large, temp previews |
| `gravitydex` | handmade_local | *(local only — no push)* | code_based | 91 | Yes (local) | state snapshots, handoffs, logs, `.env` |
| `kagami` | handmade_flagship | `KAGAMI` | code_based | 76 | Yes | `.vrm`/`.vroid` binaries, `.mp4`, frames, node/dist caches |
| `kitsune` | handmade_flagship | `KITSUNE` | code_based | 45 | Yes | ADB screenshots, session cookies, `.env`, tokens |
| `kura` | handmade_flagship | `KURA` | code_based | 74 | Yes | `assets/cc0_cache/`, fetched GLBs/HDRIs |
| `lens` | handmade_flagship | `LENS` | code_based | 86 | Yes | raw `.mp4`, extracted PNG frames, contact sheets, `.env` |
| `nova` | handmade_flagship | `NOVA` | code_based | 89 | Yes | checkpoints, `.pt`/`.safetensors`/`.onnx`, datasets, `.env` |
| `pilot` | handmade_flagship | `PILOT` | code_based | 50 | Yes | scratch/temp clones, logs, `.env`, caches |
| `prism` | handmade_flagship | `PRISM` | code_based | 50 | Yes | `node_modules/`, `dist/`, Playwright screenshots, `.env` |
| `razor` | handmade_flagship | `RAZOR` | code_based | 66 | Yes | local logs, temp artifacts, caches |
| `samurai` | handmade_flagship | `SAMURAI` | code_based | 99 | Yes | rendered `.mp4`, frame dumps, temp QA dirs |
| `scribe` | handmade_flagship | `SCRIBE` | non_code (writing primary; has `copy_lint.py`) | 52 | No (optional note only if script repo) | Pure writing/copy drafts; Auto-Git applies via `workspace-continuity` if paired with code repo |
| `signal` | handmade_flagship | `SIGNAL` | code_based | 75 | Yes | scraped JSON dumps, transcripts/media, caches |
| `sonic` | handmade_flagship | `SONIC` | code_based | 67 | Yes | `.wav`/`.mp3`/`.flac` stems, raw VO/TTS caches |
| `stack` | handmade_flagship | `STACK` | code_based | 66 | Yes | Docker volumes, downloaded models, `.env`, scraped dumps |
| `studio` | handmade_flagship | `STUDIO` | code_based | 86 | Yes | `.mp4`/`.mov`/`.mkv`, proxies, `.wav`/`.mp3`, frames, `node_modules/` |
| `sweep` | handmade_flagship | `SWEEP` | code_based | 78 | Yes | local audit logs, temp reports |
| `titan` | handmade_flagship | `TITAN` | code_based | 48 | Yes | `.pio/`, `build/`, firmware bins, datasets, weights |
| `warp` | handmade_flagship | `WARP` | code_based | 40 | Yes | local logs, backup reg dumps, secrets |
| `xray` | handmade_flagship | `XRAY` | code_based | 49 | Yes | untrusted `.apk`/firmware dumps, PCAPs, decompiled blobs |
| `antigravity-recall` | third_party / local | *(never push)* | third_party | 145 | No (untouched) | Untouched per third-party/non-flagship rule |
| `caveman` | third_party | *(never push)* | third_party | 89 | No (untouched) | Untouched per third-party rule |
| `ffmpeg-skill` | third_party | *(never push)* | third_party | 220 | No (untouched) | Untouched per third-party rule |
| `graphify` | third_party | *(never push)* | third_party | 885 | No (untouched) | Untouched per third-party rule |
| `gsap-skills` | third_party | *(never push)* | third_party | 23 | No (untouched) | Untouched per third-party rule |
| `karpathy-guidelines` | third_party | *(never push)* | third_party | 67 | No (untouched) | Untouched per third-party rule |
| `music-production` | third_party | *(never push)* | third_party | 219 | No (untouched) | Untouched per third-party rule |
| `notebooklm-memory` | third_party / local | *(never push)* | third_party | 67 | No (untouched) | Untouched per third-party rule |
| `orbit-bridge` | third_party / local | *(never push)* | third_party | 63 | No (untouched) | Untouched per third-party/non-flagship rule |
| `ponytail` | third_party | *(never push)* | third_party | 48 | No (untouched) | Untouched per third-party rule |
| `remotion-best-practices` | third_party | *(never push)* | third_party | 125 | No (untouched) | Untouched per third-party rule |
| `reverse-engineer-anything` | third_party | *(never push)* | third_party | 676 | No (untouched) | Untouched per third-party rule |
| `systematic-debugging` | third_party | *(never push)* | third_party | 283 | No (untouched) | Untouched per third-party rule |
| `test-driven-development` | third_party | *(never push)* | third_party | 330 | No (untouched) | Untouched per third-party rule |

## Summary Counts

- **Total skills scanned:** 39
- **Handmade public flagships (`triwahyu45/*`):** 23 (22 code-based updated + pushed; `scribe` non-code primary)
- **Handmade hub (`triwahyu45/ARSENAL`):** 1 (updated + pushed)
- **Handmade local-only (`gravitydex`):** 1 (updated locally only — never pushed)
- **Third-party / local non-flagship:** 14 (0 modified, 0 pushed)
