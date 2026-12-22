---
name: marketing-intel-sources
description: Source inventory and accessibility status for Mark's 31 marketing and AI video sources (22 Dec 2026)
type: doc
created: 2026-12-22
status: active
---

# Source inventory and accessibility (Phase 2)

Live status per source is in [[register]] (generated from `register.json`).
This page explains what was checked and what is needed.

## What was checked, 22 Dec 2026 (UTC)

| Path | Result | Evidence |
|---|---|---|
| Pipeline `fetch` (youtube-transcript-api 1.2.6) from the cloud container | **Blocked**: proxy refuses `www.youtube.com` | `ProxyError` recorded on V01 in the register |
| Direct HTTPS to `www.youtube.com` | 403 from the agent proxy (host not allowed) | curl, 02:14 UTC |
| WebFetch of the watch page | Host does not resolve in this session | same block |
| Web search by video ID | No result names the video | search for V01's ID returned unrelated pages |
| vidIQ transcript tool | Works in principle, but 5 credits per video and the balance is 4 (resets 4 Jan 2027). Paid top-up is out under the $0 rule | balance check, 02:16 UTC |
| Instagram reel A01 | `instagram.com` is not on the allowlist (also recorded 16 Dec) | project memory |

**So nothing has been watched or analysed yet.** No titles, channels or
durations are claimed. Every source is "unverified" in the register.

## Update 22 Dec 02:24 UTC: cloud route tried and closed

`www.youtube.com` was allowed on the environment card. YouTube then answers
every cloud request with a redirect to its `google.com/sorry` anti-bot
(CAPTCHA) page. That is an access control, so it is **not** worked around.
The cloud route is closed; option 2 below is the one left.

## Two free ways to unblock (as first planned)

1. **Allow `www.youtube.com` in this cloud environment.** The pipeline then
   runs `fetch` for all 30 YouTube sources in one go. Risk: YouTube sometimes
   blocks caption requests from cloud IP ranges; if that happens, the error is
   recorded per video and option 2 covers the rest.
2. **Link Mark's computer to the thread.** The desktop browser pane opens each
   video, clicks "Show transcript" and copies the timestamped text, which the
   pipeline's `ingest` command accepts as-is (the method that worked on 18 Dec).
   Slower: about one video per minute plus Mark's machine being on.

Instagram reel A01: needs Mark to paste its caption text or upload a screen
recording (Instagram's terms rule out scraping it; browsing it by hand is fine).

## Inventory

| ID | Group | Link | Notes |
|---|---|---|---|
| V01-V24 | Marketing education (24 videos) | see register | Brief calls these the core; categories A-G |
| A01 | Additional | instagram.com/reel/Der2siqRwef | Instagram reel |
| A02-A07 | Additional (6 YouTube) | see register | Brief says these may be Claude, agents, context engineering |

## Relevance screen for the additional sources (A01-A07)

The brief asks for each additional source's relevance to be judged. That
can't be done honestly from a URL. Once a transcript is in, each one is scored
on: does it teach something OROVA would build or change (skill design,
evaluation, memory, orchestration, cost), does official documentation confirm
it, and is it already covered in [[CLAUDE-DEV-RESEARCH]]. A source that only
repeats official docs is logged as "confirms" and not extracted in depth.
