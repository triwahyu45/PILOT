# Standard project folder blueprints
## Universal hygiene

- At root, keep only `README.md`, `.gitignore`, and config manifests or lockfiles
  such as `package.json`, `pyproject.toml`, and `platformio.ini`.
- Put temporary crops, logs, and stills in gitignored `debug/`. Create it on
  demand for `docs`. Purge scratch artifacts after QA.
- Name projects and files `YYYY-MM-DD_slug`, `snake_case`, or `kebab-case`.
  Use no spaces in CLI or build paths. Version outputs with `_v01`, `_v02`, etc.
- Keep runnable project helpers in `scripts/` where the blueprint includes it.
  Keep handoff state and project-local agent skills in `.agents/`.
- All ARSENAL skills call `scaffold_project.py init` at project start and
  `scaffold_project.py audit` before handoff or push.

From the PILOT skill directory:
```text
python -B scripts/scaffold_project.py list --json
python -B scripts/scaffold_project.py init <project> --type video --dry-run
python -B scripts/scaffold_project.py init <project> --type video
python -B scripts/scaffold_project.py audit <project> --type video --strict
```

Add `--git-init` to initialize a local Git repository. Init creates missing
folders, `.gitignore`, `README.md`, and `.agents/WORKSPACE_STATE.md`. Review
existing ignore rules manually. Use `--json` for automation.

Audit checks root files against a manifest allowlist and common
`*.config.<extension>` names, and reports missing folders when given a type.
Its `clean` field requires both lists to be empty. It exits 1 for root clutter
and, with `--strict`, for missing folders as well. It makes no changes.

All generated ignore files include `/debug/`, `.DS_Store`, `Thumbs.db`,
`.env*`, and `*.log`. The additions for each blueprint appear below.

## video · DIRECTOR / SAMURAI / STUDIO / SONIC / LENS
```text
|-- 00_brief/          Shot list, storyboard, and delivery brief
|-- 01_assets/         Inputs for the edit
|   |-- raw/           Original footage and captures
|   |-- audio/         Voice, music, and sound effects
|   |-- images/        Stills and graphics
|   +-- fonts/         Project font files
|-- 02_project/        Editable timelines and motion project files
|-- 03_renders/        Rendered deliverables
|   |-- drafts/        Review renders and proxies
|   +-- final/         Approved delivery renders
|-- debug/             QA frames and logs
|-- scripts/           Render and media-processing helpers
+-- .agents/           Handoff state and project-local skills
```
Ignore `/03_renders/drafts/`.

## cad3d · FORGE / ATELIER / KURA / KAGAMI
```text
|-- 00_specs/          Requirements, dimensions, and tolerances
|-- 01_refs/           Reference imagery and data
|-- 02_cad/            Editable model sources
|   |-- parts/         Individual components and source models
|   |-- assemblies/    Component assemblies and assembled scenes
|   +-- drawings/      Editable technical drawings
|-- 03_exports/        Exchange and fabrication files
|   |-- step/          STEP solids and assemblies
|   |-- stl/           STL meshes for fabrication
|   +-- glb/           GLB meshes and scenes for delivery
|-- 04_renders/        Rendered views
|   |-- previews/      Review and test views
|   +-- final/         Approved renders
|-- scripts/           Modeling and export automation
|-- debug/             Diagnostic geometry and logs
+-- .agents/           Handoff state and project-local skills
```
Ignore `/04_renders/previews/` and `*.blend1` Blender backups.

## software · PRISM / AEGIS / STACK
```text
|-- src/               Application and library sources
|-- public/            Static files served as-is
|-- tests/             Automated tests and fixtures
|-- docs/              Usage and architecture documentation
|-- scripts/           Build and maintenance helpers
|-- debug/             QA screenshots and diagnostic logs
+-- .agents/           Handoff state and project-local skills
```
Ignore `node_modules/`, `/dist/`, `/build/`, `__pycache__/`, `.venv/`, and `.pytest_cache/`.

## robotics · TITAN / FORGE / XRAY
```text
|-- firmware/          Microcontroller source and board configurations
|-- hardware/          Physical design and sourcing
|   |-- cad/           Mechanical source models and drawings
|   |-- pcb/           Schematics and board layouts
|   +-- bom/           Bills of materials and sourcing data
|-- software/          Host utilities, control software, and dashboards
|-- sim/               Simulation models and scenarios
|-- docs/              Wiring, assembly, and operation notes
|-- scripts/           Build, flash, and calibration helpers
|-- tests/             Firmware, host, and integration tests
|-- debug/             Serial captures and bench diagnostics
+-- .agents/           Handoff state and project-local skills
```
Ignore `.pio/`, `/build/`, `__pycache__/`, and `.venv/`.

## audio · SONIC / ECHO
```text
|-- 00_brief/          Recording, edit, and delivery requirements
|-- 01_raw/            Original takes and recordings
|-- 02_stems/          Isolated stems and processed tracks
|-- 03_mix/            Mix sessions and review bounces
|-- 04_master/         Approved masters and delivery formats
|-- scripts/           Audio conversion and analysis helpers
|-- debug/             Meter captures and QA scratch files
+-- .agents/           Handoff state and project-local skills
```
Ignore `/03_mix/autosaves/`.

## docs · FOLIO / SCRIBE / SIGNAL
```text
|-- 00_brief/          Scope, audience, and format requirements
|-- 01_sources/        Research, source documents, and citations
|-- 02_drafts/         Editable copy and layouts
|-- 03_exports/        Published or delivery-ready files
|-- assets/            Figures, images, and design assets
+-- .agents/           Handoff state and project-local skills
```
Ignore `~$*` Office lock files.
