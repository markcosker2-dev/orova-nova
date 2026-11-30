# Origin and OROVA rules for this vendored skill

- **Source:** https://github.com/anand-reddi/Beatreel at commit `d495cd6`, vendored 29 Nov 2026.
- **Licence:** MIT (see `LICENSE`). Kokoro voice model: Apache 2.0, runs offline. espeak-ng (GPL) is installed by `setup.sh` as a system tool, not bundled.
- **Reviewed:** no telemetry; `setup.sh` downloads the Kokoro model from GitHub releases and npm packages (gsap, icons). Renders locally with `npx hyperframes` and headless Chrome. Cost: $0.
- **Removed from the vendored copy:** `docs/` demo gifs, mp4s and images (38 MB).
- **Local edits:** six `subprocess.run` calls (in `beatreel.py`, `core/icons.py` and `core/sound.py`) carry `# noqa: S603` so the repo's security lint passes. Each runs a fixed program (node, npx, npm, ffmpeg, earshot) from an argument list with no shell. No behaviour changed.
- **Supply-chain pins (30 Nov 2026, after code review):**
  - `npx` runs `hyperframes@0.9.106`, never "latest".
  - npm deps are exact, and `package-lock.json` is committed; `setup.sh` uses `npm ci`.
  - Python installs from `requirements.lock` (pip freeze of the tested venv).
  - `setup.sh` checks the Kokoro model files against SHA-256 hashes and stops on a mismatch.
  - The frames-sheet `ffmpeg` call fails loudly instead of reusing a stale frame.
  - `</` in script text is escaped before it goes into the page's `<script>` tag.
  - **Don't use `setup.sh --sfx`**: it clones the latest `earshot`, which is unreviewed.
- **Not committed:** `.venv/`, `node_modules/`, `build/`, `*.mp4` inside this folder (see `.gitignore`).

## OROVA rules (these override the skill's defaults)

1. **Own scripts only.** Claude writes every script from `social/` drafts. Don't remake anyone else's video.
2. **Facts must be sourced.** Every number on screen comes from a source Claude read directly and is cited on screen or in the caption. No client results, no invented stats, no urgency, no price, no "free", no demo number (ADR-0018).
3. **AI label is required.** The voice is synthetic (Kokoro). Upload with Meta's AI-info label on (`isAiGenerated: true` in Metricool).
4. **Drafts only.** Rendered videos go to Mark and into Metricool as drafts. Nothing publishes without Mark's yes.
5. **Check before sending.** Read the frames board and the `pronounce.txt` report, then spot-check frames from the final mp4.

## Use

```bash
.claude/skills/beatreel/beatreel board social/<reel>/<reel>.json   # voice + frames sheet
.claude/skills/beatreel/beatreel make  social/<reel>/<reel>.json   # full mp4 next to the script
```

First run needs `bash .claude/skills/beatreel/setup.sh` (about 310 MB model cache in `~/.cache/beatreel`).
