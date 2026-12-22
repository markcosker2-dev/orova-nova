---
name: marketing-intel-readme
description: Index and status report for OROVA's marketing-intelligence system (what's done, what's outstanding)
type: doc
created: 2026-12-22
status: active
---

# OROVA marketing-intelligence system

Mark's brief of 19 Dec 2026, started 22 Dec. This page is the status report
(deliverable 14) and the index.

## Status, 22 Dec 2026

| # | Deliverable | Status | Where |
|---|---|---|---|
| 1 | Source inventory | done (31 sources, all metadata unverified) | [[SOURCES]], [[register]] |
| 2 | Transcript coverage report | done: all 30 YouTube transcripts pulled through Mark's computer (42 h); only the Instagram reel A01 missing | [[register]] |
| 3 | Marketing knowledge base | 25 videos extracted in full and 5 long courses searched for gaps only (coordinator's pick, 22 Dec); 30 of 31 sources covered; almost nothing trade-specific (season, sales cycle) | `sources/`, `kb/` |
| 4 | Expert comparison | done (consensus, context-dependent, conflicting) | `kb/` |
| 5 | Claude Code / AI research | first pass from official docs (11 findings) | [[CLAUDE-DEV-RESEARCH]] |
| 6 | Skills | 5 written with eval cases; cases not yet run against a model | `.claude/skills/orova-*` |
| 7 | Agent architecture | done (reuses 2 existing agents) | [[ARCHITECTURE]] §6 |
| 8 | System architecture | done | [[ARCHITECTURE]] |
| 9 | Meta Marketing API spec | design done; Meta facts to re-verify (their docs are blocked here) | [[INTEGRATION-SPECS]] §A |
| 10 | Approval + financial safeguards spec | design done | [[INTEGRATION-SPECS]] §B |
| 11 | Testing and evaluation framework | pipeline, skill-structure and break-even tests built; model evals not run | [[ARCHITECTURE]] §7 |
| 12 | Roadmap | done | [[ROADMAP]] |
| 13 | Dependencies, risks, costs | done | [[ROADMAP]] |

Built and tested: `scripts/marketing_intel.py` (ingest, chunk, resume,
validate), `tests/test_marketing_intel.py`. Decision: [[0030-marketing-intel-pipeline-and-knowledge-base|ADR-0030]].
Audit: [[AUDIT]].

Timestamps in `sources/` are accurate to about 90 seconds (start of the passage).

## Left to do

1. Run the five skills' eval cases against a model.
2. A01 (Instagram reel): needs Mark's text or a recording.
3. Trade seasons and sales-cycle lengths: the videos barely cover them. Needs other sources.
4. Read Meta's ads MCP documentation in full before proposing a connection.

## How to resume

```bash
python scripts/marketing_intel.py status          # where things stand
python scripts/marketing_intel.py fetch V01       # cloud fetch is blocked by YouTube; use a browser and ingest
python scripts/marketing_intel.py ingest V01 file # or paste a transcript
python scripts/marketing_intel.py chunk V01
python scripts/marketing_intel.py next            # section to extract
# write findings into sources/V01.md, then:
python scripts/marketing_intel.py validate V01 && python scripts/marketing_intel.py done V01 1
```

Raw transcripts live in the project folder `marketing-intel/transcripts/`
(never in git; the repo is public).
