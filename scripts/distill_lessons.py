#!/usr/bin/env python3
"""Auto-Distill Graduation Pipeline for ARSENAL Flagship Skills.

Mines local OpenCode memory (lessons.jsonl, corrections-inbox.jsonl,
skill-usage.json) and read-only opencode.db tool errors, then maps
ungraduated pitfalls and recurring failure patterns to the 21 flagships.

Stdlib only. Read-only by default (use --sync-usage to refresh skill-usage.json).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

FLAGSHIPS: tuple[str, ...] = (
    "director", "samurai", "studio", "sonic", "echo",
    "scribe", "kitsune", "signal", "prism",
    "atelier", "kura", "kagami", "forge",
    "titan", "xray", "nova",
    "aegis", "pilot", "warp", "stack", "razor",
)

FLAGSHIP_KEYWORDS: dict[str, tuple[str, ...]] = {
    "director": ("director", "storyboard", "treatment", "scene_spec", "blueprint"),
    "samurai": ("samurai", "ae1", "scene_spec", "after effects"),
    "studio": ("studio", "video", "rsmb", "ae-kinetic", "mv", "ffmpeg", "remotion", "mp4", "mobile", "subtitle", "whisper"),
    "sonic": ("sonic", "tts", "lufs", "audio", "sfx", "earshot", "ducking"),
    "echo": ("echo", "voice", "cloning", "sovits", "rvc"),
    "scribe": ("scribe", "copywriting", "script", "hook", "humanizer"),
    "kitsune": ("kitsune", "instagram", "reels", "mumu", "adb"),
    "signal": ("signal", "youtube", "thumbnail", "retention", "outlier"),
    "prism": ("prism", "gsap", "svg", "three.js", "showroom", "frontend", "devtools", "reanimate"),
    "atelier": ("atelier", "blender", "bpy", "cycles", "pbr"),
    "kura": ("kura", "glb", "gltf", "3d asset", "mesh"),
    "kagami": ("kagami", "vroid", "vrm", "vtuber", "aina", "vtube studio"),
    "forge": ("forge", "freecad", "inventor", "cad", "step", "stl", "fem", "build123d"),
    "titan": ("titan", "robotics", "esp32", "stm32", "arduino", "freertos", "ichibot", "line-follower", "ros", "lks", "abhinaya", "delay()", "millis", "pid"),
    "xray": ("xray", "apk", "frida", "ble", "reverse", "jadx"),
    "nova": ("nova", "colab", "kaggle", "gpu", "tpu", "wan 2.2"),
    "aegis": ("aegis", "pytest", "vitest", "security", "gitleaks", "sast", "ci/cd", "docker", "tdd"),
    "pilot": ("pilot", "cleanliness", "handoff", "workspace", "opencode", "orbit", "windows", "wmi", "git", "bare-filename", "subagent", "edit", "grep"),
    "warp": ("warp", "tailscale", "ssh", "moonlight", "sunshine", "nuc"),
    "stack": ("stack", "ollama", "vllm", "nim", "llm", "mcp", "quantize"),
    "razor": ("razor", "token", "compact", "cache", "vision", "anti-sycophancy", "anti-hallucination", "bloat"),
}

PITFALL_RE = re.compile(r"pitfall|dead-end|gotcha|anti-pattern|verified fix|lesson", re.I)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                rows.append(obj)
        except json.JSONDecodeError:
            continue
    return rows


def load_flagship_corpus(skills_dir: Path) -> dict[str, dict[str, Any]]:
    info: dict[str, dict[str, Any]] = {}
    for name in FLAGSHIPS:
        fdir = skills_dir / name
        if not fdir.is_dir():
            continue
        md_parts: list[str] = []
        for root, dirs, files in os.walk(fdir):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules")]
            for fn in files:
                if fn.endswith(".md"):
                    md_parts.append((Path(root) / fn).read_text(encoding="utf-8", errors="replace"))
        corpus = "\n".join(md_parts)
        scripts_dir = fdir / "scripts"
        scripts_count = (
            sum(1 for p in scripts_dir.rglob("*") if p.is_file() and p.suffix in (".py", ".mjs", ".js", ".ts", ".ps1", ".sh"))
            if scripts_dir.is_dir()
            else 0
        )
        info[name] = {
            "corpus_lower": corpus.lower(),
            "has_pitfalls": bool(PITFALL_RE.search(corpus)),
            "scripts_count": scripts_count,
            "has_evals": (fdir / "evals" / "evals.json").is_file(),
            "has_tests": any((fdir / d).is_dir() for d in ("tests", "test")),
        }
    return info


def match_flagships(text: str, tags: list[str] | None = None) -> list[str]:
    hay = (text + " " + " ".join(tags or [])).lower()
    scores: list[tuple[int, str]] = []
    for name, kws in FLAGSHIP_KEYWORDS.items():
        score = 0
        for kw in kws:
            if re.search(rf"(?<![a-z0-9_]){re.escape(kw)}(?![a-z0-9_])", hay):
                score += 1
        if score > 0:
            scores.append((score, name))
    scores.sort(key=lambda x: (-x[0], x[1]))
    return [name for _, name in scores[:2]] or ["pilot"]


def lesson_is_graduated(lesson: dict[str, Any], target_flagships: list[str], corpus_map: dict[str, dict[str, Any]]) -> bool:
    topic = str(lesson.get("topic") or "").lower().strip()
    fix = str(lesson.get("verifiedFix") or "").lower()
    tokens = [w for w in re.findall(r"[a-z0-9_]{5,}", topic + " " + fix) if w not in ("always", "never", "before", "after", "using", "should", "files")]
    sig_tokens = list(dict.fromkeys(tokens))[:6]
    for fg in target_flagships:
        c = corpus_map.get(fg, {}).get("corpus_lower", "")
        if not c:
            continue
        if topic and topic in c:
            return True
        if sig_tokens and sum(1 for t in sig_tokens if t in c) >= max(2, len(sig_tokens) // 2):
            return True
    return False


def mine_opencode_db(db_path: Path) -> dict[str, Any]:
    out: dict[str, Any] = {
        "db_found": False,
        "total_tool_errors": 0,
        "top_errors": [],
        "skill_calls": {},
    }
    if not db_path.is_file():
        return out
    out["db_found"] = True
    uri = f"file:{db_path.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        cur = con.cursor()
        err_counts: Counter[str] = Counter()
        skill_counts: Counter[str] = Counter()
        skill_last: dict[str, str] = {}
        for (pd,) in cur.execute("SELECT data FROM session_part WHERE type='tool'").fetchall():
            try:
                d = json.loads(pd)
            except json.JSONDecodeError:
                continue
            tname = str(d.get("name") or d.get("tool") or "unknown").lower()
            st = d.get("state") or {}
            inp = st.get("input") or {}
            if tname == "skill" and isinstance(inp, dict):
                sid = str(inp.get("id") or inp.get("name") or inp.get("skill") or "").strip().lower()
                if sid:
                    skill_counts[sid] += 1
                    ts = ((st.get("time") or {}).get("start") or (st.get("time") or {}).get("end") or 0)
                    if ts:
                        dt = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
                        if dt > skill_last.get(sid, ""):
                            skill_last[sid] = dt
            if st.get("status") == "error" or st.get("error"):
                out["total_tool_errors"] += 1
                err_obj = st.get("error")
                emsg = err_obj.get("message", str(err_obj)) if isinstance(err_obj, dict) else str(err_obj or "")
                emsg = re.sub(r"\s+", " ", emsg).strip()
                norm = re.sub(r"[A-Za-z]:\\[^\s'\"]+", "<PATH>", emsg)[:70]
                err_counts[f"{tname}: {norm}"] += 1
        out["top_errors"] = [{"pattern": k, "count": v} for k, v in err_counts.most_common(10)]
        out["skill_calls"] = {
            k: {"use_count": v, "last_used_at": skill_last.get(k, datetime.now(timezone.utc).strftime("%Y-%m-%d"))}
            for k, v in skill_counts.most_common()
        }
    finally:
        con.close()
    return out


def sync_skill_usage(usage_path: Path, db_skill_calls: dict[str, dict[str, Any]]) -> dict[str, Any]:
    existing: dict[str, dict[str, Any]] = {}
    if usage_path.is_file():
        try:
            raw = json.loads(usage_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                existing = raw
        except json.JSONDecodeError:
            existing = {}
    merged = dict(existing)
    for sk, info in db_skill_calls.items():
        prev = merged.get(sk) or {"use_count": 0, "last_used_at": ""}
        merged[sk] = {
            "use_count": max(int(prev.get("use_count", 0)), int(info.get("use_count", 0))),
            "last_used_at": max(str(prev.get("last_used_at", "")), str(info.get("last_used_at", ""))),
        }
    usage_path.parent.mkdir(parents=True, exist_ok=True)
    usage_path.write_text(json.dumps(merged, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return merged


def build_report(skills_dir: Path, mem_dir: Path, db_path: Path, do_sync_usage: bool = False) -> dict[str, Any]:
    corpus_map = load_flagship_corpus(skills_dir)
    lessons = read_jsonl(mem_dir / "lessons.jsonl")
    inbox = read_jsonl(mem_dir / "corrections-inbox.jsonl")
    db_info = mine_opencode_db(db_path)

    usage_path = mem_dir / "skill-usage.json"
    if do_sync_usage and db_info["skill_calls"]:
        usage = sync_skill_usage(usage_path, db_info["skill_calls"])
    elif usage_path.is_file():
        try:
            usage = json.loads(usage_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            usage = {}
    else:
        usage = {}

    graduation_queue: list[dict[str, Any]] = []
    already_graduated = 0
    for les in lessons:
        topic = str(les.get("topic") or "untitled")
        fix = str(les.get("verifiedFix") or "")
        tags = [str(t) for t in (les.get("tags") or [])]
        targets = match_flagships(f"{topic} {les.get('mistake', '')} {fix}", tags)
        if lesson_is_graduated(les, targets, corpus_map):
            already_graduated += 1
        else:
            graduation_queue.append({
                "topic": topic,
                "targets": targets,
                "tags": tags,
                "verifiedFix": fix[:220],
            })

    missing_pitfalls = sorted(k for k, v in corpus_map.items() if not v["has_pitfalls"])
    missing_evals = sorted(k for k, v in corpus_map.items() if not v["has_evals"])
    prose_only = sorted(k for k, v in corpus_map.items() if v["scripts_count"] == 0)

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "flagships_scanned": len(corpus_map),
        "lessons_total": len(lessons),
        "lessons_already_graduated": already_graduated,
        "graduation_queue": graduation_queue,
        "corrections_inbox_count": len(inbox),
        "corrections_inbox_recent": [str(x.get("text", ""))[:140] for x in inbox[-5:]],
        "skill_usage": usage,
        "db_tool_errors_total": db_info["total_tool_errors"],
        "db_top_tool_errors": db_info["top_errors"],
        "db_skill_calls": db_info["skill_calls"],
        "gaps": {
            "missing_pitfalls": missing_pitfalls,
            "missing_evals": missing_evals,
            "prose_only_no_scripts": prose_only,
        },
    }


def format_markdown(rep: dict[str, Any]) -> str:
    lines = [
        f"# ARSENAL Auto-Distill Report ({rep['generated_at']})",
        "",
        f"- **Flagships scanned:** {rep['flagships_scanned']}/21",
        f"- **Lessons mined:** {rep['lessons_total']} ({rep['lessons_already_graduated']} already in flagship docs, **{len(rep['graduation_queue'])} queued for graduation**)",
        f"- **Corrections inbox:** {rep['corrections_inbox_count']} clean user corrections",
        f"- **OpenCode DB tool errors:** {rep['db_tool_errors_total']} total",
        "",
        "## 1. Graduation Queue (`lessons.jsonl` -> Flagship Pitfalls)",
    ]
    if not rep["graduation_queue"]:
        lines.append("- All lessons are already represented in flagship docs.")
    else:
        for item in rep["graduation_queue"]:
            tgs = ", ".join(item["targets"])
            lines.append(f"- **[{tgs}]** `{item['topic']}`: {item['verifiedFix']}")

    lines.extend(["", "## 2. Top Recurring Tool Errors (`opencode.db`)"])
    for e in rep["db_top_tool_errors"][:8]:
        lines.append(f"- `{e['count']}x` {e['pattern']}")

    lines.extend([
        "",
        "## 3. Flagship Structural Coverage",
        f"- **No Pitfalls/Dead-Ends logged ({len(rep['gaps']['missing_pitfalls'])}):** {', '.join(rep['gaps']['missing_pitfalls']) or 'none'}",
        f"- **No `evals/evals.json` ({len(rep['gaps']['missing_evals'])}):** {', '.join(rep['gaps']['missing_evals']) or 'none'}",
        f"- **Prose-only (0 scripts, {len(rep['gaps']['prose_only_no_scripts'])}):** {', '.join(rep['gaps']['prose_only_no_scripts']) or 'none'}",
    ])
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tp = Path(tmp)
        sdir = tp / "skills"
        mdir = tp / "mem"
        (sdir / "titan").mkdir(parents=True)
        (sdir / "titan" / "SKILL.md").write_text("---\nname: titan\ndescription: robotics\n---\n# TITAN\nPitfalls: no delay().\n", encoding="utf-8")
        (sdir / "pilot").mkdir(parents=True)
        (sdir / "pilot" / "SKILL.md").write_text("---\nname: pilot\ndescription: ops\n---\n# PILOT\n", encoding="utf-8")
        mdir.mkdir(parents=True)
        (mdir / "lessons.jsonl").write_text(
            json.dumps({"topic": "embedded-no-delay", "verifiedFix": "never use delay() in esp32", "tags": ["esp32"]}) + "\n"
            + json.dumps({"topic": "novel-bug-xyz", "verifiedFix": "run checksum verification before deploy", "tags": ["git"]}) + "\n",
            encoding="utf-8",
        )
        rep = build_report(sdir, mdir, tp / "missing.db", do_sync_usage=False)
        assert rep["lessons_total"] == 2
        assert len(rep["graduation_queue"]) >= 1
        assert "pilot" in rep["gaps"]["missing_pitfalls"]
        assert "titan" not in rep["gaps"]["missing_pitfalls"]
    print("SELF_TEST_PASS: distill_lessons.py")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Mine lessons & OpenCode DB errors into a flagship graduation queue.")
    ap.add_argument("--skills-dir", type=Path, default=Path.home() / ".gemini" / "config" / "skills")
    ap.add_argument("--memory-dir", type=Path, default=Path.home() / ".config" / "opencode" / "local-memory")
    ap.add_argument("--db-path", type=Path, default=Path.home() / ".local" / "share" / "opencode" / "opencode.db")
    ap.add_argument("--sync-usage", action="store_true", help="Backfill skill-usage.json from opencode.db skill calls.")
    ap.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    ap.add_argument("--out", type=Path, default=None, help="Optional file path to save report.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in unit test and exit.")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()

    rep = build_report(args.skills_dir, args.memory_dir, args.db_path, do_sync_usage=args.sync_usage)
    text = json.dumps(rep, indent=2, ensure_ascii=False) + "\n" if args.json else format_markdown(rep)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
