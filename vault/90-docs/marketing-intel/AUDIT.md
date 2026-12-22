---
name: marketing-intel-audit
description: Mission understanding and Stage 1 repository audit for the marketing-intelligence system (22 Dec 2026)
type: doc
created: 2026-12-22
status: active
---

# Mission understanding and repository audit (Stage 1)

## 1. The mission, as understood

Build a reusable, traceable marketing-intelligence system so OROVA can run
Meta lead generation for US home builders, remodelers, pool builders and HVAC
companies with AI doing most of the research, strategy, creative, copy,
campaign preparation, analysis and reporting. Mark acquires, closes and
onboards clients, supplies access and approves important decisions.

Order of work, from the brief: audit, then prove a transcript pipeline on one
small section, then scale across the 31 supplied sources, then cross-reference
experts, then build the knowledge base, skills, evaluations and the
integration and safeguards designs, then a roadmap. Nothing touches a client
account, spends money or deploys without Mark's yes.

What it is **not**: retraining Claude. "Self-improving" here means better
knowledge files, skills, prompts, tests and recorded experiments, each change
reviewed.

Two corrections to the brief, recorded rather than silently applied:
- The brief says "five videos" and "100 hours". It actually lists **24
  marketing videos and 7 additional sources (31 in total)**. Durations are
  unverified until the videos can be opened.
- The brief's suggested `knowledge/` tree would collide with the repo's
  existing `knowledge/` folder, which is reserved for compiled business facts
  (ADR-0005). See the architecture for where things go instead.

## 2. What already exists and gets reused

| Existing piece | Where | How it's used here |
|---|---|---|
| Meta lead-gen playbook (structure, naming, creative testing, kill/scale rules, compliance gates) | `vault/90-docs/program-2026-12/META_ADS_PLAYBOOK.md` | The baseline every video finding is compared against. Findings that agree raise its confidence; findings that disagree become CONFLICTING entries, not silent edits |
| Meta ads and outreach research report (rules R1-R11) | `vault/90-docs/program-2026-12/research/reports/` | Second baseline, already source-attributed |
| Client Engine v1: Meta lead webhook, qualification, store, weekly report (ADR-0029, proposed) | `app/client_engine/` | The future Meta Marketing API integration extends this package, it doesn't start a new one |
| Outbound gate hook (ADR-0027) | `.claude/hooks/outbound_gate.py` | Pattern for the deterministic approval gate on campaign writes |
| Canonical facts + compiler (ADR-0005) | `knowledge/facts/company.json` | Pricing and offer facts stay there. Skills reference them, never copy them |
| Vendored marketing skills: `ads`, `ad-creative`, `copywriting`, `cro`, `customer-research`, `competitor-profiling`, `marketing-plan` | `.claude/skills/` | General craft layer. New OROVA skills add the home-services and evidence layer on top instead of duplicating them |
| Agents: `meta-paid-social-strategist`, `ad-creative-strategist`, `discovery-coach`, `minimal-change-engineer` | `.claude/agents/` | Already cover two of the brief's proposed agents. Reuse before adding |
| YouTube transcript method (desktop browser pane, "Show transcript") | project memory, 18 Dec | One of the two ways to get transcripts (see SOURCES access) |
| Experiments skill (cost per booked call, preflight) | `.claude/skills/orova-experiments/` | Home for recorded experiments; the marketing evaluation loop writes there |

## 3. Constraints that shape the design

- **Public repo.** Third-party transcripts are copyrighted text, so they are
  never committed. Only extracted findings with short quotes and timestamps go
  in git. Raw transcripts live in the shared project folder.
- **$0 budget.** vidIQ transcripts cost 5 credits each and the account has 4
  until 4 Jan. Composio and Firecrawl runs are paid. So the plan uses only free
  paths.
- **Network.** This cloud environment blocks `www.youtube.com`,
  `instagram.com` and `developers.facebook.com`. `code.claude.com` is
  reachable. The pipeline fetch was tried and the block is recorded in the
  register.
- **Single source of truth.** `register.json` owns processing state; the
  markdown register is generated.
- **PR 299 is open** and edits `active-context.md` and `PROGRESS.md`. This work
  adds new files only and leaves those two for after 299 merges, to avoid a
  conflict.

## 4. Gaps found

1. No source of video knowledge exists yet: zero transcripts are reachable
   from the cloud.
2. No campaign-write integration exists: Client Engine reads leads only.
   There is no Marketing API app, no Business verification and no client ad
   account access (all expected before client #1).
3. No evaluation harness for marketing skills exists. Tests cover Nova code,
   not whether a skill applies knowledge correctly.
4. Several vendored skills are generic SaaS-oriented; none encodes the
   home-services differences (seasonality, ticket size, Housing special ad
   category, service radius).
