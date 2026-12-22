#!/usr/bin/env python3
"""OROVA marketing-intelligence ingestion pipeline (resumable, stdlib only).

Turns supplied video sources into timestamped transcript sections, tracks what
has been processed in one register, and validates the extraction notes that
an AI agent writes from those sections.

Design rules (see vault/90-docs/marketing-intel/ARCHITECTURE.md):
- The register (vault/90-docs/marketing-intel/register.json) is the single
  owner of processing state. register.md is a projection: never edit it.
- Raw transcripts are third-party text and never go in git (the repo is
  public). They live in MI_TRANSCRIPT_DIR, by default the shared project
  folder, else ./data/mi-transcripts (gitignored).
- Extraction is done by an AI reading one section at a time. Deterministic
  code owns the bookkeeping and the validation gate: every finding needs a
  timestamp inside the video, a known category and an evidence type.

Commands:
  status                         print the register
  fetch ID [--lang en]           pull captions (needs youtube-transcript-api
                                 and network access to www.youtube.com)
  ingest ID FILE                 accept a transcript you already have:
                                 json3, youtube-transcript-api JSON, VTT, SRT
                                 or text copied from YouTube's transcript panel
  chunk ID [--minutes 10]        split the transcript into timed sections
  next [ID]                      print the next unprocessed section
  done ID SECTION                mark a section extracted
  validate [ID]                  check extraction notes against the rules
  render                         rewrite register.md from register.json
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MI_DIR = ROOT / "vault" / "90-docs" / "marketing-intel"
REGISTER = MI_DIR / "register.json"
REGISTER_MD = MI_DIR / "register.md"
NOTES_DIR = MI_DIR / "sources"

CATEGORIES = {
    "meta_ads", "direct_response", "copywriting", "creative_strategy",
    "funnels", "economics", "home_services", "claude_dev", "other",
}
EVIDENCE = {"verified", "expert-opinion", "anecdote", "claim-unverified", "hypothesis"}
CONFIDENCE = {"high", "medium", "low"}


# ---------------------------------------------------------------- paths/state

def transcript_dir() -> Path:
    env = os.environ.get("MI_TRANSCRIPT_DIR")
    if env:
        return Path(env)
    shared = Path("/mnt/project-files/marketing-intel/transcripts")
    if Path("/mnt/project-files").is_dir():
        return shared
    return ROOT / "data" / "mi-transcripts"


def load_register(path: Path | None = None) -> dict:
    return json.loads((path or REGISTER).read_text(encoding="utf-8"))


def save_register(reg: dict, path: Path | None = None) -> None:
    path = path or REGISTER
    reg["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if path == REGISTER:
        REGISTER_MD.write_text(render_markdown(reg), encoding="utf-8")


def find_source(reg: dict, sid: str) -> dict:
    for s in reg["sources"]:
        if s["id"] == sid:
            return s
    raise SystemExit(f"unknown source id: {sid}")


# ------------------------------------------------------------------ timestamps

def fmt_ts(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def parse_ts(text: str) -> float:
    """'1:02:03', '02:03', '00:01:02,500' or '00:01:02.500' -> seconds."""
    text = text.strip().replace(",", ".")
    parts = text.split(":")
    if not 1 <= len(parts) <= 3 or not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts):
        raise ValueError(f"bad timestamp: {text!r}")
    total = 0.0
    for p in parts:
        total = total * 60 + float(p)
    return total


# --------------------------------------------------------------------- parsers
# Every parser returns a list of {"start": float, "dur": float, "text": str}.

def _clean(t: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\s+", " ", t).strip()


def parse_json3(data: dict) -> list[dict]:
    segs = []
    for ev in data.get("events", []):
        text = _clean("".join(s.get("utf8", "") for s in ev.get("segs", []) or []))
        if text:
            segs.append({"start": ev.get("tStartMs", 0) / 1000,
                         "dur": ev.get("dDurationMs", 0) / 1000, "text": text})
    return segs


def parse_snippet_list(data: list) -> list[dict]:
    segs = []
    for row in data:
        text = _clean(str(row.get("text", "")))
        if text:
            segs.append({"start": float(row.get("start", 0)),
                         "dur": float(row.get("duration", row.get("dur", 0))), "text": text})
    return segs


_CUE = re.compile(r"(\d[\d:.,]*)\s*-->\s*(\d[\d:.,]*)")


def parse_vtt_srt(raw: str) -> list[dict]:
    segs, cur, lines = [], None, []
    for line in raw.splitlines() + [""]:
        m = _CUE.search(line)
        if m:
            cur = (parse_ts(m.group(1)), parse_ts(m.group(2)))
            lines = []
        elif not line.strip():
            if cur and lines:
                text = _clean(" ".join(lines))
                if text and not (segs and segs[-1]["text"] == text):
                    segs.append({"start": cur[0], "dur": cur[1] - cur[0], "text": text})
            cur, lines = None, []
        elif cur and not line.strip().isdigit():
            lines.append(line)
    return segs


_PANEL_TS = re.compile(r"^\s*\[?(\d{1,2}(?::\d{2}){1,2})\]?\s*(.*)$")


def parse_panel_text(raw: str) -> list[dict]:
    """Text copied from YouTube's 'Show transcript' panel: a timestamp line
    followed by text, or '[0:12] text' / '0:12 text' on one line."""
    segs: list[dict] = []
    pending_ts = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        m = _PANEL_TS.match(line)
        if m:
            pending_ts = parse_ts(m.group(1))
            rest = _clean(m.group(2))
            if rest:
                segs.append({"start": pending_ts, "dur": 0.0, "text": rest})
                pending_ts = None
        elif pending_ts is not None:
            segs.append({"start": pending_ts, "dur": 0.0, "text": _clean(line)})
            pending_ts = None
        elif segs:
            segs[-1]["text"] += " " + _clean(line)
    for a, b in zip(segs, segs[1:]):
        if not a["dur"]:
            a["dur"] = max(0.0, b["start"] - a["start"])
    return segs


def parse_any(raw: str) -> list[dict]:
    stripped = raw.lstrip()
    if stripped.startswith("{"):
        return parse_json3(json.loads(raw))
    if stripped.startswith("["):
        return parse_snippet_list(json.loads(raw))
    if "-->" in raw:
        return parse_vtt_srt(raw)
    segs = parse_panel_text(raw)
    if not segs:
        raise ValueError("no timestamped lines found; untimed text is refused so "
                         "findings can always be traced to a timestamp")
    return segs


# ------------------------------------------------------------------- commands

def save_transcript(src: dict, segs: list[dict], method: str, language: str = "") -> Path:
    if not segs:
        raise SystemExit("transcript is empty")
    segs = sorted(segs, key=lambda s: s["start"])
    out = transcript_dir() / src["id"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "transcript.json").write_text(json.dumps(segs, ensure_ascii=False), encoding="utf-8")
    end = max(s["start"] + s["dur"] for s in segs)
    src["transcript"] = {
        "status": "available", "method": method, "language": language,
        "segments": len(segs), "covered_until": fmt_ts(end),
        "first_ts": fmt_ts(segs[0]["start"]),
    }
    if not src.get("duration"):
        src["duration"] = fmt_ts(end)
        src["duration_note"] = "estimated from last caption, not verified"
    src["sections"] = {"total": 0, "done": []}
    src["extraction"] = "not started"
    return out


def cmd_ingest(reg: dict, sid: str, file: str) -> None:
    src = find_source(reg, sid)
    segs = parse_any(Path(file).read_text(encoding="utf-8"))
    out = save_transcript(src, segs, method=f"supplied file ({Path(file).suffix or 'text'})")
    save_register(reg)
    print(f"{sid}: {len(segs)} segments saved to {out}")


def cmd_fetch(reg: dict, sid: str, lang: str) -> None:
    src = find_source(reg, sid)
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError:
        raise SystemExit("pip install youtube-transcript-api, or use 'ingest' with a file")
    try:
        fetched = YouTubeTranscriptApi().fetch(src["video_id"], languages=[lang, "en"])
    except Exception as exc:  # record the exact reason, never guess
        src["transcript"] = {"status": "blocked", "reason": f"{type(exc).__name__}: {str(exc)[:300]}"}
        save_register(reg)
        raise SystemExit(f"{sid}: fetch failed, recorded in register: {type(exc).__name__}")
    segs = [{"start": s.start, "dur": s.duration, "text": _clean(s.text)} for s in fetched]
    out = save_transcript(src, segs, method="youtube captions" + (" (auto)" if fetched.is_generated else ""),
                          language=fetched.language_code)
    save_register(reg)
    print(f"{sid}: {len(segs)} segments saved to {out}")


def cmd_chunk(reg: dict, sid: str, minutes: float) -> None:
    src = find_source(reg, sid)
    base = transcript_dir() / sid
    segs = json.loads((base / "transcript.json").read_text(encoding="utf-8"))
    width = minutes * 60
    sections: list[list[dict]] = []
    for s in segs:
        idx = int(s["start"] // width)
        while len(sections) <= idx:
            sections.append([])
        sections[idx].append(s)
    sec_dir = base / "sections"
    sec_dir.mkdir(exist_ok=True)
    for old in sec_dir.glob("*.md"):
        old.unlink()
    n = 0
    for i, group in enumerate(sections):
        if not group:
            continue
        n += 1
        head = (f"# {sid} section {n:02d} ({fmt_ts(i * width)}-{fmt_ts((i + 1) * width)})\n"
                f"Source: {src['url']}\nTitle: {src.get('title') or 'unverified'}\n\n")
        body = "\n".join(f"[{fmt_ts(s['start'])}] {s['text']}" for s in group)
        (sec_dir / f"{n:02d}.md").write_text(head + body + "\n", encoding="utf-8")
    src["sections"] = {"total": n, "done": [], "minutes": minutes}
    save_register(reg)
    print(f"{sid}: {n} sections in {sec_dir}")


def cmd_next(reg: dict, sid: str | None) -> None:
    for src in reg["sources"]:
        if sid and src["id"] != sid:
            continue
        sec = src.get("sections") or {}
        for n in range(1, sec.get("total", 0) + 1):
            if n not in sec["done"]:
                print(transcript_dir() / src["id"] / "sections" / f"{n:02d}.md")
                return
    print("nothing left to process")


def cmd_done(reg: dict, sid: str, section: int) -> None:
    src = find_source(reg, sid)
    sec = src.get("sections") or {}
    if not 1 <= section <= sec.get("total", 0):
        raise SystemExit("section out of range")
    if section not in sec["done"]:
        sec["done"].append(section)
        sec["done"].sort()
    src["extraction"] = "done" if len(sec["done"]) == sec["total"] else "in progress"
    save_register(reg)
    print(f"{sid}: {len(sec['done'])}/{sec['total']} sections extracted")


_ROW = re.compile(r"^\|\s*(F\d+)\s*\|(.+)\|\s*$")


def validate_note(text: str, duration_s: float | None) -> list[str]:
    """Return a list of problems in one extraction note (empty = valid).

    Each finding row: | F1 | finding | category | timestamp | evidence | confidence | OROVA use | test |
    """
    problems, rows = [], 0
    for line in text.splitlines():
        m = _ROW.match(line)
        if not m:
            continue
        rows += 1
        cells = [c.strip() for c in m.group(2).split("|")]
        fid = m.group(1)
        if len(cells) != 7:
            problems.append(f"{fid}: expected 8 columns, got {len(cells) + 1}")
            continue
        finding, cat, ts, ev, conf, use, test = cells
        if len(finding) < 15:
            problems.append(f"{fid}: finding too short to be useful")
        if cat not in CATEGORIES:
            problems.append(f"{fid}: unknown category {cat!r}")
        if ev not in EVIDENCE:
            problems.append(f"{fid}: unknown evidence type {ev!r}")
        if conf not in CONFIDENCE:
            problems.append(f"{fid}: unknown confidence {conf!r}")
        if not use or not test:
            problems.append(f"{fid}: OROVA use and validation test are required")
        try:
            secs = parse_ts(ts.split("-")[0])
            if duration_s is not None and secs > duration_s:
                problems.append(f"{fid}: timestamp {ts} is past the end of the video")
        except ValueError:
            problems.append(f"{fid}: timestamp {ts!r} is not m:ss or h:mm:ss")
        if ev == "verified" and "http" not in use + test:
            problems.append(f"{fid}: 'verified' needs a link to the independent evidence")
    if rows == 0:
        problems.append("no finding rows found")
    return problems


def cmd_validate(reg: dict, sid: str | None) -> int:
    bad = 0
    for src in reg["sources"]:
        if sid and src["id"] != sid:
            continue
        note = NOTES_DIR / f"{src['id']}.md"
        if not note.exists():
            if sid:
                print(f"{src['id']}: no note yet")
            continue
        dur = None
        if src.get("duration") and not src.get("duration_note"):
            dur = parse_ts(src["duration"])
        elif (src.get("transcript") or {}).get("covered_until"):
            dur = parse_ts(src["transcript"]["covered_until"]) + 60
        problems = validate_note(note.read_text(encoding="utf-8"), dur)
        print(f"{src['id']}: {'OK' if not problems else 'FAIL'}")
        for p in problems:
            print(f"  - {p}")
        bad += bool(problems)
    return 1 if bad else 0


def render_markdown(reg: dict) -> str:
    out = [
        "---", "name: marketing-intel-register",
        "description: Processing register for the marketing-intelligence sources (generated, do not edit)",
        "type: doc", "created: 2026-12-22", "status: active", "---", "",
        "# Source processing register", "",
        f"Generated from `register.json` by `scripts/marketing_intel.py render`. Updated {reg.get('updated', '')}.",
        "", "| ID | Group | URL | Title | Duration | Transcript | Sections done | Extraction | Note |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in reg["sources"]:
        t = s.get("transcript") or {}
        tr = t.get("status", "unknown")
        if t.get("covered_until"):
            tr += f" ({t.get('first_ts', '0:00')}-{t['covered_until']}, {t.get('method', '')})"
        elif t.get("reason"):
            tr += f": {t['reason'][:80]}"
        sec = s.get("sections") or {}
        done = f"{len(sec.get('done', []))}/{sec.get('total', 0)}" if sec.get("total") else "-"
        note = f"[[sources/{s['id']}]]" if (NOTES_DIR / f"{s['id']}.md").exists() else "-"
        out.append(f"| {s['id']} | {s['group']} | {s['url']} | {s.get('title') or 'unverified'} | "
                   f"{s.get('duration') or 'unverified'} | {tr} | {done} | {s.get('extraction', 'not started')} | {note} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("render")
    f = sub.add_parser("fetch"); f.add_argument("id"); f.add_argument("--lang", default="en")
    i = sub.add_parser("ingest"); i.add_argument("id"); i.add_argument("file")
    c = sub.add_parser("chunk"); c.add_argument("id"); c.add_argument("--minutes", type=float, default=10)
    n = sub.add_parser("next"); n.add_argument("id", nargs="?")
    d = sub.add_parser("done"); d.add_argument("id"); d.add_argument("section", type=int)
    v = sub.add_parser("validate"); v.add_argument("id", nargs="?")
    a = p.parse_args(argv)
    reg = load_register()
    if a.cmd == "status":
        print(render_markdown(reg))
    elif a.cmd == "render":
        save_register(reg)
    elif a.cmd == "fetch":
        cmd_fetch(reg, a.id, a.lang)
    elif a.cmd == "ingest":
        cmd_ingest(reg, a.id, a.file)
    elif a.cmd == "chunk":
        cmd_chunk(reg, a.id, a.minutes)
    elif a.cmd == "next":
        cmd_next(reg, a.id)
    elif a.cmd == "done":
        cmd_done(reg, a.id, a.section)
    elif a.cmd == "validate":
        return cmd_validate(reg, a.id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
