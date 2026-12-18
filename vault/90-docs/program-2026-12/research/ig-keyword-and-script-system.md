---
name: ig-keyword-and-script-system
description: Free Instagram search-keyword method + the 4 tutorial methods applied to OROVA reels (18 Dec 2026)
type: doc
created: 2026-12-18
status: active
---

# OROVA Instagram: keywords + the 4-video script system (18 Dec 2026)

## 1. Why keywords, not hashtags
- Instagram now caps hashtags at 5 per post or reel (Mosseri, rolled out Dec 2025 / Jan 2026). Mosseri's line: hashtags help search a little, they don't add reach.
- Search now matches **caption text** (first ~125 characters show before "more"), **on-screen text**, **spoken words** (auto captions), the **account name field** and alt text. (Secondary sources; Instagram hasn't published exact weights.)
- So every reel carries ONE target phrase in 4 places: the spoken first line, the frame-1 on-screen text, caption line 1, and alt text. Plus 3 to 5 exact-match hashtags, no more.

## 2. The free way to find the phrases (no login, no scraping, $0)
1. **Autocomplete, YouTube + Google.** Open `suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=<seed>` in a normal browser. It returns what people actually type after the seed. YouTube search is the closest public proxy for short-video search; Instagram's own suggestions need a login.
   - Seeds to rotate: `<niche> marketing`, `<niche> leads`, `<niche> business`, `how to get more <job>`, `is <platform> worth it`, `<platform> vs`.
2. **Competitor comments.** Open the top public YouTube video for a phrase and read the comments. Contractors type their pain in their own words (example: "shared leads... you are already in a race"). That is both a keyword and a hook.
3. **Transcripts of winners.** On any public YouTube video or Short (Shorts: swap `/shorts/` for `/watch?v=`), use "Show transcript" in the description. Copy the hook line word for word into the swipe file.
4. **Your own Instagram search, once a week, by hand.** Type the seed in IG search and note the suggestions. Mark does this himself; no automation on Meta.
5. **Check:** a phrase goes on the list only if it shows up in at least 2 of the 4 sources.

## 3. Phrases found today (YouTube autocomplete, 18 Dec, US English)
| Niche | Phrases people type |
| --- | --- |
| All | contractor marketing, contractor marketing ideas, general contractor leads, contractor lead generation, how to get more construction jobs, how to get more construction leads, marketing a construction business, home improvement marketing, facebook ads for contractors |
| Remodelers | remodeling business, remodeling business advice, kitchen remodeling business, bathroom remodeling business, marketing for remodeling business, scaling a remodeling business |
| Builders | custom home builder business, custom home builder podcast, custom home building tips, home builder marketing |
| Pool | pool builder marketing, pool business marketing, pool business podcast, pool builders (big general term) |
| HVAC | hvac business owner, hvac business growth, hvac business tips, hvac business marketing, hvac marketing, hvac leads generation |
| Lead sites | angi leads review, angi leads vs thumbtack, how angi leads work, is angi leads worth it |

Read: owners search **"business"** and **"marketing"** more than "leads". "Angi leads review / vs thumbtack" is a live pain point for every niche: good debate material.
Voiceover rule still holds: the voice never says "lead"; on-screen text and captions can.

## 4. What the 4 videos + oleg.ae teach (and what we take)
| Source | Method | OROVA version |
| --- | --- | --- |
| 100x Engineers (Claude Projects, 166K views) | Claude Project fed with hundreds of past scripts + custom instructions: line 1 = hook, body, last line = fixed CTA. AI writes 70-90%, human adds the insight. | Our "reel brain" config (repo `social/reel-brain/`): fixed hook/body/CTA shape, fixed follow line, Mark adds the one real insight. |
| Aftab Khan (Hindi, 379K views) | Idea before script. Find the **research gap** (what top creators did NOT say). Collect 50-100 winning short scripts from 2-5 creators, **structure** each into hook / build-up / content / re-hook / CTA before feeding the AI. Order: 25 ideas -> pick -> outline -> fact-check -> script in tone -> critique with a second model -> put the fixes back into the instructions. | Swipe file gets structured, not raw. Every script names its gap. Second-model critique = our humanizer + 5-still QA, and fixes go back into the config. |
| Chase AI (Claude video editing, 124K views) | Don't ask for the finished video in one go. Rough cut -> storyboard stills per beat -> approve -> render each beat as its own clip -> fresh checker agent -> sound from a curated library -> final render. Save each approved look as a template. **Trial reels:** recolour or swap the hook (3 spoken hooks, same body) so one edit becomes 3-5 Trial Reels; keep the winner after 48h. | We already do stills-before-render. New: per-beat clips, and **3 hook variants per reel posted as Trial Reels** (non-followers only), then keep the winner. |
| Oleg Melnikov + oleg.ae/claude-tiktok (22K views) | Track creators in one niche, pull last 20 videos, keep top 3 from the **last 30 days**, analyse hook word for word / what holds at second 5 / CTA and where it sits / beat structure. Generate: "take the mechanism, not the topic", **3 scripts per idea**, with b-roll direction. Add brand facts, what you CAN film, comment gaps, own past results. | Our analysis + generation configs copy this. Constraint list: faceless, no filming, stock + labelled mockups. Mid-size creators over giant ones. |

**Not adopted:** Oleg's app scrapes TikTok/Instagram through Apify and needs paid Anthropic API credit. Scraping Meta or TikTok breaks their terms (CLAUDE.md "Never" list) and costs money, so we keep the same pipeline by hand and free: public YouTube Shorts pages + transcript panel + Claude. Ask Mark before any paid tool.

## 5. The weekly loop (free)
1. Mon research check-in (existing trigger): 3-5 mid-size channels per niche, last 30 days, outlier = views / channel median.
2. Pull transcripts of the top 3, structure them (hook / build-up / content / re-hook / CTA), note the mechanism and the gap.
3. Keyword pass: pick 1 phrase per reel from section 3 (refresh monthly).
4. Generate 3 scripts per idea (reel-brain config). Mark picks one.
5. Storyboard 5 stills -> render -> 3 hook variants as Trial Reels -> keep the winner.
6. ~1.5 days after posting: Metricool numbers (skip rate, avg watch, sends, saves) -> one change for the next reel, written back into the config.
