---
name: orova-first-client-delivery
description: How OROVA delivers for founding client #1 with what exists today, mostly by hand, at $0 to OROVA. Onboarding, lead flow, the consent rules, reporting and what costs money (needs Mark's yes)
type: doc
created: 2026-11-30
status: active
---

# First-client delivery plan (30 Nov 2026)

**Goal:** if a contractor says yes, deliver the founding offer ([[0025-founding-client-offer]]) properly for 90 days with what exists today. Mark and Claude do most of it by hand. Automate a step only once it has worked by hand (three-things rule: reliability before automation).

**What we promise** (the offer page, no more): Meta lead ads aimed at homeowners in their area, a fast first reply, a few qualifying questions, qualified leads handed to the owner, weekly reporting. **Not promised:** a number of jobs, calls or leads.

## 0. Readiness checklist (before the first DM goes out)

| # | Item | Owner | Status 30 Nov |
|---|---|---|---|
| 1 | LinkedIn: fix the primary-language headline, add a photo, set OROVA as the current role | Mark | open |
| 2 | Archive the IG posts with unsupported claims ([[2026-11-26-instagram-queue-audit]]): first the 27 Aug "47 qualified calls" carousel, then 6 Aug "$3,000", 7 Aug "8% vs 60%+", 31 Aug "a real conversation", 29 Aug "every agency we talked to" | Mark (IG app → ••• → Archive) | open. Not checkable from Claude: the Composio IG token expired 30 Nov |
| 3 | Offer page sender block: business email + postal address (the surname is already public on LinkedIn) | Mark | open. **No invented placeholder text goes out** |
| 4 | Interest form | Claude | **built 30 Nov** in Tally, "OROVA founding contractor interest", **unpublished draft**. Mark reviews it, then Publish in Tally → that link goes on the offer page |
| 5 | This delivery plan + agreement draft | Claude | done ([[10-founding-client-agreement-draft]]) |

## 1. Onboarding (week 1, about 2–3 hours of Mark's time)

1. **Signed agreement + first invoice** ([[10-founding-client-agreement-draft]]). No work starts before both are done.
2. **Meta access, client-owned.**
   - The client keeps their own Business Portfolio, ad account, Page and card.
   - They add OROVA as a partner (Business Settings → Partners → share assets, using OROVA's Business ID) and **assign the ad account and Page**. This second step is often missed.
   - Ad spend is billed by Meta to the client's card, never routed through OROVA. (Third-party guides, **vendor**; Meta's menu labels change, so check in the client's account.)
   - **Prerequisite:** OROVA needs its own Meta Business Portfolio. Free; Mark creates it.
3. **Kick-off call (30 min).** Cover:
   - service area and job types they want (and don't);
   - price floor / budget range worth driving out for;
   - who receives leads and how (text, email, call);
   - working hours;
   - photos of real jobs for the ads.
   - Write it up as a one-page brief, filed outside git (client data).
4. **Housing ads check.** Check whether the client's ads fall under Meta's special ad category rules (**unverified**). If they do, targeting is limited. Set expectations before launch.

## 2. The lead flow for client #1 ($0 to OROVA)

The constraint is texting. An automated text from the client's number is "A2P" business messaging. In the US that needs **10DLC registration of the client's brand**.

Twilio's posted fees (**primary vendor docs, Aug 2025 pricing; recheck before spending**):
- ~$4.50 (low-volume) or ~$46 (standard) brand registration, one-time;
- $15 campaign vetting, one-time;
- ~$1.50–$10 a month per campaign;
- plus per-message fees.

So texting costs money and takes approval time. **Client #1 starts without automated SMS:**

| Step | How (week 1–2) | Cost |
|---|---|---|
| Ad | Meta lead ad with an **Instant Form, "higher intent" type**, plus 3–4 qualifying questions: location/zip, job type, timeline, owns the home | client's ad spend |
| Consent | A **custom disclaimer checkbox** on the form: "I agree [Business] may contact me by phone, text or Messenger about this request." Separate from the privacy-policy link. **Required before any call or text.** (FCC 24-17 for AI voice; vendor guidance for SMS consent, **unverified**) | $0 |
| Alert | New lead → owner and OROVA notified within minutes: Meta's own lead notifications, or Meta lead → Google Sheet via the existing Make account (free plan ops) | $0 |
| First reply | **Inside 5 minutes during working hours.** Owner (or OROVA, if the client authorises it) replies **by hand** from the client's phone or Messenger, using OROVA's reply script. A person typing from their own phone is not automated A2P | $0 |
| Qualify | Lead tagged hot / warm / not a fit from the form answers. Hot → owner calls the same day | $0 |
| Log | One row per lead in a client sheet: time in, time of first reply, tag, booked yes/no | $0 |

**Alternative ad type to test in month 1:** Click-to-Messenger ads. The homeowner starts the chat, and Meta's free instant reply plus saved replies handle the first response, so no 10DLC is needed. Run both if the client's budget allows, then compare cost per booked visit.

**Automation comes later, and each piece needs Mark's yes:**
- registering the client's brand for 10DLC texting (client pays, or it's built into the fee);
- AI calls via Retell, only for leads who ticked the consent box ([[04-speed-to-lead-flow]], [[03-consent-suppression-spec]]).

## 3. Weekly rhythm (about 1–2 hours a week of Mark's time)

- **Mon:** Claude drafts the weekly report from the lead sheet and Meta Ads Manager numbers the client shares: spend, leads, cost per lead, median first-reply time, hot leads, booked visits, cost per booked visit. Mark sends it. **Report only numbers we have.**
- **Wed:** creative check. If frequency is over about 3 or cost per lead is rising, Claude drafts 2 new ad variations and Mark approves them.
- **Day 30 / 60 / 90 review:** keep, change or stop. Day 90: month-to-month at the same fee, or end. Ask permission before using any result publicly.

## 4. What would block delivery (decide before signing)

- **OROVA is not a registered company yet** (owner, 30 Nov). Mark works as a **freelancer (sole trader)**, so the agreement is between the client and Mark personally, "trading as OROVA".
  - That's normal for a first client, but Mark is personally liable.
  - Before client #1 pays, Mark should check two things with a local accountant or the tax office:
    1. how to register as a freelancer / self-employed;
    2. how to declare foreign client income.
  - ⚖️ Claude can't advise on this; it's country-specific.
- **No lawyer.** The agreement is a plain-English draft. Low-cost options: a fixed-fee contract review, or a reputable freelancer contract template adapted to our terms (**unverified**; pick one before signing client #1).
- **No OROVA business email** (only a personal Gmail). Fine for client #1; get one before client #2. A domain + email costs money, so Mark's call.
- **Time zone.** Mark is on **UTC+8**. Seattle/Portland business hours (8am–5pm Pacific) are **midnight–9am** for Mark.
  - So the **client's owner covers the first reply during their day**. OROVA covers whatever overlaps with Mark's morning, plus all setup, ads and reporting. The agreement's "who replies when" section must say this.
  - Scheduled Reels already post at 07:00 Seattle (23:00 UTC+8).

Sources (vendor, check before relying): [Twilio 10DLC fees](https://support.twilio.com/hc/en-us/articles/1260803965530), [Twilio campaign vetting FAQ](https://support.twilio.com/hc/en-us/articles/11587910480155-A2P-10DLC-Campaign-Vetting-FAQ), [Jon Loomer: Meta lead ads features](https://www.jonloomer.com/11-new-meta-lead-ads-features/), [Klaviyo: consent from Meta lead forms](https://help.klaviyo.com/hc/en-us/articles/14318416590235), [Jon Loomer: clients add you as partner](https://www.jonloomer.com/qvt/have-advertising-clients-add-you-as-a-partner/), [Leadsie: request access to a Meta portfolio](https://www.leadsie.com/blog/request-access-meta-business-portfolio).
