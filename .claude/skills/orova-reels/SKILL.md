---
name: orova-reels
description: OROVA's Reel pipeline in the owner-approved NAMES style: check past numbers, research a real source, 10 hooks, a 7-beat "Illusion of Novelty" script, punch look, full-frame QA, then Metricool after Mark's yes. Use whenever making, rewriting or scheduling an OROVA Reel or short video.
---

# OROVA Reels: the pipeline

**Standing rule (Mark, 25 Dec 2026): "From now on all vidoes should be created in this style and script."** "This" is the NAMES reel (OROVA AD FIX #14). It is the model for every new video. Don't change the look or the script shape unless Mark asks in clear words.

- Model video, script, caption and sources: project files `reel-research/novelty-names-2026-12-25/`.
- Engine, ready to run, with a README: project files `reel-research/reel-engine/`.
- Background: `vault/20-ops/sessions/2026-12-25-novelty-reel.md`.

Run every Reel through these steps in order. Nothing is scheduled until Mark has seen the video and says yes to it.

## 0. Before you start
- Read the Metricool numbers of the last reels. Judge in groups of four or at 200 plays, never on one small reel.
- 2 to 3 reels a week. Niches: remodelers, home builders, pool builders, HVAC.

## 1. Research (what's working)
- Read `reference-reels.md` in this folder: Reels we've studied, the format and hook lessons we kept, and what not to copy.
- Read the swipe file if one exists (`/ig-viral`). Reading only: no scraping, no logged-in automation of Meta (CLAUDE.md "Never").
- What contractor-marketing sources agree on (vendor sources, directional):
  - a tense, specific first line in the first 3 seconds;
  - local and seasonal angles (city, permits, weather);
  - real, process-style content over polished brand content;
  - "first to answer wins".
- **Never use vendor statistics** (e.g. "missed calls cost $126k") as fact.

## 2. Hooks: write 10, pick 1
- Write 10 spoken hooks with different formulas (`.claude/skills/ig-reel/hooks.json`). Score them:
  `python3 .claude/skills/ig-reel/hookscore.py hooks.txt`.
- Use the score as a hint, not a gate: the approved NAMES hook scores only 50. Pick the shortest hook that names the trade and says one new, true fact. Every claim in it must be true. Drop any hook that needs an unverified fact ("most shops answer late").
- The on-screen hook card is up at frame 1, says the claim in 6 words or fewer, and sits in the safe zone.

## 3. Script: the "Illusion of Novelty" steps in 7 beats
About 18-21 seconds, one topic, one object carried through the whole reel (NAMES: a box of inquiry cards).

| # | Beat | NAMES example |
|---|---|---|
| 1 | **New reveal.** Name the trade, then a true fact they haven't heard, tied to money or jobs. | "Remodelers. Your Facebook inquiries expire." |
| 2 | **Contrast.** What they believe now. | "You'd think they stay in there forever." |
| 3 | **The turn.** What really happens. | "But after ninety days, you still see the count. You can't download the names." |
| 4 | **Proof.** A real source, named. | "That's on Meta's own help page." |
| 5 | **Urgency.** A clock, only if it is true. | "So all through January, October drops off." |
| 6 | **Close to home.** One small scene the viewer knows, tagged EXAMPLE. | "And the kitchen that said, maybe spring? That was October." |
| 7 | **One action, one ask.** | "Download your list tonight. Comment names, and I'll send you the steps." |

- **Proof:** open the source yourself and quote it exactly. Never invent a client story or a result: OROVA has no clients yet. If no source holds up, change the topic.
- **Urgency is optional.** If there is no real deadline, leave beat 5 out. Never fake one. If a date makes it true, say in the caption file when the reel stops being true.
- **Commit to the story.** Don't undercut the new fact halfway. Exceptions that matter go in the caption (NAMES: forms already sending to a CRM or sheet).
- **One ask at the end.** No follow card and no "Next" line. The keyword is new for each reel, and its DM reply is written in `reel-sheets/dm-replies.md` (project files) before scheduling.

### Voice and look
- Voice: Kokoro `am_onyx`, speed 1.2, gap 0.08. Never say "lead" (say "inquiry"; on-screen text may say lead). Write HVAC as "H vac" in the voice line, and say "math".
- Look: the punch look. Black opening and ending, cream grid pages between, torn paper, big serif words, one accent colour, series tag "OROVA AD FIX #N". Faceless. No green, no purple.
- Something new moves or lands on a spoken word through the whole first 3 seconds.

### Hold attention (from the 31 Dec and 1 Jan reel checks)
People leave in the first 3 seconds, and again when the picture stops after them.
- **Say the problem within about 2 seconds.** Trade name, then the conflict, then the context: "Pool builders. The digger won't fit the gate. And the pool is sold."
- **Never let the frame rest.** Something moves from frame 1 to the last frame, including the comment scene. Aim for no still stretch longer than about 1 second (the 1 Jan versions' longest: 0.9 s GATE, 1.1 s NAMES).
- **After second 3, keep the frame full.** Beat 2 adds a new fact. It doesn't repeat beat 1 on an empty page.
- **Hard punch-in about every second** (`cuts` in the plan file). Check that no text is cropped at the closest zoom.
- **Checklist reels:** each item lands as its own event (a stamp, a count, a board coming off).
- **Deadline reels:** a day counter runs from frame 1 and keeps running through the later scenes.
- **Season reels:** name the payoff month by second 5.
- These are our best reading of very small samples. Check them against the numbers after every four reels.
- **New pictures for every reel**, never a photo from another one: public domain or CC0 with the source noted, or drawn for the reel. Made-up names, prices and numbers carry an EXAMPLE tag.
- Each reel gets its own accent colour and beat; the README lists the ones used.

## 4. Humanize
- Run the script and the caption through `/humanizer` (rewrite), then `/slopbeth` (second pass: keeps facts, cuts filler) and score with `python3 .claude/skills/ig-human/detect.py script.txt`.
- **No "isn't X, it's Y" contrasts.** They're the strongest AI tell.
- Add concrete true details: times, numbers, places, names.
- Vary sentence length.
- Target human score **60+**, with zero slop terms and zero fingerprint characters.
- Time it from the recorded voice: 18-21 seconds.

## 5. Build and QA
- Build with the engine in project files (`reel-research/reel-engine/README.md`). Beatreel is no longer the default.
- Look at stills from every scene before the full render.
- After the render, look at the whole video at 2 frames a second and the first 3 seconds at 5 frames a second. Check:
  - no text clipped or off-frame, nothing important covered;
  - no still stretch longer than about 1 second (compare frames 0.1 s apart);
  - the hook is readable on frame 1;
  - facts match the source, EXAMPLE tags are there, no demo number or invented results;
  - 1080x1920, 30 fps, loudness about -15.5 LUFS, peak under -1 dBFS.

## 6. Publish
- Mark approves, then schedule via **Metricool** (IG + FB Reel, `isAiGenerated: true`), 23:00 UTC+8 = 07:00 Seattle.
- The media URL is the mp4 on GitHub raw, on its own hosting branch that is never merged (ask Mark on the approval card). Metricool copies it on upload. Never commit an mp4 to a branch that gets merged.
- After scheduling, read the post back from Metricool. Pick a cover frame that shows the hook.
- The caption follows the same rules: humanized, sources named, 3-5 hashtags. Line 1 is what the reel is about, line 2 is "Comment KEYWORD and I'll send you ...".
- When someone comments the keyword, Mark sends that keyword's reply by hand.
