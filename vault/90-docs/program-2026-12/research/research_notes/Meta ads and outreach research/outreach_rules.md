---
name: outreach-rules-research-notes
description: Sourced research notes on platform limits and US/Washington law for manual one-by-one B2B cold outreach to contractors (IG, FB Messenger, LinkedIn, email, texting/calls)
type: doc
created: 2026-12-03
status: active
---

# Platform rules, limits and US law for manual B2B cold outreach to US contractors (2025–2026)

> Research notes, gathered 2026-12-03. Not legal advice. Items marked **estimate** come from
> practitioner/vendor blogs, not the platform. Items marked **unverified** were not confirmed
> against a primary source in this pass. Points marked **lawyer needed** should be checked by
> counsel before OROVA relies on them.

## 1. Instagram and Facebook: DM limits, spam triggers, warm-up, profile vs Page, Meta policy

### Takeaway
Meta publishes **no** numeric daily DM cap for personal or business Instagram/Facebook accounts; every "X DMs per day" figure is a practitioner estimate, and they range widely (5/day for a new account up to 50–100/day for an established one). Officially, Meta's Spam standard bans acting "at very high frequencies" and lets Meta restrict accounts at *lower* frequencies when messages are repetitive, and the Messenger Platform / IG Messaging API only lets a business Page message someone after that person acts first (24-hour standard window), so Page-based cold first-touch is not a supported path.

### Cited Findings
**Official Meta statements**
- Meta's Community Standards (Spam) prohibit "Posting, sharing, engaging with content or creating accounts, Groups, Pages, Events or other assets, either manually or automatically, at very high frequencies," and state: "We may place restrictions on accounts that are acting at lower frequencies when other indicators of Spam (e.g., posting repetitive content) or signals of inauthenticity are present." No numeric threshold is given. Change log shows last dated revision Jun 27, 2024 — [Meta Transparency Center, Spam](https://transparency.meta.com/policies/community-standards/spam/)
- The same Spam standard bans misleading links, cloaking, deceptive redirects and landing-page/domain impersonation — [Meta Transparency Center, Spam](https://transparency.meta.com/policies/community-standards/spam/)
- Messenger Platform and IG Messaging API policy (page dated "Updated: Sep 28, 2026"): "Businesses have the duration of the standard messaging window to respond to a user... For most user actions, it lasts 24 hours." When the user's first message follows a Click-to-Messenger or Click-to-Direct ad, "the window may last up to 7 days." Messages inside the window "may contain promotional content." — [Meta for Developers, Messenger Platform and IG Messaging API policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)
- Actions that open the window are all user-initiated: user messages the Page, clicks a CTA like Get Started, clicks a CTM/CTD ad and messages, starts a conversation via a plugin, clicks an m.me/ig.me link with a ref on an existing thread, or reacts to a message — [Meta for Developers, policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)
- Message tags allow "important and personally relevant 1:1 updates... outside the standard messaging window, for a set of approved use cases"; "Use of tags outside of approved use cases may result in restrictions." A Human Agent tag allows manual replies within a separate 7-day period — [Meta for Developers, policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)
- Sponsored Messages (paid) "allow businesses to reengage with people who have an open conversation with their Page" — i.e. not a cold-contact tool; not available on IG — [Meta for Developers, policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)
- Private replies: a Page may send a single message in reply to a user's post comment or visitor post, within 7 days of that action — [Meta for Developers, policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)
- Where required by law (Meta flags California and Germany), automated chat must disclose it is automated at the start of a conversation, after a lapse, or when moving from human to automated — [Meta for Developers, policy](https://developers.facebook.com/docs/messenger-platform/policy/policy-overview)

**Practitioner estimates (not Meta numbers)**
- "There is no official Instagram DM limit that says every account can safely send 50, 100, or 200 messages per day. Instagram does not publish..." — [Dealism, 2026](https://dealism.ai/blog/instagram-dm-limits)
- "There is no official DMs-per-day cap." — [LinkedIn Pulse article, T. Kapil, 2026](https://www.linkedin.com/pulse/instagram-dm-limits-2026-whats-real-myth-tushar-kapil-xkkoc)
- Estimate: new account at most **5 cold DMs/day**, ramping over ~12 days to a plateau of **30/day** for an aged account; new accounts (<14 days) ~35 cold DMs/week — [Sumora, 2026](https://trysumora.com/guides/instagram-dm-limits)
- Estimate: start a new account at **10 DMs/day**, add 5 every two days; "Starting at 50 DMs per day on a new account is one of the fastest ways to get restricted." — [Wave, 2026](https://www.usewave.co/blog/instagram-dm-limits/)
- Estimate: "roughly 50-100 DMs per day to people who don't follow you" for established accounts, "brand-new accounts far lower" — [Carly, 2026](https://www.usecarly.com/blog/instagram-dm-limit/)
- Anecdotal (Quora users, undated): estimates from 20–50/day for new accounts to 50–150/day; one user reports identical-content messages stop sending after ~45 recipients within about an hour — [Quora thread](https://www.quora.com/How-many-DMs-can-I-send-per-day-on-Instagram?no_redirect=1). Low-quality source; useful only as a signal that **duplicate content** is a trigger.
- Users report a "You have reached the message request limit" restriction on Instagram (Reddit thread; content not read in full) — [Reddit r/Instagram](https://www.reddit.com/r/Instagram/comments/1xnvkrg/you_have_reached_the_message_request_limit/)

### Inferences
- A Facebook **Page** cannot cold-open a Messenger conversation through Meta's sanctioned tools: every window-opening event in the policy is a user action. Cold first-touch on Facebook therefore means a personal profile message (lands in Message Requests) or engaging so the prospect messages first. (Inference from the policy's list; Meta does not phrase it as "Pages may not initiate.")
- On Instagram, the same 24-hour rule governs the IG Messaging API, so any automated/API tool can only reply, not cold-open. Manual DMs from the app are not governed by the API policy but are governed by the Spam standard.
- Because Meta's own trigger language is "very high frequencies" plus "repetitive content" and "signals of inauthenticity," the safest manual pattern is: low daily volume on a new/low-follower account (single digits to low teens per day in week 1, per the more conservative estimates), every message individually written, no identical text across recipients, no link in the first message, and a real, filled-out profile. The 5→30/day ramp is a reasonable conservative ceiling but remains an estimate.
- Contractors' Message Requests folders are often unread; reply rates, not platform caps, will likely be the binding constraint at a solo founder's volume.

### Gaps
- No official Instagram/Facebook Help Center page stating a numeric DM or message-request limit was found; Meta appears not to publish one.
- Did not retrieve Instagram Community Guidelines or Meta Terms of Use text on automation/third-party tools directly (Instagram Terms historically prohibit unauthorized automated access — **unverified** in this pass).
- No reliable source on how follower count, account age or verification precisely change thresholds; all such claims are estimates.
- "Action blocked" duration and escalation ladder (temporary block → messaging restriction → disable) not documented officially in sources found.

## 2. LinkedIn: connection limits, notes, InMail vs messages, automation

### Takeaway
LinkedIn's Help Center publishes the **note** limits (free accounts: personalized note on only ~3–5 invitations per month, 200 characters) but **no weekly invitation number**; the widely quoted ~100 invitations/week comes from automation vendors. The User Agreement (s. 8.2) bans bots or automated methods to send messages or add contacts, so outreach must be manual.

### Cited Findings
- "Basic and free LinkedIn members can include a personalized message to five connection requests per month. LinkedIn Premium members can send unlimited..." — [LinkedIn Help, Invitation limit reached (a550555)](https://www.linkedin.com/help/linkedin/answer/a550555)
- "Members with basic (free) accounts can send up to five personalized invitations to connect with a character limit of 200." — [LinkedIn Help, InMail vs personalized invitations (a6239760)](https://www.linkedin.com/help/linkedin/answer/a6239760)
- LinkedIn's own pages conflict: page a563153 says **three** personalized invitations per month, a550555 says **five**; 300 characters for Premium appears only on a6239760; "No figure published anywhere in LinkedIn's help center" for the weekly invitation limit — [OutreachBloom comparison, 2026](https://outreachbloom.com/linkedin-connection-request)
- Estimate: weekly cap "about 100 invitations per rolling seven-day window"; same for free, Premium and Sales Navigator; free accounts 3–5 notes/month at 200 chars, paid unlimited at 300 chars — [lemlist](https://www.lemlist.com/blog/linkedin-connection-limit); also [Valley AI, 2026](https://www.joinvalley.co/blog/linkedin-invitation-limit-in-2026-weekly-limits-more) (~100/week; 30,000 first-degree connection ceiling)
- Conflicting estimate: Premium "may have a higher limit of 150–200 per week" — [Botdog](https://www.botdog.co/blog-posts/linkedin-premium-connection-request-limit) (automation vendor; treat with caution)
- User Agreement s. 8.2 prohibits using "bots or other automated methods to access the Services, add or download contacts, send or redirect messages" — quoted by [GetFuzzy, 2026](https://getfuzzy.ai/blog/does-linkedin-allow-automation) and [PSHarish](https://psharish.com/blog/linkedin-outreach-without-automation-risk); same wording in LinkedIn's own [InCareer User Agreement](https://www.linkedin.com/legal/l/incareer-user-agreement). (Primary LinkedIn User Agreement page could not be fetched in this pass.)
- InMail vs invitations: LinkedIn's help article a6239760 treats InMail (paid, message to non-connections) and personalized invitations as distinct products — [LinkedIn Help a6239760](https://www.linkedin.com/help/linkedin/answer/a6239760)

### Inferences
- For a free account, plan on a blank (no-note) invitation for most prospects, saving the 3–5 monthly notes for the highest-fit contractors, and send the real message after they accept (1st-degree messages are free).
- Staying well below ~100 invitations/week (e.g. 15–20 per working day max, fewer at first) gives margin; this is an estimate-based buffer, not a LinkedIn number.
- Small trade contractors are often thinly active on LinkedIn; it is likely a secondary channel for this ICP (no source measured this).

### Gaps
- InMail credit counts per Premium tier and InMail response-credit rules not retrieved.
- LinkedIn's weekly invitation limit and how "pending invitations" or "I don't know this person" responses affect it are undocumented officially.
- Primary text of the LinkedIn User Agreement s. 8.2 not fetched directly (page blocked the scraper); quotes come via secondary sources.

## 3. Cold email (comparison only): CAN-SPAM, Google/Yahoo/Microsoft sender rules, deliverability

### Takeaway
CAN-SPAM applies fully to B2B email: accurate headers, non-deceptive subject, ad disclosure, valid postal address, a working opt-out honored within 10 business days, penalties up to $53,088 per email. Gmail's rules apply to **all** senders since Feb 1, 2024 (SPF or DKIM, spam rate under 0.3%, ideally under 0.1%); stricter bulk rules (SPF+DKIM+DMARC, one-click unsubscribe) start at 5,000+/day, which a manual solo sender won't hit.

### Cited Findings
- CAN-SPAM covers "any electronic mail message the primary purpose of which is the commercial advertisement or promotion of a commercial product or service"; "The law makes no exception for business-to-business email." — [FTC CAN-SPAM Compliance Guide (Aug 2023, edited Jan 2024; page modified Jul 2025)](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- Requirements: no false/misleading header info; no deceptive subject lines; identify the message as an ad ("a lot of leeway in how to do this"); include a valid physical postal address (street address, registered USPS PO box, or registered private mailbox at a CMRA); clear opt-out method; opt-out mechanism must work for at least 30 days after sending; honor opt-outs within 10 business days; no fee or extra info required to opt out; can't sell/transfer opted-out addresses — [FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- Penalty: "up to $53,088" per violating email (inflation-adjusted Jan 2024; may have been adjusted again since — **unverified** for 2025/2026 figure) — [FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- Harvesting addresses or generating them by dictionary attack is an aggravated violation — [FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- Gmail, "Starting February 1, 2024, all email senders who send email to Gmail accounts must": set up SPF or DKIM; valid forward and reverse DNS; TLS; "Keep spam rates reported in Postmaster Tools below 0.3%"; RFC 5322 formatting; don't impersonate Gmail From headers — [Google, Email sender guidelines](https://support.google.com/a/answer/81126)
- Google guidance: keep spam rate "below 0.10% and avoid ever reaching a spam rate of 0.30% or higher" — [Google](https://support.google.com/a/answer/81126)
- Senders of 5,000+/day to Gmail: SPF, DKIM **and** DMARC; From domain aligned with SPF or DKIM; marketing messages must support one-click unsubscribe plus a visible unsubscribe link — [Google](https://support.google.com/a/answer/81126)
- Microsoft: from May 5, 2025, Outlook.com/Hotmail/Live routes non-compliant mail from domains sending 5,000+/day to Junk; requires SPF, DKIM, DMARC — [Microsoft Tech Community](https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730); Microsoft does not require RFC 8058 one-click unsubscribe — [Mailgun](https://www.mailgun.com/blog/deliverability/microsoft-sender-requirements/)
- Yahoo: "Honor unsubscribes within 2 days" (bulk senders) — quoted by [Theory Road, 2026](https://www.theoryroad.com/insights/gmail-yahoo-bulk-sender-requirements) (secondary; Yahoo's own page not fetched)

### Inferences
- Even at 10–30 manual emails/day, OROVA should send from its own authenticated domain (SPF+DKIM, DMARC p=none at minimum), include sender identity (OROVA + Mark), a postal address, and a plain "reply 'no' and I won't email again" opt-out honored immediately — this satisfies CAN-SPAM and matches the repo's existing hard rule on sender identity and opt-out.
- Practical "human" deliverability basics consistent with the above: plain text, no attachments, at most one link (or none) in the first touch, no URL shorteners (Meta's and mailbox providers' link-deception concerns), accurate subject lines.

### Gaps
- Whether Google moved from soft to hard enforcement (rejections) for non-compliant senders in Nov 2025 was not confirmed from a primary source in this pass (**unverified**).
- Yahoo's primary sender-requirements page not fetched.
- Current (2025/2026) inflation-adjusted CAN-SPAM penalty not confirmed.

## 4. TCPA and state laws for texting/calling business owners; Washington CEMA

### Takeaway
There is **no blanket B2B exemption**: the TCPA autodialer/prerecorded-voice rules cover every cell phone, and in the Ninth Circuit (which includes Washington) a contractor's mixed-use cell on the Do-Not-Call Registry is **presumed residential** (*Chennette v. Porch.com*, 2022 — a case brought by home-improvement contractors). Washington's own law (RCW 19.190.060–.070) bans commercial text messages to Washington cell numbers unless the recipient "clearly and affirmatively consented in advance," with no B2B carve-out. Net: **do not cold-text Seattle contractors**; cold calling carries DNC risk and needs a lawyer's review.

### Cited Findings
**Federal TCPA**
- *Facebook v. Duguid* (2021): an "automatic telephone dialing system" must use "a random or sequential number generator"; equipment that doesn't is not an autodialer — [Justia, 592 U.S. (2021)](https://supreme.justia.com/cases/federal/us/592/19-511/)
- "There is no blanket B2B exemption. Calling or texting a business contact's cell phone with an autodialer or prerecorded voice can require prior express consent, and marketing messages require prior express written consent." — [Crono](https://www.crono.one/academy/tcpa-compliance-sales/) (vendor; consistent with law-firm sources below)
- National DNC Registry protects residential subscribers; FTC's Telemarketing Sales Rule exempts most calls to businesses, "but the TCPA's autodialer rule for cell phones has no B2B exception" — [JustCall](https://justcall.io/blog/state-mini-tcpa-laws.html)
- *Chennette v. Porch.com*, 50 F.4th 1217 (9th Cir. 2022): plaintiffs were home-improvement contractors texted by lead-gen companies; court held "a presumptively residential cell phone can be residential even when used for both personal and business purposes" — [Rosenberger Law](https://www.rosenberger.law/blog/tcpa-business-phone-numbers/); defendant bears burden to prove business use — [MS Law Group](https://mslawgroup.com/ninth-circuits-do-not-call-decision-effects-b2b-callers/)
- DNC claim exposure: up to $500 per violation, up to $1,500 if willful/knowing; requires more than one call in 12 months by or on behalf of the same entity — [Rosenberger Law](https://www.rosenberger.law/blog/tcpa-business-phone-numbers/)
- Post-*Loper Bright*/*McLaughlin Chiropractic v. McKesson* (2025), courts give FCC interpretations "appropriate respect" but not binding deference; some district courts (e.g. *Lowrey*, Oct 2025 per source) have held a cell phone is not a "residential" line — creating a split — [Rosenberger Law](https://www.rosenberger.law/blog/tcpa-business-phone-numbers/); [BlueReacher](https://bluereacher.com/blog/cell-phone-residential-subscriber-dnc-rulings). *Chennette* remains binding in the Ninth Circuit.

**State mini-TCPAs**
- Oklahoma Telephone Solicitation Act (eff. Nov 1, 2022, 15 O.S. §§ 775C.1–775C.6): prior express written consent for automated selection **or** dialing, or recorded messages; calls only 8 a.m.–8 p.m.; max 3 calls/24 h on the same subject; $500 or actual damages, up to treble if willful — [EnzoDialer 2026 tracker](https://enzodialer.com/resources/compliance/state-mini-tcpa-laws); Oklahoma copied Florida's original text and "has no consumer-goods limit, so B2B sales calls are covered unless they fit a narrow exemption" — [JustCall](https://justcall.io/blog/state-mini-tcpa-laws.html)
- Florida FTSA: amended 2021 to cover automated texts; 2023 amendment narrowed the autodialer definition to a system that both selects **and** dials — [Womble Bond Dickinson](https://www.womblebonddickinson.com/us/insights/tcpa-defense-force/102ndjf/mini-tcpa-updates); [Ready](https://tryready.com/blog/mini-tcpa-state-texting-laws)
- Another newer mini-TCPA (state not named in excerpt) has a B2B exemption for sellers operating 3+ years under the same name, but it excuses only the consent rule; 8 p.m.–8 a.m. ban and three-call cap still apply — [JustCall](https://justcall.io/blog/state-mini-tcpa-laws.html) (**unverified** which state)

**Washington**
- RCW 19.190.060(1): "No person conducting business in the state may initiate or assist in the transmission of an electronic commercial text message to a telephone number assigned to a Washington resident for cellular telephone or pager service"; violation is a per se Consumer Protection Act violation — [RCW 19.190 (WA Legislature)](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true)
- RCW 19.190.070(1)(b): allowed only if "the subscriber has clearly and affirmatively consented in advance to receive these text messages" — [RCW 19.190](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true)
- "Commercial electronic text message" = a text "sent to promote real property, goods, or services for sale or lease"; "Person" includes corporations and LLCs — [RCW 19.190.010](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true). No business-recipient exception appears in the chapter.
- RCW 19.190.020: no commercial email from Washington or to a known Washington resident that misrepresents origin/transmission path or uses a subject line the sender knows (or should know from objective circumstances) is false or misleading; knowledge standard added by 2026 c 135 — [RCW 19.190](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true)
- RCW 19.190.040 (as amended 2026 c 135): recipient damages "$100, or actual damages, whichever is greater"; interactive computer service $1,000 — [RCW 19.190](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true). The amendment cut statutory damages from $500 to $100 per email and applies to causes of action commenced on or after **June 11, 2026** — [McDermott Will & Schulte, Jul 14, 2026](https://www.mcdermottlaw.com/insights/washingtons-cema-amendment-is-live/)
- Background: *Brown v. Old Navy* (Wash. Apr 2025) held CEMA reaches any false or misleading subject-line information, including false urgency ("sale ends today" when extended), which drove a wave of class actions; plaintiffs still pair CEMA with CPA claims seeking fees and treble damages — [McDermott](https://www.mcdermottlaw.com/insights/washingtons-cema-amendment-is-live/); [Brown v. Old Navy opinion](https://www.courts.wa.gov/opinions/pdf/1025921.pdf); [Arnold & Porter, Jun 2026](https://www.arnoldporter.com/en/perspectives/advisories/2026/06/washington-states-cema-amendment-a-speedbump-not-a-roadblock)

### Inferences
- Texting: cold commercial texts to Seattle contractors' cells are prohibited under RCW 19.190.060 regardless of whether a human types each text (the WA statute has no autodialer element) — only send texts to people who clearly opted in first (e.g. they asked "text me"). **Lawyer needed** to confirm no B2B reading exists.
- Calls: manual, human-dialed calls avoid the TCPA autodialer/prerecorded rules (post-*Duguid*), but DNC exposure remains for registered mixed-use contractor cells in the Ninth Circuit; any AI-voice (Retell) outbound call to a cell is a prerecorded/artificial-voice call and needs prior express (written, for marketing) consent. **Lawyer needed** before any outbound calling program; consistent with the repo's existing `CALLS_AUTOPILOT=0` stance.
- Email to Washington contractors: subject lines must be literally accurate (no false urgency, no "Re:" on a first touch, no fake personal claims) given *Brown* and the $100/email CPA-backed exposure.
- Instagram/LinkedIn DMs are not "electronic mail" or "text messages" under RCW 19.190 definitions on their face (a DM isn't sent to an email address or a cellular number via SMS). **Unverified**; no case law found either way.

### Gaps
- Washington's telephone solicitation statute (RCW 80.36.390: hours, identification, do-not-call-back) was not researched in this pass.
- Did not verify whether Washington's 2025–2026 legislature passed any new mini-TCPA beyond the CEMA amendment.
- FCC 2023–2025 rule changes (texts under DNC rules, revocation-of-consent rule effective 2025, one-to-one consent rule vacated) not confirmed from primary sources here (**unverified**).
- Florida's current FTSA damages, hours and any cure-period provision not confirmed.

## 5. Message content that avoids spam filters and reads human

### Takeaway
Primary sources speak only indirectly to content: Meta penalises repetitive content and deceptive links; Google penalises high spam-complaint rates; CAN-SPAM/CEMA punish misleading headers and subject lines. The practical rules that follow are: short, individually written messages, no links or attachments in the first touch, accurate subject/opening, clear identity and an easy opt-out.

### Cited Findings
- Meta may restrict lower-frequency accounts "when other indicators of Spam (e.g., posting repetitive content) or signals of inauthenticity are present" — [Meta Spam standard](https://transparency.meta.com/policies/community-standards/spam/)
- Meta bans misleading links, deceptive redirects and domain impersonation — [Meta Spam standard](https://transparency.meta.com/policies/community-standards/spam/)
- Anecdote: sending the same content to many recipients stops delivery after ~45 people in about an hour — [Quora](https://www.quora.com/How-many-DMs-can-I-send-per-day-on-Instagram?no_redirect=1) (low-quality)
- Gmail: keep user-reported spam rate below 0.1%, never 0.3% — [Google](https://support.google.com/a/answer/81126)
- Subject lines must accurately reflect content (CAN-SPAM) — [FTC](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business); and must not contain false or misleading information (WA CEMA) — [RCW 19.190.020](https://app.leg.wa.gov/RCW/default.aspx?cite=19.190&full=true)
- LinkedIn free-account notes are capped at 200 characters — [LinkedIn Help a6239760](https://www.linkedin.com/help/linkedin/answer/a6239760)

### Inferences
- First-touch DM: 2–4 sentences, one specific observation about the contractor's business, one low-friction question, no link, no attachment, no phone number pasted repeatedly across messages (identical strings across many recipients look like the "repetitive content" signal).
- Avoid templated identical copy across recipients; vary structure, not just the name.
- Put links/demo details only after the prospect replies (also inside Meta's 24-hour window if moving to a Page).
- Every message carries sender identity (OROVA + Mark) and a plain opt-out line ("Not interested? Just say so and I won't message again"), and opt-outs are logged and honored — consistent with CAN-SPAM norms and the repo's hard rules.

### Gaps
- No primary-source study of reply rates by DM length, link presence or attachment for B2B contractor outreach was found; the content guidance above is inference from policy text, not measured outcomes.
