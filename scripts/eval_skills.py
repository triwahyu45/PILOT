#!/usr/bin/env python3
"""ARSENAL Skill Quality & Routing Evaluator (Static + $0 NVIDIA NIM Live Mode).

Modes:
  --audit        Offline structural audit of all 21 flagships + unwired skills
                 (YAML frontmatter, description budget, negative triggers,
                 SKILL.md conciseness, relative links).
  --check-evals  Validate all evals/evals.json files against ARSENAL schema.
  --live         Run positive/negative routing trigger evals via $0 NVIDIA NIM
                 against the real installed skill frontmatter catalog.
  --self-test    Run built-in offline unit tests.

Stdlib only (zero third-party dependencies).
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

FLAGSHIPS: tuple[str, ...] = (
    "director", "samurai", "studio", "lens", "loom", "sonic", "echo",
    "scribe", "kitsune", "signal", "prism", "folio",
    "atelier", "kura", "kagami", "forge",
    "titan", "xray", "nova",
    "aegis", "pilot", "warp", "stack", "razor", "sweep",
)

FM_RE = re.compile(r"^---\s*\r?\n([\s\S]*?)\r?\n---")
DESC_RE = re.compile(r"^description:\s*([\s\S]*?)(?=^[A-Za-z0-9_-]+:|\Z)", re.M)
NAME_RE = re.compile(r"^name:\s*(.+)$", re.M)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#\s]+)\)")
NEG_TRIGGER_RE = re.compile(r"\b(?:not for|do not use|skip for|not\s+[a-z0-9_-]+)", re.I)

NIM_HOST = "integrate.api.nvidia.com"
NIM_PATH = "/v1/chat/completions"
DEFAULT_NIM_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], int, str]:
    raw = skill_md.read_text(encoding="utf-8", errors="replace")
    m = FM_RE.match(raw)
    if not m:
        return {}, len(raw.splitlines()), raw
    fm = m.group(1)
    nm = NAME_RE.search(fm)
    dm = DESC_RE.search(fm)
    name = nm.group(1).strip().strip("\"'") if nm else ""
    desc = ""
    if dm:
        desc_raw = dm.group(1).strip()
        if desc_raw.startswith((">-", "|", ">")):
            desc_raw = re.sub(r"^[>|]-?\s*", "", desc_raw)
        desc = re.sub(r"\s+", " ", desc_raw).strip().strip("\"'")
    return {"name": name, "description": desc, "raw_fm": fm}, len(raw.splitlines()), raw


def audit_skills(skills_dir: Path, target_skill: str | None = None, max_desc_chars: int = 360, max_lines: int = 120) -> dict[str, Any]:
    all_dirs = sorted(p.name for p in skills_dir.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    targets = [target_skill] if target_skill else [f for f in FLAGSHIPS if f in all_dirs]

    issues: list[dict[str, Any]] = []
    flagship_corpus = ""
    total_fm_chars = 0

    for d in all_dirs:
        meta, _, _ = parse_frontmatter(skills_dir / d / "SKILL.md")
        total_fm_chars += len(meta.get("raw_fm", ""))
        if d in FLAGSHIPS:
            for root, dirs, files in os.walk(skills_dir / d):
                dirs[:] = [x for x in dirs if x not in (".git", "__pycache__", "node_modules")]
                for fn in files:
                    if fn.endswith(".md"):
                        flagship_corpus += "\n" + (Path(root) / fn).read_text(encoding="utf-8", errors="replace").lower()

    results: list[dict[str, Any]] = []
    for name in targets:
        sdir = skills_dir / name
        sm = sdir / "SKILL.md"
        if not sm.is_file():
            issues.append({"skill": name, "severity": "ERROR", "msg": "Missing SKILL.md"})
            continue
        meta, n_lines, raw = parse_frontmatter(sm)
        sk_issues: list[str] = []
        if not meta.get("name") or not meta.get("description"):
            sk_issues.append("missing_name_or_description")
        desc = meta.get("description", "")
        if len(desc) > max_desc_chars:
            sk_issues.append(f"desc_too_long({len(desc)}>{max_desc_chars})")
        if name in FLAGSHIPS and n_lines > max_lines:
            sk_issues.append(f"skill_md_too_long({n_lines}>{max_lines})")
        if name in FLAGSHIPS and not NEG_TRIGGER_RE.search(desc):
            sk_issues.append("missing_negative_trigger")

        broken_links: list[str] = []
        for href in LINK_RE.findall(raw):
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (sdir / href).resolve()
            if not resolved.exists():
                broken_links.append(href)
        if broken_links:
            sk_issues.append(f"broken_links({','.join(broken_links[:5])})")

        for msg in sk_issues:
            sev = "ERROR" if msg.startswith(("missing_name", "broken_links")) else "WARN"
            issues.append({"skill": name, "severity": sev, "msg": msg})

        results.append({
            "skill": name,
            "lines": n_lines,
            "desc_chars": len(desc),
            "has_evals": (sdir / "evals" / "evals.json").is_file(),
            "status": "PASS" if not sk_issues else "WARN",
            "issues": sk_issues,
        })

    unwired = [d for d in all_dirs if d not in FLAGSHIPS and d.lower() not in flagship_corpus]
    return {
        "skills_total": len(all_dirs),
        "total_fm_chars": total_fm_chars,
        "est_cold_tokens": total_fm_chars // 4,
        "audited_count": len(results),
        "unwired_skills": unwired,
        "errors": [i for i in issues if i["severity"] == "ERROR"],
        "warnings": [i for i in issues if i["severity"] == "WARN"],
        "results": results,
    }


def check_eval_files(skills_dir: Path, target_skill: str | None = None) -> dict[str, Any]:
    checked: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    dirs = [target_skill] if target_skill else sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    for name in dirs:
        ef = skills_dir / name / "evals" / "evals.json"
        if not ef.is_file():
            continue
        try:
            obj = json.loads(ef.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append({"skill": name, "error": f"invalid JSON: {e}"})
            continue
        if not isinstance(obj, dict) or not obj.get("skill_name") or not isinstance(obj.get("evals"), list):
            errors.append({"skill": name, "error": "missing top-level skill_name or evals[]"})
            continue
        pos = neg = task = 0
        for idx, ev in enumerate(obj["evals"]):
            if not isinstance(ev, dict) or not ev.get("prompt"):
                errors.append({"skill": name, "error": f"eval[{idx}] missing prompt"})
                continue
            etype = str(ev.get("type", "task")).lower()
            if etype == "positive":
                pos += 1
            elif etype == "negative":
                neg += 1
            else:
                task += 1
        checked.append({
            "skill": name,
            "file": str(ef),
            "total": len(obj["evals"]),
            "positive": pos,
            "negative": neg,
            "task": task,
        })
    return {"eval_files": checked, "errors": errors}


def call_nim_router(catalog_text: str, prompt: str, api_key: str, model: str) -> str:
    sys_msg = (
        "You are a strict skill router. Given the installed skill catalog below and a user prompt, "
        "pick the SINGLE best skill name from the catalog, or reply 'none' if none applies. "
        "Reply with JSON ONLY: {\"skill\": \"<exact_name_or_none>\", \"reason\": \"<short>\"}\n\n"
        + catalog_text
    )
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 120,
        "chat_template_kwargs": {"enable_thinking": False},
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ],
    }
    conn = http.client.HTTPSConnection(NIM_HOST, timeout=45)
    try:
        conn.request(
            "POST",
            NIM_PATH,
            body=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8", errors="replace")
        if resp.status >= 400:
            raise RuntimeError(f"NIM HTTP {resp.status}: {raw[:160]}")
        body = json.loads(raw)
    finally:
        conn.close()
    content = str(((body.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
    m = re.search(r'"skill"\s*:\s*"([^"]+)"', content)
    if m:
        return m.group(1).strip().lower()
    return content.splitlines()[0].strip().strip("\"'`").lower()


def run_live_trigger_eval(skills_dir: Path, skill_name: str, model: str) -> dict[str, Any]:
    api_key = os.environ.get("NVIDIA_API_KEY") or os.environ.get("NVIDIA_API_KEY_2") or os.environ.get("NVIDIA_API_KEY_3") or ""
    if not api_key:
        return {"ok": False, "error": "NVIDIA_API_KEY not found in environment"}
    ef = skills_dir / skill_name / "evals" / "evals.json"
    if not ef.is_file():
        return {"ok": False, "error": f"No evals.json found at {ef}"}

    catalog_lines: list[str] = []
    for p in sorted(skills_dir.iterdir()):
        sm = p / "SKILL.md"
        if p.is_dir() and sm.is_file():
            meta, _, _ = parse_frontmatter(sm)
            if meta.get("name"):
                catalog_lines.append(f"- {meta['name']}: {meta.get('description', '')}")
    catalog_text = "\n".join(catalog_lines)

    eval_obj = json.loads(ef.read_text(encoding="utf-8"))
    cases = [e for e in eval_obj.get("evals", []) if str(e.get("type", "")).lower() in ("positive", "negative")]
    rows: list[dict[str, Any]] = []
    passed = 0
    for ev in cases:
        etype = str(ev["type"]).lower()
        picked = call_nim_router(catalog_text, str(ev["prompt"]), api_key, model)
        target = skill_name.lower()
        allowed_neg = [str(x).lower() for x in (ev.get("expected_alternatives") or [])]
        if etype == "positive":
            ok = picked == target
        else:
            ok = (picked != target) and (not allowed_neg or picked in allowed_neg or picked == "none")
        if ok:
            passed += 1
        rows.append({
            "id": ev.get("id"),
            "type": etype,
            "picked": picked,
            "expected": target if etype == "positive" else (allowed_neg or [f"!={target}"]),
            "pass": ok,
        })
    return {
        "ok": True,
        "skill": skill_name,
        "model": model,
        "passed": passed,
        "total": len(cases),
        "score_pct": round((passed / len(cases) * 100), 1) if cases else 0.0,
        "cases": rows,
    }


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        sd = Path(tmp)
        (sd / "titan" / "references").mkdir(parents=True)
        (sd / "titan" / "references" / "a.md").write_text("# A\n", encoding="utf-8")
        (sd / "titan" / "SKILL.md").write_text(
            "---\nname: titan\ndescription: Robotics & ESP32 firmware. NOT for APK RE (xray).\n---\n# TITAN\nSee [a](references/a.md).\n",
            encoding="utf-8",
        )
        (sd / "titan" / "evals").mkdir(parents=True)
        (sd / "titan" / "evals" / "evals.json").write_text(
            json.dumps({"skill_name": "titan", "evals": [{"id": 1, "type": "positive", "prompt": "ESP32 PID"}]}),
            encoding="utf-8",
        )
        a = audit_skills(sd, target_skill="titan")
        assert not a["errors"] and not a["warnings"], a
        c = check_eval_files(sd, target_skill="titan")
        assert not c["errors"] and len(c["eval_files"]) == 1, c
    print("SELF_TEST_PASS: eval_skills.py")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Static audit + $0 NVIDIA NIM live trigger evals for ARSENAL skills.")
    ap.add_argument("--skills-dir", type=Path, default=Path.home() / ".gemini" / "config" / "skills")
    ap.add_argument("--skill", type=str, default=None, help="Target single skill name.")
    ap.add_argument("--audit", action="store_true", help="Run offline static audit across flagships.")
    ap.add_argument("--check-evals", action="store_true", help="Validate all evals/evals.json files.")
    ap.add_argument("--live", action="store_true", help="Run live $0 NVIDIA NIM trigger routing eval.")
    ap.add_argument("--model", type=str, default=DEFAULT_NIM_MODEL)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()

    if not (args.audit or args.check_evals or args.live):
        args.audit = True
        args.check_evals = True

    out: dict[str, Any] = {}
    rc = 0
    if args.audit:
        out["audit"] = audit_skills(args.skills_dir, target_skill=args.skill)
        if out["audit"]["errors"]:
            rc = 1
    if args.check_evals:
        out["evals"] = check_eval_files(args.skills_dir, target_skill=args.skill)
        if out["evals"]["errors"]:
            rc = 1
    if args.live:
        if not args.skill:
            print("ERROR: --live requires --skill <NAME>", file=sys.stderr)
            return 2
        out["live"] = run_live_trigger_eval(args.skills_dir, args.skill, args.model)
        if not out["live"].get("ok") or out["live"].get("passed", 0) < out["live"].get("total", 0):
            rc = 1

    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        if "audit" in out:
            a = out["audit"]
            print(f"[AUDIT] skills={a['skills_total']} | fm={a['total_fm_chars']} chars (~{a['est_cold_tokens']} tok) | audited={a['audited_count']} | errors={len(a['errors'])} | warnings={len(a['warnings'])} | unwired={a['unwired_skills']}")
            for item in a["errors"] + a["warnings"]:
                print(f"  [{item['severity']}] {item['skill']}: {item['msg']}")
        if "evals" in out:
            e = out["evals"]
            print(f"[EVALS] valid_files={len(e['eval_files'])} | schema_errors={len(e['errors'])}")
            for f in e["eval_files"]:
                print(f"  - {f['skill']}: {f['total']} cases (pos={f['positive']}, neg={f['negative']}, task={f['task']})")
            for err in e["errors"]:
                print(f"  [ERROR] {err['skill']}: {err['error']}")
        if "live" in out:
            lv = out["live"]
            if not lv.get("ok"):
                print(f"[LIVE] ERROR: {lv.get('error')}")
            else:
                print(f"[LIVE] skill={lv['skill']} model={lv['model']} score={lv['passed']}/{lv['total']} ({lv['score_pct']}%)")
                for c in lv["cases"]:
                    mark = "PASS" if c["pass"] else "FAIL"
                    print(f"  [{mark}] id={c['id']} ({c['type']}): picked={c['picked']} expected={c['expected']}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
