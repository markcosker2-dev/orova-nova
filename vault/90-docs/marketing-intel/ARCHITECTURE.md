---
name: marketing-intel-architecture
description: Architecture of OROVA's marketing-intelligence system - ingestion pipeline, knowledge base, cross-referencing, skills, agents, evaluation
type: doc
created: 2026-12-22
status: active
---

# Marketing-intelligence system: architecture (Stage 3)

Status: **design + working pipeline**. The knowledge base is empty until
transcripts can be reached ([[SOURCES]]). Decision record: [[0030-marketing-intel-pipeline-and-knowledge-base|ADR-0030]].

## 1. Where things live (and why not the brief's tree)

| Brief's folder | Here | Why |
|---|---|---|
| `knowledge/sources`, `transcripts` | Raw transcripts: project folder `marketing-intel/transcripts/` (never git). Register: `vault/90-docs/marketing-intel/register.json` | Repo is public; transcripts are third-party text. `knowledge/` is reserved for compiled facts (ADR-0005) |
| `knowledge/meta_ads` … `claude_development` | `vault/90-docs/marketing-intel/kb/<category>.md` | Narrative knowledge lives in the vault (CLAUDE.md file map); Mark reads it in Obsidian |
| per-source notes | `vault/90-docs/marketing-intel/sources/<ID>.md` | One note per source, validated by the script |
| `skills/` | `.claude/skills/` | Where Claude Code loads project skills |
| `agents/` | `.claude/agents/` | Same. Two of the six proposed agents already exist |
| `evaluations/` | `.claude/skills/<skill>/evals/` + `tests/` for deterministic code | Evals sit next to the thing they test |
| `experiments/` | `orova-experiments` skill's log | Already the experiment home |
| `reports/`, `documentation/` | this folder | One place |

Portability: everything is markdown, JSON and stdlib Python. Skills are plain
SKILL.md files any model can be prompted with. No provider lock-in beyond
Claude Code's loading conventions.

## 2. Ingestion pipeline (Phase 2, built and tested)

`scripts/marketing_intel.py`, stdlib only, 10 tests in `tests/test_marketing_intel.py`.

```
fetch ID  ──┐                        (youtube captions; blocked today)
ingest ID FILE ─┴─> transcript.json ──> chunk ID ──> sections/01.md, 02.md …
                    (segments with                 ([m:ss] text per line,
                     start/dur/text)                source URL in header)
                                                        │
             AI reads ONE section, writes findings  <───┘   next / done ID N
             into sources/ID.md  ──> validate ID  (deterministic gate)
                                         │
                       register.json  ──> register.md (generated)
```

- **Accepts** YouTube json3, youtube-transcript-api JSON, VTT, SRT, and text
  copied from YouTube's transcript panel. **Refuses untimed text**, so every
  finding can be traced to a timestamp.
- **Resumable:** `next` returns the first unprocessed section across all
  sources; `done ID N` records it. A usage-limit cut-off loses at most one
  section of work.
- **Honest failure:** a failed fetch writes the exact error into the register
  instead of a guess.
- **Duration** comes from the last caption and is flagged "estimated, not
  verified" until checked on the page.
- **Section size** defaults to 10 minutes (~1,500 words), small enough to
  extract carefully, large enough to keep an argument together.

## 3. Extraction protocol (Phase 3)

For each section the extracting agent writes rows into `sources/ID.md`:

```
| F7 | finding (the actual method, not a summary) | category | 12:41 | evidence | confidence | OROVA use | validation test |
```

- **category**: `meta_ads`, `direct_response`, `copywriting`,
  `creative_strategy`, `funnels`, `economics`, `home_services`, `claude_dev`, `other`.
- **evidence**: `verified` (needs a link to independent evidence),
  `expert-opinion`, `anecdote` (a story or one account's result),
  `claim-unverified` (a number or result stated without proof), `hypothesis`.
- **confidence**: high / medium / low, judged on evidence type and whether
  the speaker shows their reasoning.
- Quotes are kept short (one sentence) and only when wording matters.
- Rules: no invented numbers; a speaker's case-study result is `anecdote` or
  `claim-unverified`, never `verified`; sponsor or course pitches are skipped.

`validate` rejects rows with unknown categories or evidence types, timestamps
past the end of the video, missing OROVA use or test, or "verified" with no link.

## 4. Cross-referencing (Phase 4)

After extraction, findings are clustered by principle into
`kb/<category>.md`. Each principle gets:

```
### P-META-03: <principle>
Status: CONSENSUS | CONTEXT-DEPENDENT | CONFLICTING
Sources: V03 12:41 (supports), V11 4:02 (supports), V17 33:10 (contradicts), PLAYBOOK §3
Reasoning: …   Conditions: …   Limits: …
Fit for OROVA trades: HVAC ✓ / remodel ✓ / builder ? / pool ✓ (why)
Test: … (links to an experiment cell)
```

- CONSENSUS needs at least two independent speakers (two videos from the same
  channel count as one).
- The existing META_ADS_PLAYBOOK and research rules R1-R11 are sources in
  this comparison. A video never silently overrides the playbook; a conflict
  is written down and resolved by test or by Mark.
- Opinion, anecdote, hypothesis and verified evidence stay separately labelled
  all the way into the KB.

## 5. Skills (Phase 6, Stage 5)

Rule from the brief: no empty placeholder skills. Each skill is written only
once the KB has enough principles to fill its reference file, and each ships
with evals (§7). Planned set, mapped to what exists:

| Brief's skill | Decision | Builds on |
|---|---|---|
| meta-ads-strategist | **New** `orova-meta-strategist`: home-services campaign plans from KB + playbook | `ads` (generic), `meta-paid-social-strategist` agent |
| direct-response-copywriter | **New** `orova-ad-copy`: primary text, headlines, form copy for the four trades, Housing-category-safe | `copywriting`, `ad-creative` |
| creative-director | **New** `orova-creative-brief`: concept bank + testing matrix per trade | `ad-creative-strategist` agent, reel skills |
| funnel-specialist | **Fold into** `orova-meta-strategist` (instant form is the funnel at client #1) | Client Engine qualify rules |
| home-services-market-researcher | **New** `orova-client-research`: onboarding research pack per client | `customer-research`, `competitor-profiling` |
| media-buyer | **Fold into** `orova-campaign-analyst` (no live buying until API + approval exist) | playbook kill/scale rules |
| campaign-analyst | **New** `orova-campaign-analyst`: weekly read, booked-visit economics, recommendations | Client Engine weekly report |
| claude-systems-engineer | **Not a skill.** CLAUDE.md, `orova-start` and [[CLAUDE-DEV-RESEARCH]] already cover it | |

Five skills, not eight. Each SKILL.md stays under 500 lines with the KB
excerpts in `reference.md`, per the official skill guidance.

## 6. Agents

The brief proposes six agent groups. Agents cost a fresh context each run, so
only add one where tool restriction or context isolation earns it:

| Role | Agent | Status |
|---|---|---|
| Research (client onboarding pack, competitor ads by hand) | `market-researcher` style agent using `orova-client-research` | add when client #1 signs |
| Strategy | `meta-paid-social-strategist` | exists |
| Creative + copy | `ad-creative-strategist` | exists; point it at the new skills |
| Media buying | none: deterministic code + Mark's approval (see [[INTEGRATION-SPECS]]) | by design |
| Analytics | `campaign-analyst` agent, read-only tools | add with Marketing API read access |
| Transcript extraction | one fork per section batch, read-only | used during ingestion only |

## 7. Evaluation framework (Stage 6)

Three layers:

1. **Deterministic tests** (pytest, CI): pipeline parsing, validation gate,
   later the budget and approval guards. These must pass before merge.
2. **Skill evals** (`.claude/skills/<skill>/evals/cases.json`): 8-15 realistic
   prompts per skill with a rubric of checkable assertions, run with and
   without the skill in fresh sessions (the method in the official skills
   docs). Example assertions for `orova-ad-copy`:
   - no financing terms in ad text (Financial special ad category);
   - no invented results, reviews or urgency;
   - names the trade and service area;
   - each headline ≤ 40 characters;
   - offer matches `knowledge/facts` pricing where pricing appears.
   Pass bar: the skill run beats the no-skill run on the rubric and never
   fails a hard rule.
3. **Outcome evals** (after client #1): every campaign recommendation logs a
   prediction (expected CPL range, booked rate) before launch. The weekly
   analyst compares actuals with predictions; misses become KB updates or
   skill edits, which then re-run layer 2 as a regression check.

Self-improvement loop: outcome miss → finding in an experiment note → KB
principle status changes (e.g. CONTEXT-DEPENDENT → CONSENSUS for HVAC only) →
skill reference updated in a PR → evals re-run → Mark merges. Nothing changes
a production workflow without that PR.
