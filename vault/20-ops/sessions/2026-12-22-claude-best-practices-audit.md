---
name: 2026-12-22-claude-best-practices-audit
description: Audit of OROVA's Claude setup (CLAUDE.md, skills, project memory) against two best-practice articles, with proposed deletions that need Mark's yes
type: session
created: 2026-12-22
status: active
---

# Claude best-practices audit (22 Dec 2026)

Mark's ask (20 Dec): read two articles, apply them to all Claude chats and projects, delete what is useless, update what is outdated. Deletions are shown to Mark first. Docs only; no code, no deploy.

## Sources
- Claude Platform cost/performance article (read). Useful points for us: keep the start of every session stable and static (rules first, changing facts later); no timestamps/IDs in standing instructions; defer rarely used tools; strip prompt anti-patterns (contradictory rules, stale examples, "be maximally thorough" boosters, verification rituals); a stronger model at lower effort can cost less than a weaker one at high effort; trim oversized docs to the relevant part.
- "Rethinking Claude Code best practices" (claude.dev): **could not be read**, the host is outside this cloud session's allowed network. Web search found only third-party summaries. Mark: allow claude.dev or paste the text and this note gets a second pass.

## Done (no deletions)
- Project memory `MEMORY.md` rewritten from ~10 KB to ~4.7 KB: superseded lines compressed (the 17 Dec collage look, the 18 Dec "daily posting" schedule, the "schedule runs to 21 Dec" line, finished work-queue steps). Standing rules kept; topic files untouched. Reel look history now reads newest first: storytelling (22 Dec) > punch (18 Dec) > grid/Vox (17 Dec).
- Not touched on purpose: `CLAUDE.md` and `vault/10-brain/active-context.md` are being edited by open PRs 299 and 300, so edits there would conflict. See "Follow-ups".

## Proposed deletions (Mark must say yes; nothing removed yet)
Why: every skill's name and description is loaded into context each session, and none of these is named in CLAUDE.md, the operating brief or settings. Several duplicate a plugin copy that is already available. Sizes are on disk.

| Skill folder | Size | Reason |
|---|---|---|
| `slopbeth` | 492 KB | overlaps `humanizer` + `ig-human`, which CLAUDE.md names |
| `reverse-engineer-marketing` | 512 KB | no reference; broad, unrelated to the current Meta lead-gen focus |
| `marketing-plan` | 268 KB | duplicate of the plugin copy; no reference |
| `ad-creative` | 172 KB | duplicate of the plugin copy; project has its own ad-creative-strategist agent |
| `superdesign` | 112 KB | duplicate of the plugin copy; no UI design work planned |
| `customer-research`, `competitor-profiling`, `copywriting` | 64/60/32 KB | no reference; plugin copies exist |
| `sms` | 56 KB | SMS marketing; cold texts are banned until the lawyer clears TCPA |
| `content-calendar-sms`, `content-pattern-analyzer-sms`, `content-strategy-sms`, `performance-analyzer-sms`, `social-media-context-sms` | 28-32 KB each | a BlackTwist-based set nothing uses; `orova-reels` + Metricool cover this |
| `karpathy-guidelines`, `caption-animation`, `ig-viral` | 8/44/32 KB | no reference; plugin copy or covered by `beatreel` and `orova-reels` |

Keep (named in CLAUDE.md or the reel pipeline): `orova-start`, `orova-reels`, `orova-experiments`, `sales-intelligence`, `beatreel`, `ig-reel`, `ig-human`, `humanizer`, `social`, `ads`, `cro`, `cold-email`, `prospecting`, `watch`. Unsure, ask Mark: `short-form-video`, `trial-reels`.
Note: `.claude/agents/` (4 agents) all look relevant; keep.

## Follow-ups (after PRs 299/300 merge, small docs PR)
1. `CLAUDE.md` is 14 KB. Move the file map, extension-first/single-source/three-things rules and the "Corrected 2026-08-03" block into one `vault/90-docs/` reference and leave a short pointer; keep boundaries, approvals, session-start order at the top (static first). Remove dated clauses ("since 2026-11-26", version pins) that go stale.
2. `active-context.md` is 15 KB but Nova only injects its first ~2,000 characters. The top is still the 19 Dec block (says reels auto-post to 9 Jan, now false: all held as drafts since 22 Dec). Rewrite the top 2 KB as current state; push older dated blocks below a "History" line or into a session note.
3. Add one line to `orova-start`: read the newest `reels-*` memory topic before any reel work.

## Needs Mark
- Yes/no on the deletion table above.
- Allow `claude.dev` (or paste the article) for the second article.
- "All Claude chats and projects": this thread can only reach the OROVA project. The KERSIV project and Mark's other chats are separate; to apply the same tidy there, open a thread in each (or ask the KERSIV project's chat to run the same audit). Custom instructions in claude.ai settings are Mark's to edit by hand.
