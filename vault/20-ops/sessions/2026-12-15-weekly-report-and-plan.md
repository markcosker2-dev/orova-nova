---
name: 2026-12-15-weekly-report-and-plan
description: Nova writes the weekly report (/report) and weekly growth plan (/plan, Monday 9 AM) on free models
type: session
created: 2026-12-15
status: active
---

# Weekly report and growth plan in Nova (15 Dec 2026)

**Why:** Mark asked that Nova do the OROVA work Claude does, in case the Claude
subscription lapses. Nova's AI is already free (Groq / Gemini / OpenRouter
`:free`). The gap was the weekly thinking: a report in Mark's format and a
weekly growth plan.

**What changed (draft PR, not merged):**
- `app/core/weekly_report.py`
  - `/report`: Mark's 8 sections (PROJECT, DATE, CURRENT STATUS, COMPLETED WORK,
    IMPORTANT FINDINGS, PROBLEMS IDENTIFIED, OPPORTUNITIES, RECOMMENDED NEXT
    ACTIONS) from Nova's own records only: CRM labels, DM log, new-shop picks,
    client leads, safety switches. No AI, no network. An unreadable source
    reads "unknown", never zero.
  - `/plan`: the same facts, plus 3 free DuckDuckGo searches, handed to the
    free-model chain for OPPORTUNITIES and NEXT ACTIONS. Model lines are
    prefixed "Suggestion:", links from the model are stripped, citations to
    missing sources are dropped, sources are listed with URLs. If AI or
    search fail, the factual report still goes out with a note.
- Router: `/report`, `/plan`, help text. Worker: Lane 6d Monday 09:00
  operator time, owner chat only, plain text. `/selftest` checks `/report`
  and the Monday job.
- Tests: `tests/test_weekly_report.py`.

**Extension-first:** a projection of existing owners (metrics, events table,
leads, client_leads); no new store, no new table.

**Not done / known limits:** free models are weak at long research and at
reviewing Nova's own code. Telegram reachability of `deep_research`,
`analyze_competitor` and `copywriting_skill` (`/research`, `/copy`) is the next
gap. Code review would need a paid model or a free coding tool (owner's call).

Status: local/tested → committed (draft PR). Not merged, not deployed.
