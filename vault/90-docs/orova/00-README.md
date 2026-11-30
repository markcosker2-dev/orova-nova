---
name: orova-specs-index
description: Index of the 29 Nov 2026 OROVA specs and playbooks, plus the verified / vendor / not-checked list
type: doc
created: 2026-11-29
status: active
---

# OROVA specs and playbooks (29 Nov 2026), specs only

Nothing here places calls, sends texts or emails, or runs DMs. Live outreach needs Mark's explicit approval per campaign.

**Location note:** the brief asked for `orova/` and `docs/open-decisions.md` at the repo root. They live here instead for two reasons:
- The repo's `.gitignore` ignores every `docs/` folder, so the file would never reach git or Mark's Obsidian copy.
- `CLAUDE.md` keeps new docs out of the root.

| File | Task |
|---|---|
| [[01-skills-inventory]] | 1 + 3: relevant skills, email assumptions, goose-skills licences |
| [[02-phone-first-outbound-spec]] | 2: outbound-engine rewritten phone-first |
| [[03-consent-suppression-spec]] | 4: consent capture, opt-out propagation, DNC scrubbing |
| [[04-speed-to-lead-flow]] | 5: inbound speed-to-lead flow |
| [[open-decisions]] | 6: Google Maps, Meta data source, outbound consent model, old DM agents |
| [[05-linkedin-account-build]] | LinkedIn profile, warm-up and manual outreach (added 29 Nov) |
| [[06-getting-clients-without-email]] | Researched, ranked non-email channels (added 29 Nov) |
| [[07-dm-outreach-research]] | Messenger/IG DM rules, limits, realistic reply rates, protocol (added 29 Nov) |
| [[08-social-growth-plan]] | 30-day IG + Facebook growth and LinkedIn launch plan (added 29 Nov) |
| [[09-first-client-delivery]] | Readiness checklist + how client #1 is delivered at $0, mostly by hand (added 30 Nov) |
| [[10-founding-client-agreement-draft]] | Plain-English founding-client agreement DRAFT + invoicing options (added 30 Nov) |

## What was verified, what is vendor marketing, what was not checked

**Verified (primary source read):**
- **FCC 24-17:** adopted 2 Feb 2024, released 8 Feb 2024. AI-generated voices fall under the TCPA "artificial or prerecorded voice" restriction and need the called party's prior express consent. Source: the ruling PDF on docs.fcc.gov.
- **Repo licences:** marketingskills, ai-marketing-skills and goose-skills are MIT (each `LICENSE` file read).
- **ai-marketing-skills outbound-engine:** email/Instantly-based, runs telemetry scripts, has a commercial gateway footer (its `SKILL.md` read).
- **Seattle Trade Permits dataset `c87v-5hwh`:** has contractor, permit type and issue date (City of Seattle API).
- **Nova's own code:**
  - consent sources in `call_consent.py`
  - opt-out on call → `add_suppression`
  - `is_dnc_registered` fails open and is unconfigured

**Unverified (search summaries or secondary sources):**
- The 11th Circuit vacatur of the one-to-one consent rule (Jan 2025).
- Written-consent requirements for telemarketing.
- The B2B DNC exemption (FTC pages returned 404).
- State mini-TCPA rules.
- Meta Ad Library API scope (page is JavaScript-rendered).
- Whether contractor ads fall in Meta's Housing special ad category.
- Google Maps Platform scraping clause (page didn't render).
- HBR 2011 "7× within an hour" (hbr.org blocked).
- The 31-day DNC re-scrub cadence.
- The A2P 10DLC requirement for texting.
- Consent-revocation timing.

**Vendor marketing (don't use as fact):**
- The "100× at 5 vs 30 minutes" figure (InsideSales study).
- "30–50% more booked estimates" (vendor pages).
- "Meta leads are lower-intent" (agency pages).
- All competitor performance numbers.

**Not checked at all:**
- The "June 2026 FCC ruling": none found. Treat as non-existent until a primary cite appears.
- Retell's own TCPA tooling.
- Make's handling of suppression events.
- FTC DNC registry fees.
- Meta lead-form consent-checkbox mechanics.
- Every ⚖️ item, which needs a lawyer.
