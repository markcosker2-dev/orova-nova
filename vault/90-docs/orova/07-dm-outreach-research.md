---
name: orova-dm-outreach-research
description: Research (29 Nov 2026) on manual Messenger/Instagram DM outreach to contractors — platform rules, limits, realistic reply rates, and OROVA's protocol
type: doc
created: 2026-11-29
status: active
---

# DM outreach: research and protocol (29 Nov 2026)

Labels:
- **Verified:** primary source read.
- **Unverified:** secondary or search summary.
- **Vendor:** a seller's own marketing.

All numbers here are planning assumptions until OROVA has its own.

## Platform rules that matter

| Finding | Label | What we do |
|---|---|---|
| Messenger limits how many messages you can send and how fast; accounts with warnings get limited further, possibly "five chats" ([Messenger Help](https://www.messenger.com/help/1425082951086094/)) | unverified (quoted in search) | Small daily volume, personal messages only |
| Business **Pages** can't cold-message people; they can only reply within 24h of the person's last message, unless a tag or opt-in applies ([arolead](https://arolead.com/blog/meta-business-messaging-policy-setup), [advertiserreview](https://advertiserreview.com/social-media/messenger/policies/)) | unverified | **Send from Mark's personal profile to the contractor's Page**, never from the OROVA Page |
| Instagram publishes **no** official daily DM cap for manual messages; vendor estimates run from 5–10/day for new accounts up to ~50–100+ for established ones ([breakreach](https://www.breakreach.com/guides/instagram-dm-limits)) | vendor | ≤10 new DMs/day on IG at first |
| Blocks seem triggered by *pattern* (identical text, bursts) more than count | vendor/anecdotal | Every message unique; spread over the day |
| Instagram messages max 1,000 characters | unverified | Ours are under 400 |

**No automation, ever:** no DM tools, no auto-send. Meta and the CLAUDE.md never-list both bar it.

## Realistic results

| Benchmark | Source | Label |
|---|---|---|
| Personalised cold IG DMs: ~10–15% reply; generic: ~3–7% | [chrysales](https://www.chrysales.com/post/instagram-outreach-b2b-lead-generation) | vendor |
| 63,286 DMs: pooled 15.7% reply, but the **median sender gets 2.9%**; results are concentrated in a few senders | [inflowave](https://inflowave.io/resources/instagram-cold-dm-benchmarks) | vendor |
| Local services/trades: ~6–12% reply, 2–5% booked per send | [instaoutreach](https://instaoutreach.com/blog/instagram-outreach-benchmarks-2026/) | vendor |
| Facebook DMs reply lower than IG, ~5–8% median | one vendor table | vendor |
| Contacting within ~48h of a public signal (new job post, review, permit) beats pure cold outreach by several times | [BGW Substack](https://invokerbots.substack.com/p/stop-cold-dming-start-reading-signals) | unverified opinion |

**Planning assumption:** ~5% reply and ~1–2% booked call per message.
- One booked call needs about **50–100 messages**, i.e. 10/day for 1–2 weeks.
- Judge after 100 sends, not 10.

## OROVA's protocol

1. **Warm up before DMing** (the biggest lever available):
   - follow their page;
   - like or comment on 1–2 recent posts with something genuine (e.g. "clean install on that heat pump");
   - DM 1–3 days later.

   Then the DM isn't cold.
2. **Signal first:** prioritise shops with a fresh signal: recent permits (Seattle data), a new ad (Ad Library, checked by hand) or a new post.
3. **Message:** one real detail + one question + "— Mark, OROVA". No link, price, demo number or claims ([[presale-offer-2026-11-29]] only after they show interest).
4. **Volume:** start at 5/day per platform, rising to 10/day by week 2 if no warnings. Never paste the same text twice.
5. **Follow-up:** one gentle nudge after 4–5 days. Then stop for good.
6. **Opt-out:** "no", "not interested" or "stop" → one polite reply, then Nova's suppression list. Never message again.
7. **Track every send** in Nova (Research Hold → contacted) with channel, date, reply (Y/N), booked (Y/N). Claude computes reply rate and cost per booked call weekly (`orova-experiments` skill).

## What could make this fail (watch for it)

- **Account warnings or limits:** stop for a week, cut volume and vary the text more.
- **Under 2% replies after 100 sends:** the message or the targeting is wrong. Rework the opener first, then the segment.
- **Wrong page messaged** (similar business names): always match the town and licence name before sending.
