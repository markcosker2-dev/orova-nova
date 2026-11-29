---
name: trial-reels
description: Re-run proven short-form videos as Instagram Trial Reels, or cross-post them to a fresh page, by making lightly edited variants (speed, top-anchored zoom, colour, a new hook or title overlay) that keep the original voice. Use when asked to "make a trial reel", "make a variant of this video", "repost this to my new page", or to plan and render a week of trials.
---

# Trial reels

Instagram can flag a straight re-upload as "something you've shared before," which tends to cap its reach.
In our runs, a copy that is a little different (a few % faster, zoomed, re-graded, with a new hook) posted
and got distributed as new. No guarantee: Instagram doesn't publish how it detects duplicates. This skill
makes those copies and runs them on a weekly loop.

Two uses:
1. **Trial Reels**: Instagram shows a trial only to non-followers. Re-run your best videos as trials and
   share the ones that take off to your followers.
2. **A fresh page**: post the same videos on a new account with less risk of the duplicate flag, e.g. to test
   whether a new page reaches a new audience better than an existing one.

## Setup
- `ffmpeg`, `python3` with Pillow 10.1+ (`pip install -U pillow`), and `yt-dlp` if you pass URLs.
- Optional voice check: whisper.cpp (`brew install whisper-cpp`) plus a model such as `ggml-small.en.bin`;
  set `WHISPER_MODEL=/path/to/model`.

## Steps
1. **Pick clips by views.** Your past views predict how a re-run does. Start with your top ~25.
2. **Write the hook** for each: 4–9 words, **≤30 characters** (longer gets shrunk to fit and is hard to read), in the
   creator's voice, teasing the twist. Read the transcript first.
3. **Render** (scripts live in this skill's folder, e.g. `~/.claude/skills/trial-reels/scripts/`): `scripts/make_variant.sh <file or URL> <variant 1-10> "<hook>" ["<new title line1|line2>"]`.
   Each variant number is a different preset, so week 2 of the same video = the next number + a new hook.
   For a batch, put rows in a TSV (`source, variant, hook or -, [title]`) and run `scripts/build_batch.sh plan.tsv`.
   If it prints **STOP**, the voice is missing: don't post that one.
4. **Look before posting.** Open `-sheet.jpg`: no overlay covers the face or mouth, the old title doesn't
   peek out under a new title box, captions stay readable. If the hook covers a burned-in title, re-run with
   `HOOK_Y=0.30`. Read the transcript: it starts with the first word and ends with the last.
5. **Post.**
   - Trial Reels: the Instagram phone app, or a scheduler that supports trials (Buffer: New Post → Reel →
     Trial Reel → Manual). Meta Business Suite and instagram.com have no trial option.
   - Fresh page: post it as a normal reel.
   - Spread posts through the day and keep them away from your regular posts.
6. **Read results at ~24h and loop weekly.**
   - A trial that goes big (pick your own bar; 20K views worked for us) gets re-run every week with the next
     variant + a new hook, for as long as it keeps working. Share it to followers when its daily views start
     to dip.
   - A trial stuck near 0 views usually looked like a delivery problem to us, not a verdict on the video.
     Re-run it with `PUNCH=1` (punch-in zooms every 4s) before you drop it.
   - Everything else: retire it and promote the next clip by views.

## Edit rules
- **The voice is the content.** Never replace or bury it. "Change the sound" means at most a quiet music bed
  underneath.
- **Download one muxed format** (`-f "b[acodec!=none][vcodec!=none]"`). On TikTok the separate audio stream is
  the sound/song without the voice; a `video+audio` download posts music only.
- **Don't trim the start.** Talking-head videos often speak from 0.0s.
- Safe changes: 3–6% speed-up with matched audio tempo, 5–11% top-anchored zoom, small colour/brightness
  shifts, a new hook pill or title box (white vs black alternates by variant), a new caption, a re-encode,
  loudness normalised to −14 LUFS.
- **No mirroring**: it flips burned-in text.
- `TITLE_Y=<px>` / `TITLE_END=<sec>` move the title box down or hide it after N seconds.
