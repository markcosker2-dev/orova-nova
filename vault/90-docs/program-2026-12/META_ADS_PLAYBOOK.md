---
name: meta-ads-playbook
description: OROVA's Meta lead-gen playbook for residential contractors (Dec 2026). Account structure, naming, creative testing, weekly checklist, kill and scale rules with numbers, reporting template, compliance gates. Draft only; no live spend without Mark's yes
type: doc
created: 2026-12-03
status: active
---

# Meta ads playbook: contractor lead gen (Dec 2026)

**Evidence base:** [[Meta ads and outreach research]] (research report, 3 Dec 2026). Rule numbers like (R7) point to its table of rules. Claims marked **unverified** stay that way until they're checked against a Meta page or our own data.

**Hard gates:**
- Nothing launches, changes budget or spends without **Mark's explicit, current yes**.
- Accounts are always **owned by the client**, and the client pays Meta directly ([[09-first-client-delivery]]).
- OROVA runs no ads of its own under the $0 rule.

**The one-line strategy:** at contractor budgets, Meta's system does the targeting and the creative tells it who the ad is for. The account will rarely leave "learning". So OROVA wins on **creative variety and fast, honest follow-up**, and judges everything on **cost per booked visit**, not cost per lead.

## 1. Account structure

| Item | Rule | Basis |
|---|---|---|
| Campaigns | **One** Leads campaign per client per service line | R1 |
| Ad sets | **One** ad set until weekly budget ÷ (CPL × 50) ≥ 2. At ~$43 CPL that's ~$4,300/week, so in practice it's always one | R1, Meta formula |
| Learning | Expect **"Learning limited"**. Meta says it's not a penalty. Exiting learning needs ≈ 7.14 × CPL per day (~$300/day at $43). Don't chase it | R2 |
| Audience | **Advantage+ Audience** on; location = service area; age minimum only if the client's job needs it (and not when a Special Ad Category applies) | R6, R7 |
| Placements | **Advantage+ Placements**. Act only when the breakdown shows a placement with a worse **booked rate**, using a placement value rule, not removal (ad-set placement controls are being retired for Leads) | R6 |
| Special Ad Category | **Housing:** declare it by default on repair and remodel ads whenever it's unclear (Mark, 4 Dec, [[0028-declare-housing-special-ad-category-when-in-doubt|ADR-0028]]); skip it only when the campaign clearly isn't Housing, with the reason in the client file ([§7](#7-compliance-gates-before-any-ad-goes-live)). **Financial:** mandatory if the ad mentions financing, 0% APR or $X/month, so keep financing **out of the ad** | R7 |
| Radius | Plan for **≥15 miles**, with a named service-area question in the form (not ZIP, see §11) | R7 |
| Form | **Instant Form, Higher intent** + **SMS/WhatsApp OTP** + conditional logic (named service-area question, project type, timeline; **no ZIP or address question**, see §11) + optional call/text consent checkbox naming the client | R8, R9 |
| Budget | Start at what the client's capacity supports, typically **$30–$50/day** (≈ 21–35 leads/month at $43 CPL, unverified for any single trade) | R11 |

## 2. Naming convention

```
Campaign:  {CLIENT}_{TRADE}_LEADS_{GEO}_{YYMM}
Ad set:    {CLIENT}_{TRADE}_{GEO}_ADV+_{FORMTYPE}
Ad:        {CONCEPT#}-{ANGLE}-{FORMAT}-{VERSION}    e.g. C03-REPLACEQUOTE-UGC-V1
Form:      {CLIENT}_{TRADE}_HI_{YYMMDD}_v{N}        (a running form can't be edited, only duplicated → bump v)
```

The concept number ties every ad to the concept log (§3), so results roll up by **idea**, not by file.

## 3. Creative testing framework

- **3–6 distinct concepts live** in the ad set (R3).
  - Distinct means a different **hook, person, look or format**.
  - Swapping overlay text on the same video does **not** count (agency report of Meta guidance, unverified on record).
- **About 1 new concept a month**, added in the weekly batch (R3). Retire concepts by idea, never by date.
- **Concept sources, real only:**
  - the owner or crew on site;
  - real job photos and video;
  - a customer quote **with written permission**;
  - process explainers (what a tune-up includes).

  Never AI-made "finished jobs" or invented results (R10).
- **Angle bank per trade:** match the offer to the season.

  | Trade | Angle | Season |
  |---|---|---|
  | HVAC | Pre-season tune-up with a real calendar deadline; replacement quotes in shoulder months | Shoulder months |
  | Plumbing | Water heater and frozen pipes | Nov–Jan (Seattle) |
  | Roofing | Inspections | Spring, and after storms |
  | Remodeling | Consultation | Jan–Apr and Sep–Dec |

  Sources are agency and vendor data, directional only.
- **Banned in copy (R10):**
  - personal attributes ("homeowners over 60", "can't afford…", "your AC is 15 years old", first names);
  - federal tax-credit claims (25C/25D ended 31 Dec 2025; 30C ended 30 Jun 2026);
  - deductible promises;
  - financing in the ad;
  - fake countdowns;
  - "free" offers unless they're genuinely free with no conditions (FTC 16 CFR 251, not reviewed in detail).
- **Log every concept** in the client sheet's `concepts` tab: concept #, angle, format, launch date, spend, leads, booked, cost per booked, status.

## 4. Weekly optimisation checklist (one fixed day, e.g. Tuesday)

All edits happen **on this one day**. Every ad set gets a full 7 days before it's judged. Never pause for 7+ days, because that resets learning (R4).

1. **Pull numbers** (7-day click attribution; view windows beyond 1 day are gone from the API since 12 Jan 2026, R14):
   - spend, impressions, reach, frequency, CTR;
   - leads and CPL;
   - from the lead sheet: contacted, qualified, booked and attended, **with denominators**;
   - median first-reply time.
2. **Lead quality:**
   - % OTP-verified;
   - % out-of-area (ZIP);
   - % renters or not-a-fit;
   - age and placement breakdowns compared with booked rate.
3. **Fatigue triggers (R5):**
   - frequency **>3** with flat reach;
   - CPL **+40–50%** over its 4-week average;
   - CTR **−20%**.

   Any one of these → swap in the next concept.
4. **Apply the kill and scale rules** (§5), then batch every change into one edit.
5. **Speed-to-lead audit:** any lead not answered within **5 minutes in working hours** gets flagged to the client. Speed raises contact odds; it's not proven to multiply closes (R11 note).
6. **Write the weekly report** (§6). Mark reviews it before it goes out, for the first 4 weeks per client.

## 5. Kill and scale rules (numeric)

These are OROVA's operating rules, built from the research thresholds. They aren't Meta rules, and we'll recalibrate them on our own data after 8 weeks.

| Rule | Trigger | Action | Approval |
|---|---|---|---|
| **K1** Dead ad | Spend ≥ **2× target CPL** with 0 leads after 7 days | Pause that ad (in the weekly batch) | Mark |
| **K2** Expensive ad | CPL ≥ **1.5× the ad-set CPL** after ≥ 10 leads | Pause; keep the concept's learning in the log | Mark |
| **K3** Junk ad | Booked rate < **half** the ad-set booked rate after ≥ 15 leads | Pause, even if CPL looks good | Mark |
| **K4** Fatigue | Any §4.3 trigger | Replace with the next concept | Mark |
| **K5** Account stop | Cost per booked visit > **2× the client's break-even** for 2 straight weeks, or the client can't answer leads within 1 working hour | Pause the campaign, then a call with the client | Mark + client |
| **S1** Scale | Cost per booked visit ≤ target for **2 straight weeks**, and the client has capacity | Raise the budget in the weekly batch, **max +20%** (agency rule of thumb; Meta publishes no threshold) | Mark + client |
| **S2** Second ad set | Weekly budget ÷ (CPL × 50) ≥ 2 | Consider a second ad set (e.g. a separate service line) | Mark |

**Break-even** is the client's average job margin × booked-to-sold rate. Agree it in week 1 and write it in the client file.

## 6. Weekly client report template

```
OROVA weekly report: {Client}, {week start}–{week end}
Spend: $X   Leads: N   CPL: $X (category avg ~$43, WordStream 2026)
Contacted: a of N   Qualified: b of N   Booked: c of N   Attended: d of c
Cost per booked visit: $X (target $Y)   Median first reply: Z min (target < 5 in hours)
Top concept: C0x (why)   Paused: C0y (rule K1/K2/K3)
Next week: {one change}, applied {day}
Notes: only numbers we have; nothing estimated.
```

## 7. Compliance gates before any ad goes live

- [ ] **Special Ad Category decision written in the client file** (declare Housing or not, and why). **Default: declare when in doubt** (Mark, 4 Dec, [[0028-declare-housing-special-ad-category-when-in-doubt|ADR-0028]]).
- [ ] No financing in the ad, or the Financial category is declared.
- [ ] Copy has passed the R10 bans list; every claim can be backed up; photos are the client's real work.
- [ ] Form: Higher intent, OTP and a named service-area question, no ZIP, city, address, age or gender (§11). Ask ownership by phone until the lawyer answers (Fair Housing, open question), and an **optional** consent box that names the client, with a privacy policy that names the agency (R9).
- [ ] The Lead Ads Terms have been accepted **on the client's Page** by the client.
- [ ] Measurement ready (§8).
- [ ] Mark's explicit yes to launch and to the budget.

## 8. Measurement (minimum, $0)

- **Instant Form leads** need no Pixel. For each lead, store the **Meta Lead ID**, campaign, ad set and ad IDs, and a timestamp per stage (R12).
- **Stages:** Lead → Contacted → Qualified → Booked → Attended → Sold (+ value).
- **Feed stages back with Conversions API for CRM** (unhashed `lead_id`, `event_time` after the lead, ≥3 stages, one send per stage). Optimise on conversion leads **only at ≥200 leads a month, daily upload, the stage reached within 28 days and ≥60% coverage** (R12); a single small contractor rarely gets there.
- **Free routes:** Zapier "Send Funnel Event" (free action) or a self-written Graph API script. **Both need a client system-user token: a credential, so Mark's approval is needed.**
- **Landing pages only:** Pixel + CAPI deduplicated by `event_id` within 48 hours; UTMs with `{{ad.id}}`; Event Match Quality ≥6, target 8 (R13).

## 9. Ads tooling (draft-only)

There's no live ads tooling yet. The adspirer and Meta MCPs don't connect from this environment, and no client ad account exists. Until then, OROVA produces **files only**: the campaign plan (this structure, filled in), the concept log, ad copy and creative briefs. These are reviewed by Mark, then built by hand in the client's Ads Manager. A tool that changes spend will always route through Mark's approval (ADR-0027 outbound gate).

## 10. Checked against Meta's own pages, 22 Dec 2026

These corrections win over the sections above. Evidence: [[2026-12-22-ads-test]].

- **Form notice (required, was missing):** Meta wants a [reasonably prominent notice](https://www.facebook.com/business/help/577692999518567) of why details are collected and who receives them. Name OROVA on the form, not only in the privacy policy.
- **Advantage+ audience (§1):** still [rolling out for Housing ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/audiences/special-ad-category). Check the client's account; the fallback is broad targeting.
- **Learning (§4):** any targeting or creative change, **or adding an ad**, [restarts learning](https://www.facebook.com/business/help/316478108955072). Review weekly, but edit only when a rule calls for it.
- **Ad text:** Meta [recommends](https://www.facebook.com/business/help/908491205873167) about 125 characters of main text and 40 for the headline.
- **Budget (§1):** use the offer's minimum of $2,000 a month (about $65 a day), not $30-$50 a day.
- **Tooling (§9):** Meta now has an [official ads connector](https://www.facebook.com/business/help/1456422242197840) for AI tools. It creates campaigns paused. Not connected; using it needs Mark's approval.
- **Lead-quality goal (§8):** new campaigns [can't use it](https://www.facebook.com/business/help/375478503258484) without the Conversions API. Start on "Maximize number of leads".

## 11. Corrections from the per-trade playbooks, 23 Dec 2026

Read on Meta's own pages. These win over the sections above.

- **No ZIP, postal code, city, street address, age or gender on a US Housing lead form** ([Meta, About lead ads](https://www.facebook.com/business/help/1481110642181372)). Custom questions may ask location preferences but may not copy those fields. Use "Is the project in [County A] or [County B]?" and get the address by phone. Whether Meta approves that wording is untested.
- **Nova:** leave `service_zips` empty for Housing clients. Put the county or town names in `service_areas` instead: a "no" or outside answer is rated cold, a yes or a listed name counts as in area, and anything unclear is warm with "check the area" (built 23 Dec, live once its PR merges).
- **Higher intent forms** are only delivered in the Facebook and Instagram feeds on phones ([Meta](https://www.facebook.com/business/help/252352181957512)). Make 4:5 feed creative first.
- **Daily spend** can run up to 75% over the daily budget; the week is capped at 7 times it ([Meta](https://www.facebook.com/business/help/190490051321426)).
- **Retargeting** with custom audiences is allowed under Housing; lookalikes are not ([Meta](https://developers.facebook.com/docs/marketing-api/audiences/special-ad-category)). Lead-form audiences last 90 days at most.
- **K1 (dead ad), for Mark to decide:** at 2x target cost with no leads, a good ad is paused by chance about 1 time in 7; at 3x about 1 in 20. Recommended: 3x. The rule stays 2x until Mark says yes.
