"""Tests for scripts/marketing_intel.py (ingestion pipeline + validation gate).

The transcript snippets below are synthetic format fixtures, not knowledge.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import marketing_intel as mi  # noqa: E402

JSON3 = {"events": [
    {"tStartMs": 0, "dDurationMs": 4000, "segs": [{"utf8": "Hello "}, {"utf8": "there"}]},
    {"tStartMs": 4000, "dDurationMs": 2000},
    {"tStartMs": 65000, "dDurationMs": 3000, "segs": [{"utf8": "one minute &amp; five"}]},
]}
VTT = """WEBVTT

00:00:01.000 --> 00:00:03.500
first <c>line</c>

00:01:02.000 --> 00:01:04.000
second line
"""
SRT = """1
00:00:01,000 --> 00:00:02,000
alpha

2
01:00:00,000 --> 01:00:02,000
beta
"""
PANEL = """0:00
intro text
0:42
the main point
1:02:05
late in the video
"""


def test_parse_ts_forms():
    assert mi.parse_ts("1:02:03") == 3723
    assert mi.parse_ts("02:03") == 123
    assert mi.parse_ts("00:00:01,500") == 1.5
    with pytest.raises(ValueError):
        mi.parse_ts("abc")


def test_fmt_ts_round_trip():
    for s in (0, 59, 61, 3599, 3723):
        assert mi.parse_ts(mi.fmt_ts(s)) == s


def test_parse_json3():
    segs = mi.parse_any(json.dumps(JSON3))
    assert [s["text"] for s in segs] == ["Hello there", "one minute & five"]
    assert segs[1]["start"] == 65


def test_parse_snippet_list():
    segs = mi.parse_any(json.dumps([{"text": "a b", "start": 1.0, "duration": 2.0}]))
    assert segs == [{"start": 1.0, "dur": 2.0, "text": "a b"}]


def test_parse_vtt_and_srt():
    v = mi.parse_any(VTT)
    assert v[0] == {"start": 1.0, "dur": 2.5, "text": "first line"}
    assert v[1]["start"] == 62
    s = mi.parse_any(SRT)
    assert [x["text"] for x in s] == ["alpha", "beta"] and s[1]["start"] == 3600


def test_parse_panel_text_keeps_timestamps():
    segs = mi.parse_any(PANEL)
    assert [s["start"] for s in segs] == [0, 42, 3725]
    assert segs[0]["dur"] == 42


def test_untimed_text_is_refused():
    with pytest.raises(ValueError):
        mi.parse_any("just some words with no timestamps")


@pytest.fixture
def reg(tmp_path, monkeypatch):
    monkeypatch.setenv("MI_TRANSCRIPT_DIR", str(tmp_path / "t"))
    path = tmp_path / "register.json"
    data = {"sources": [{"id": "V01", "group": "test", "url": "u", "video_id": "x"}]}
    path.write_text(json.dumps(data))
    monkeypatch.setattr(mi, "REGISTER", path)
    monkeypatch.setattr(mi, "REGISTER_MD", tmp_path / "register.md")
    monkeypatch.setattr(mi, "NOTES_DIR", tmp_path / "notes")
    return path


def test_ingest_chunk_next_done_resumes(reg, tmp_path, capsys):
    f = tmp_path / "in.vtt"
    f.write_text(VTT)
    mi.main(["ingest", "V01", str(f)])
    mi.main(["chunk", "V01", "--minutes", "1"])
    r = json.loads(reg.read_text())
    src = r["sources"][0]
    assert src["sections"]["total"] == 2
    assert src["duration_note"].startswith("estimated")
    sec1 = (tmp_path / "t" / "V01" / "sections" / "01.md").read_text()
    assert "[0:01] first line" in sec1
    mi.main(["done", "V01", "1"])
    capsys.readouterr()
    mi.main(["next"])
    assert capsys.readouterr().out.strip().endswith("02.md")
    mi.main(["done", "V01", "2"])
    assert json.loads(reg.read_text())["sources"][0]["extraction"] == "done"
    assert "V01" in (tmp_path / "register.md").read_text()


GOOD = "| F1 | Keep one ad set at small budgets | meta_ads | 1:05 | expert-opinion | medium | Default structure | Compare CPL over 4 weeks |"


def test_validate_note_accepts_good_row():
    assert mi.validate_note(GOOD, 3600) == []


def test_validate_note_flags_problems():
    bad = ("| F1 | short | nope | 9:99:99 | rumour | sure |  |  |\n"
           "| F2 | A finding marked verified with no link | economics | 2:00 | verified | high | use | test |")
    probs = mi.validate_note(bad, 600)
    joined = " ".join(probs)
    for needle in ("too short", "unknown category", "past the end", "unknown evidence",
                   "unknown confidence", "required", "needs a link"):
        assert needle in joined
    assert mi.validate_note("no table here", None) == ["no finding rows found"]
