---
name: orova-linkedin-account-build
description: How Mark builds a LinkedIn account for OROVA and uses it for manual outreach — profile copy, 4-week warm-up, limits, what LinkedIn is (and isn't) good for with residential trades
type: doc
created: 2026-11-29
status: active
---

# LinkedIn account build + manual outreach playbook (29 Nov 2026)

**Mark creates and runs the account himself, under his real name.** Claude can't create accounts or log in, and must not.
- **No automation tools** (Waalaxy, Expandi, PhantomBuster, Dux-Soup, browser extensions) and **no scraping**. LinkedIn's Help Center says it does not permit third-party software that scrapes or automates activity ([Prohibited software and extensions](https://www.linkedin.com/help/linkedin/answer/a1341387)). This is **unverified**: quoted by search results; the page itself wasn't opened. The `CLAUDE.md` never-list already bans it.
- Every message is typed by Mark, one at a time.

## Reality check first: who is on LinkedIn

- **Residential roofing, HVAC and plumbing owners look thinly active on LinkedIn** (**unverified, directional**).
  - Trade-marketing and prospecting vendors say LinkedIn works mainly for *commercial* roofing and B2B networking.
  - Owner-operated shops often have stale or absent profiles ([Origami](https://origami.chat/blog/how-to-find-roofing-hvac-construction-company-owners), [SmartService](https://www.smartservice.com/blog/plumbing-business-linkedin), [BuiltRight](https://builtrightdigital.com/linkedin-marketing-tips/)).
- **So LinkedIn is a supporting channel, not the main one.** Use it to:
  1. look credible when a contractor checks Mark out after a call or DM;
  2. reach the minority of trade owners who are active, plus larger shops' GMs and marketing managers;
  3. connect with **partners who talk to contractors daily**: supply-house and distributor reps, trade-association staff, CRM software reps (Jobber/Housecall Pro), insurance agents, contractor coaches.
- Measure it like every channel: booked calls ÷ effort (`orova-experiments` skill). If it books nothing after 8 weeks, cut it back to a credibility page.

## Week 0: profile (Mark, ~2 hours)

Every line must be true: no invented clients, results or "we've helped X".

**Final copy, 29–30 Nov.** Name all five trades, not only the test cells. Mark's correction: OROVA serves every residential trade (ADR-0024).

- **Photo:** a clear, friendly headshot (still missing on 30 Nov).
- **Banner:** `social/linkedin/orova_linkedin_banner_1584x396.png`, which reads "Fast follow-up for home-service contractors" with HVAC · Roofing · Plumbing · Electrical · Remodeling underneath.
- **Headline:** `Founder, OROVA · Fast follow-up for home-service contractors (HVAC, roofing, plumbing, electrical, remodeling)`
- **About:**
  > I started OROVA to fix a problem I kept seeing with home-service contractors: the ads work, but the leads come in while you're on a roof, under a house or in someone's basement, and by the time anyone calls back the homeowner has hired someone else.
  >
  > OROVA sets up Meta lead generation and fast, consent-based follow-up for HVAC, roofing, plumbing, electrical and remodeling contractors. Serious homeowners get a quick reply and a few qualifying questions, and the owner only calls the ones worth calling.
  >
  > We're new and working with a small first group of contractors, starting in Seattle and Portland. If that's you, message me. No pressure either way.
- **Experience:** OROVA, Founder, Self-employed, Remote, currently working.
  - **Highlights:**
    - what OROVA does (Meta lead ads, fast consent-based reply, qualifying questions, booked estimate visit);
    - "we're new, Seattle + Portland first";
    - no metrics.
  - **Skills:** Lead Generation, Facebook Advertising, Sales, Customer Service, Small Business Development.
- **Language versions:** keep only the **English** profile. On 30 Nov a second (English) version became primary with an auto-filled headline from an old job, while the OROVA copy sat on the Tagalog version. Fix by editing the English version, then delete the extra language.
- **Featured:** the one-page offer (once Mark has approved it) or a short explainer post. Not the demo number (ADR-0018).
- **Company page:** create an OROVA page with the same wording. LinkedIn may require a business-domain email to verify the page; OROVA has none yet (**unverified**, check when setting up).
- Settings: open profile viewing; custom URL `linkedin.com/in/[mark-name]`.

## Weeks 1–4: warm-up (manual, normal behaviour)

Vendor guides suggest 2–4 weeks and a few hundred real connections before outreach ([Grinfi](https://intercom.help/grinfi/en/articles/11384424-how-to-create-and-warm-up-new-linkedin-profiles-effectively), **vendor**). Invite limits are not published by LinkedIn. Vendors cite ~100/week for established accounts and lower for new ones ([Salesforge](https://www.salesforge.ai/blog/linkedin-connection-request-limit), [Linkednav](https://www.linkednav.com/blog/linkedin-weekly-invitation-limit-2026), **vendor, unverified**).

| Week | Do (all by hand) | Invites/week (self-imposed) |
|---|---|---|
| 1 | Finish the profile; connect with people Mark actually knows; follow RCAW, ORACCA, Women in Roofing, Jobber/Housecall Pro pages | ≤ 20 |
| 2 | 1 post (an observation from the competitor log or permit data, e.g. "Seattle issued 2,000+ furnace permits this fall": cite the source); comment thoughtfully on 3 trade posts/day | ≤ 30 |
| 3 | 1–2 posts; connect with local supply-house reps, association staff, Seattle/Portland trade owners who post | ≤ 40 |
| 4 | Continue; start conversations only with people who accepted and engage | ≤ 50 |

**Never:** buy connections, use engagement pods, run automation, or send a pitch in the invite note.

## Week 5+: manual outreach (needs Mark's campaign approval)

1. **Invite note (optional, <200 chars):** "Hi {first} — I work with roofing/HVAC shops in {metro} on following up Facebook leads. Saw {specific thing}. Happy to connect." No pitch, no link.
2. **After they accept:** wait for or start a normal conversation. One question about their business, not a pitch: "Are your Facebook leads mostly coming in while you're out on jobs?"
3. **Only if there's interest:** offer the presale page or a 15-minute call. One follow-up max, then stop.
4. **"Not interested" / no reply after one follow-up:** stop. Log the opt-out in Nova's suppression list (LinkedIn has no STOP keyword, so Mark records it).
5. **Log every conversation in Nova** (the events table) tagged by cell, not in a spreadsheet.

Phone numbers seen on LinkedIn profiles are **not** consent to an AI call. Manual calls only follow `03-consent-suppression-spec.md`.
