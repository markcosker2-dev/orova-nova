---
name: program-2026-12-plan
description: Plan for Mark's 3 Dec 2026 mission, taking OROVA from "mostly working" to reliable, clean and autonomous at $0, in 8 phases, with acceptance criteria and risks
type: doc
created: 2026-12-03
status: active
---

# OROVA autonomy program: plan (started 3 Dec 2026)

**Living state:** [[PROGRESS]] · **Changes:** [[CHANGELOG]] · **Owner rules:** [[operating-brief]], `CLAUDE.md`

## Ground rules for this program (where the brief and the repo differ)

These win over the mission text where they conflict, because they're Mark's standing decisions or the law.

| Mission says | What we do instead | Why |
|---|---|---|
| `PLAN.md`, `PROGRESS.md` etc. at the repo root | They live here, in `vault/90-docs/program-2026-12/` | CLAUDE.md: no new docs at the repo root. This way they also show up in Obsidian |
| DMs "with the demo-number approach" (`orova-dm-outreach-voice`) | No demo number in any copy | ADR-0018. The Retell demo is also still on HOLD |
| Target lists from Google Maps/Places | Licence and permit registries (WA L&I, City of Seattle, OR CCB) | CLAUDE.md "Never": no Google Maps scraping (ADR-0014) |
| Message Mark on Telegram | Drafted in chat. Telegram comes only after a deploy Mark approves | This cloud session has no bot token (owner's choice), and Nova's bot runs in production |
| Commit to a branch, never `main` | Yes. **Code PRs wait for Mark's OK before merging**, docs-only PRs merge when CI is green | Render auto-deploys `main`, and deploys need Mark's approval |
| Install skills and agents | Vet the source first. Anything new outside the repo needs Mark's yes (CLAUDE.md) | Unverified packs are banned |
| Adspirer / Meta API | Its MCP fails to connect here (proxy). The playbook and skill work in draft mode only | No live campaigns; no client account exists yet |

**Pace:** Mark is on Claude Pro ($20/mo). Work runs in small, resumable slices. [[PROGRESS]] is updated after every slice, so a usage limit or context reset loses nothing.

**Hard stops (mission rule 4 + CLAUDE.md):** no spend, sends, posts, live ads, deletions, credential changes or deploys without Mark's explicit, current yes. The outbound gate hook (ADR-0027) enforces this for MCP tools.

## Phases

Each phase reuses what already exists. Most of the system is built; the work is closing gaps and proving it.

### Phase 1: audit and cleanup
**Already exists:**
- 1,840 passing tests and CI (pytest, CodeQL, a narrow ruff security gate);
- `/health`, JSON logging (`json_logger.py`), a circuit breaker, the approval gate, DNC/compliance and the consent gate;
- Drive backups, `.env.example`, `render.yaml` and a Dockerfile.

**Do:**
1. `ARCHITECTURE.md`: the current system map with a diagram, generated from the code rather than memory. It becomes the canonical map and supersedes the July master doc's architecture section.
2. Clean the root clutter: about 12 ad-hoc scripts at the repo root (`check_auth.py`, `cleanup_db.py`, `hunt_leads.py`, …). For each one, move it to `scripts/`, delete it as dead (only if it's in git history and unreferenced), or keep it, with the reason logged. **No data deletion.**
3. **A global kill switch:** `OROVA_KILL_SWITCH` (env) plus a runtime flag, checked by every worker lane and every send/call path, plus a Telegram `/kill` and `/resume`. Today only per-source switches exist. This is the single biggest reliability gap for unattended running.
4. **An idempotency audit** on every send/call path: one key per (lead, channel, step), so a send can never happen twice.
5. **One-command setup and run** (`scripts/setup.sh`, `scripts/run_dry.sh`) that never touches the production `.env`.
6. **An unattended dry-run harness:** run every lane once against a temp DB with all sends stubbed, and assert there are no side effects.
7. **A security and compliance pass:** secret scan, input validation on webhooks, least-privilege review, lead-data handling. Write it up with CAN-SPAM, TCPA, Meta and Instagram rules marked verified or unverified.

**Acceptance:** CI green; `run_dry.sh` completes end to end with zero external sends (stub call counts asserted in a test); kill-switch tests pass; ARCHITECTURE.md reviewed against the code; the cleanup log is written.

### Phase 2: Telegram bot
**Do:**
- run the `telegram-bot-security-audit` skill on the bot code (allowlist, token handling, injection, webhook secret, rate limits, PII in logs);
- fix what it finds;
- add a daily digest built from real counts only (leads, replies, errors, the approval queue), inline approve/reject buttons for queued drafts, and the `/status`, `/kill` and `/resume` commands.

**Acceptance:** audit findings fixed or rebutted with tests; the digest renders from the test DB; button callbacks are verified against the allowlist. Live behaviour waits for a Mark-approved deploy.

### Phase 3: skills and agents
**Do:**
- write `SKILLS.md` (the inventory: source, licence, why each skill is here);
- run a gap analysis against the needed areas;
- write an agent gap analysis covering the 10 agents named in the mission (purpose, inputs and outputs, tools, the free stack and its limits, priority);
- build the high-priority ones as extensions of what exists (extension-first rule).

New installs only after reading the full source; anything from outside the repo needs Mark's yes.

**Acceptance:** SKILLS.md and the agent doc are complete, and the built agents have tests.

### Phase 4: Meta ads playbook (research → draft-only tooling)
**Research, with sources dated within the last 6 months:**
- Andromeda and what came after it;
- creative diversity, account consolidation, Advantage+;
- the learning phase;
- Instant Forms vs. other lead-gen formats;
- the Housing special ad category;
- Pixel + CAPI and lead-to-revenue tracking;
- benchmarks per trade.

**Deliverables:** `META_ADS_PLAYBOOK.md`, a draft-only ads skill, and a client ad-account onboarding checklist (this extends `09-first-client-delivery`).

**Acceptance:** every factual claim is cited or marked unverified; the skill produces a campaign plan, copy and briefs as files only.

### Phase 5: cold outreach
**Reuse:** the DM batches built on 2 Dec, the registry lists and the consent/opt-out rules.

**Do:**
- research platform limits and the law;
- write a lead-scoring rubric (extending `score_lead_icp`, not a new scorer);
- write a first touch with 3 variants, a follow-up sequence, objection replies and an A/B plan;
- set up a tracking sheet layout and the approval queue (Nova's `approval_gate`).

**Acceptance:** drafts pass the humanizer score of 60+; no demo number, price or invented claim; nothing is sent.

### Phase 6: content engine
**Reuse:** `orova-reels`, the 9 Reels scheduled through 21 Dec, and the strategy skills.

**Do:**
- write `CONTENT_RESEARCH.md` (Brika and web search, citing what's available);
- build a 30-day calendar (22 Dec–20 Jan, after the current schedule);
- write 10 ready-to-approve scripts or posts, queued as **drafts** in Metricool only with Mark's yes.

**Acceptance:** original content only; every post passes the pipeline QA.

### Phase 7: works while Mark sleeps
**Do:**
- define the nightly loop on Nova's existing worker lanes (research → draft → queue → monitor replies → draft responses → report);
- add retries, alerts and kill-switch checks;
- build a morning digest of the top 5 decisions;
- run a 48-hour simulation with an accelerated clock, in the dry-run harness.

**Acceptance:** the simulation report lists what broke and what was fixed; free-infrastructure limits are documented.

### Phase 8: client #1 prep
**Extend** `09-first-client-delivery`, `10-founding-client-agreement-draft` and `11-never-miss-a-job-offer` with:
- an onboarding SOP;
- a contract checklist (flagging where a lawyer is needed);
- lead delivery alerts to the contractor;
- a weekly report template;
- "when to start paying for each tool" revenue triggers.

**Acceptance:** one SOP per service line, linked from active-context.

### Final
`FINAL_REPORT.md`:
- what changed, with evidence;
- what's still risky or unverified;
- what needs Mark's approval;
- the free-vs-paid tool table;
- the top 10 next actions.

Then a short chat message.

## Risks

- **Pro usage limits:** mitigated with small slices and PROGRESS.md.
- **Deploy risk:** code changes reach production only after Mark approves the merge. Render's free disk is ephemeral, so a full backup must be verified before any deploy (brief §9).
- **Stale Meta knowledge:** Phase 4 cites current sources only.
- **Scope creep:** the three-things rule applies; a change must improve data quality, conversion or reliability.
- **Blockers:** after 3 attempts, log the blocker in PROGRESS.md and move on.
