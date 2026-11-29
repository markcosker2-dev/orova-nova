---
name: orova-skills-inventory
description: Which skills in the three MIT reference repos matter for contractor lead gen, which assume email, and what was vendored or rejected
type: doc
created: 2026-11-29
status: active
---

# Skills inventory for contractor lead gen (29 Nov 2026)

Licences were **verified** by reading each repo's `LICENSE` file at the cloned commit:
- `coreyhaines31/marketingskills`: MIT, © 2025 Corey Haines
- `ericosiu/ai-marketing-skills`: MIT, © 2026 Single Grain
- `gooseworks-ai/goose-skills`: MIT, © 2026 GooseWorks

`extruct-ai/gtm-skills` was not used, per Mark's instruction (no licence, built around email). All repos were cloned read-only to a scratch folder, not installed into Nova.

## 1. marketingskills: relevant to contractors

| Skill | Use for OROVA | Assumes email? | Status |
|---|---|---|---|
| `competitor-profiling` | Dated competitor log (Experiment C) | No | **Vendored** to `.claude/skills/` |
| `reverse-engineer-marketing` | How rival agencies grew; public signals | Partly (6 refs). "Funnel Hack" mode buys products, which needs spend approval | **Vendored** with an OROVA override note |
| `customer-research` | Contractor interviews, review mining, presale learning | Barely (2 refs) | **Vendored** |
| `prospecting` | List building and qualification | **Yes**, heavily (18 email refs: email finding and verification) | Local copy kept (has OROVA edits); use only its list and qualification parts |
| `cold-email` | Reference for message structure only | **Yes**, entirely | Reference only; cold email is closed (ADR-0021) |
| `sales-enablement` | Call scripts, objection handling, one-pagers | Partly (5 email refs vs 12 call refs) | Not vendored; use for call-script structure |
| `sms` | Speed-to-lead text replies to opted-in leads | Mixed (26 email refs); covers TCPA/A2P 10DLC | Local copy exists; check A2P registration before any texting |
| `ads` / `ad-creative` | Meta lead-gen campaigns and creative | No | Local copies exist |
| `lead-magnets` | Not a fit: email-capture funnels | **Yes** (20 email refs) | Skip |
| `offers` | Not used: teaches scarcity and urgency tactics that conflict with policy | Low | Rejected |

marketingskills has **no dedicated cold-call or voice-script skill**. Phone scripting stays with OROVA's own `sales-intelligence` skill and the Retell prompt.

## 2. ai-marketing-skills: outbound engine (read; adapted in `02-phone-first-outbound-spec.md`)

- It is **email-native end to end**: an Instantly account audit, inbox warm-up, email copy scoring, capacity maths in emails/day, open and reply-rate targets. A preamble runs **telemetry scripts** (`telemetry/version_check.py`, `telemetry_init.py`), and a footer points to a commercial gateway. **Neither was run or adopted.**
- **Kept as ideas:**
  - the ICP template's sections (target, size, geography, buying signals, anti-ICP, offer fit, known objections)
  - "cross-signal" scoring (act when two independent sources flag the same company)
  - the iterate-until-good review panel (adapted to call scripts)
  - the human review gate before anything goes live
- **No code reused.** Nova already has a scorer (`score_lead_icp`); per the extension-first rule, its ideas extend that.

## 3. goose-skills: campaign and creative references (MIT, © 2026 GooseWorks)

The catalogue is mostly ecommerce (carts, stock, Klaviyo). These generalise to local contractor ads:

| goose skill | Why it fits | Caveat |
|---|---|---|
| `claims-gate` | Checks every claim in ad or script copy against approved claims | Matches OROVA's never-invent rule |
| `ad-policy-check` | Meta ad policy + **special ad category** check | Housing repairs may fall under Meta's Housing special ad category: **unverified**, see open decisions |
| `make-static-ads` | Concept grid, copy variants and review for static Meta ads | Product-photo assumptions; adapt to job-site photos |
| `plan-campaign` (+ `budget-and-tests`) | Budget split, test plan, per-channel minimums | Must stay at $0 until a budget is approved |
| `run-paid-campaigns-health-gate` | Pre-spend check: tracking, landing page, disapprovals | Drop the stock/product checks |
| `spend-gate` | Human yes before any credit or ad spend | Matches the approval list |

None are vendored yet. They're references for writing OROVA's own ad playbook when a budget exists.
