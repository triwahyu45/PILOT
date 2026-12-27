#!/usr/bin/env python3
"""Create or audit an ARSENAL project layout using Python 3.10+."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile

BLUEPRINTS = {
    "video": (
        "00_brief", "01_assets/raw", "01_assets/audio", "01_assets/images",
        "01_assets/fonts", "02_project", "03_renders/drafts", "03_renders/final",
        "debug", "scripts", ".agents",
    ),
    "cad3d": (
        "00_specs", "01_refs", "02_cad/parts", "02_cad/assemblies",
        "02_cad/drawings", "03_exports/step", "03_exports/stl", "03_exports/glb",
        "04_renders/previews", "04_renders/final", "scripts", "debug", ".agents",
    ),
    "software": ("src", "public", "tests", "docs", "scripts", "debug", ".agents"),
    "robotics": (
        "firmware", "hardware/cad", "hardware/pcb", "hardware/bom", "software",
        "sim", "docs", "scripts", "tests", "debug", ".agents",
    ),
    "audio": (
        "00_brief", "01_raw", "02_stems", "03_mix", "04_master",
        "scripts", "debug", ".agents",
    ),
    "docs": ("00_brief", "01_sources", "02_drafts", "03_exports", "assets", ".agents"),
}

COMMON_IGNORES = ("/debug/", ".DS_Store", "Thumbs.db", ".env*", "*.log")
TYPE_IGNORES = {
    "video": ("/03_renders/drafts/",),
    "cad3d": ("/04_renders/previews/", "*.blend1"),
    "software": ("node_modules/", "/dist/", "/build/", "__pycache__/", ".venv/", ".pytest_cache/"),
    "robotics": (".pio/", "/build/", "__pycache__/", ".venv/"),
    "audio": ("/03_mix/autosaves/",),
    "docs": ("~$*",),
}
ROOT_MANIFESTS = {
    "README.md", ".gitignore", ".gitattributes", ".editorconfig", ".gitmodules",
    "AGENTS.md", "CLAUDE.md", "LICENSE", "LICENSE.md", "index.html",
    "tsconfig.node.json", "tsconfig.app.json", "next-env.d.ts", "vite.config.ts", "vite.config.js",
    "package.json", "package-lock.json", "pnpm-lock.yaml", "pnpm-workspace.yaml",
    "yarn.lock", "bun.lock", "tsconfig.json", "jsconfig.json", "pyproject.toml",
    "requirements.txt", "uv.lock", "poetry.lock", "Pipfile", "Pipfile.lock",
    "Cargo.toml", "Cargo.lock", "go.mod", "go.sum", "platformio.ini",
    "CMakeLists.txt", "CMakePresets.json", "Makefile", "Dockerfile",
    "compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml",
}
CONFIG_EXTENSIONS = {"js", "mjs", "cjs", "ts", "mts", "cts", "json", "yaml", "yml", "toml"}
STATE_TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "WORKSPACE_STATE.template.md"
STATE_FALLBACK = """# WORKSPACE_STATE

- **Goal:** Describe the project in one line.
- **Status:** Record the current milestone and latest verification.
- **Next action:** Record the next concrete step.
"""


def folders(kind: str) -> list[str]:
    """Return parent folders before their children."""
    names: dict[str, None] = {}
    for leaf in BLUEPRINTS[kind]:
        parts = leaf.split("/")
        for depth in range(1, len(parts) + 1):
            names["/".join(parts[:depth])] = None
    return list(names)


def entry_kind(path: Path) -> str | None:
    """Inspect an entry without following symlinks or Windows junctions."""
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return None
    attributes = getattr(info, "st_file_attributes", 0)
    if stat.S_ISLNK(info.st_mode) or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return "link"
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    return "special"


def init_project(root: Path, kind: str, dry_run: bool, git_init: bool) -> dict:
    directory_names = folders(kind)
    files = {
        ".gitignore": "\n".join((*COMMON_IGNORES, *TYPE_IGNORES[kind])) + "\n",
        "README.md": f"# {root.name or 'Project'}\n\nProject layout: **{kind}**.\n",
        ".agents/WORKSPACE_STATE.md": None,
    }
    for path in (root, *(root / name for name in directory_names)):
        if entry_kind(path) not in (None, "directory"):
            raise ValueError(f"Expected a real directory: {path}")

    create_folders = [name for name in directory_names if entry_kind(root / name) is None]
    create_files = [name for name in files if entry_kind(root / name) is None]
    git_entry = entry_kind(root / ".git") if git_init else None
    if git_init and git_entry not in (None, "directory", "file"):
        raise ValueError("Expected a .git directory or worktree file")
    initialize_git = git_init and git_entry is None
    git = shutil.which("git") if initialize_git and not dry_run else None
    if initialize_git and not dry_run and git is None:
        raise ValueError("git is required for --git-init")

    if not dry_run:
        if ".agents/WORKSPACE_STATE.md" in create_files:
            try:
                files[".agents/WORKSPACE_STATE.md"] = STATE_TEMPLATE.read_text(encoding="utf-8")
            except FileNotFoundError:
                files[".agents/WORKSPACE_STATE.md"] = STATE_FALLBACK

        root.mkdir(parents=True, exist_ok=True)
        for name in directory_names:
            directory = root / name
            directory.mkdir(exist_ok=True)
            if entry_kind(directory) != "directory":
                raise ValueError(f"Expected a real directory: {directory}")
        written = []
        for name in create_files:
            try:
                with (root / name).open("x", encoding="utf-8", newline="\n") as output:
                    output.write(files[name])
            except FileExistsError:
                continue
            written.append(name)
        create_files = written

        if initialize_git and entry_kind(root / ".git") is None:
            # Keep Git's environment local and independent of user configuration.
            env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            system_root = os.getenv("SystemRoot")
            if system_root:
                env["SystemRoot"] = system_root
            result = subprocess.run(
                [git, "init", "--template="], cwd=root, env=env,
                shell=False, capture_output=True, text=True,
            )
            if result.returncode:
                raise ValueError(result.stderr.strip() or "git init failed")
        else:
            initialize_git = False

    return {
        "type": kind, "dry_run": dry_run, "create_folders": create_folders,
        "create_files": create_files, "git_init": initialize_git,
    }


def allowed_root_file(name: str) -> bool:
    stem, _, extension = name.rpartition(".")
    return name in ROOT_MANIFESTS or (
        stem.endswith(".config") and extension in CONFIG_EXTENSIONS
    )


def audit_project(root: Path, kind: str | None, strict: bool = False) -> dict:
    if entry_kind(root) != "directory":
        raise ValueError(f"Expected an existing real directory: {root}")
    clutter = []
    for path in root.iterdir():
        entry = entry_kind(path)
        if entry in (None, "directory") or (entry == "file" and path.name == ".git"):
            continue
        if entry != "file" or not allowed_root_file(path.name):
            clutter.append(path.name)

    missing = []
    present: set[str] = {""}
    for name in folders(kind) if kind else ():
        parent, _, _ = name.rpartition("/")
        if parent in present and entry_kind(root / name) == "directory":
            present.add(name)
        else:
            missing.append(name)

    return {
        "type": kind, "stray_root_files": sorted(clutter), "missing_folders": missing,
        "clean": not clutter and not missing, "strict": strict,
    }


def self_test() -> None:
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(f"Self-test failed: {message}")

    with tempfile.TemporaryDirectory() as directory:
        for kind in BLUEPRINTS:
            root = Path(directory) / kind
            plan = init_project(root, kind, dry_run=True, git_init=True)
            require(plan["git_init"] and not root.exists(), "dry run wrote to disk")
            init_project(root, kind, dry_run=False, git_init=False)
            require(all((root / name).is_dir() for name in folders(kind)), "folders missing")
            ignore = root / ".gitignore"
            require("/debug/" in ignore.read_text(encoding="utf-8").splitlines(), "missing debug ignore")
            readme = root / "README.md"
            state = root / ".agents/WORKSPACE_STATE.md"
            require(state.is_file(), "workspace state missing")
            for file in (readme, ignore, state):
                file.write_text("Existing content\n", encoding="utf-8")
            repeated = init_project(root, kind, dry_run=False, git_init=False)
            require(not repeated["create_folders"] and not repeated["create_files"], "non-idempotent init")
            for file in (readme, ignore, state):
                require(file.read_text(encoding="utf-8") == "Existing content\n", f"overwrote {file.name}")
            require(audit_project(root, kind)["clean"], "clean project flagged")
            for name in ("AGENTS.md", "index.html", "tsconfig.node.json", "next-env.d.ts"):
                (root / name).touch()
            for name in ("debug.log", "temp.py", "github-recovery-codes.txt"):
                (root / name).touch()
            report = audit_project(root, kind)
            require(not report["clean"], "clutter missed")
            require(
                report["stray_root_files"] == ["debug.log", "github-recovery-codes.txt", "temp.py"],
                "unexpected clutter report",
            )
            require(all((root / name).is_file() for name in report["stray_root_files"]), "audit changed files")


def print_report(command: str, report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2))
    elif command == "list":
        for kind, names in report.items():
            print(f"{kind}: {', '.join(names)}")
    elif command == "init":
        print("Dry run" if report["dry_run"] else "Scaffold complete")
        if report["create_folders"]:
            print("Folders: " + ", ".join(report["create_folders"]))
        if report["create_files"]:
            print("Files: " + ", ".join(report["create_files"]))
        if report["git_init"]:
            print("Git initialization planned" if report["dry_run"] else "Git initialized")
    else:
        print("Clean" if report["clean"] else "Audit found issues")
        if report["stray_root_files"]:
            print("Stray root files: " + ", ".join(report["stray_root_files"]))
        if report["missing_folders"]:
            print("Missing recommended folders: " + ", ".join(report["missing_folders"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    commands = parser.add_subparsers(dest="command")
    listing = commands.add_parser("list", help="List available blueprints")
    listing.add_argument("--json", action="store_true")
    init = commands.add_parser("init", help="Create missing project folders and starter files")
    audit = commands.add_parser("audit", help="Report root clutter and missing folders read-only")
    for command in (init, audit):
        command.add_argument("path", type=Path)
        command.add_argument("--type", choices=BLUEPRINTS, required=command is init)
        command.add_argument("--json", action="store_true")
    init.add_argument("--dry-run", action="store_true")
    init.add_argument("--git-init", action="store_true")
    audit.add_argument("--strict", action="store_true", help="Also exit 1 for missing folders")
    args = parser.parse_args()
    if args.self_test and args.command:
        parser.error("--self-test must be used by itself")
    if not args.self_test and not args.command:
        parser.error("choose list, init, audit, or --self-test")

    try:
        if args.self_test:
            self_test()
            print(json.dumps({"self_test": "PASS"}))
            return 0
        if args.command == "list":
            report = {kind: folders(kind) for kind in BLUEPRINTS}
        elif args.command == "init":
            report = init_project(args.path.absolute(), args.type, args.dry_run, args.git_init)
        else:
            report = audit_project(args.path, args.type, args.strict)
    except (OSError, ValueError) as error:
        if getattr(args, "json", False):
            print(json.dumps({"error": str(error)}))
            return 2
        parser.exit(2, f"error: {error}\n")

    print_report(args.command, report, args.json)
    if args.command == "audit":
        return int(bool(report["stray_root_files"] or (args.strict and report["missing_folders"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
