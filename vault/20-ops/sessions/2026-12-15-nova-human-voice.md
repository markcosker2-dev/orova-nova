---
name: 2026-12-15-nova-human-voice
description: Rewriting Nova's Telegram voice so it reads like a person (persona voice rules, plain text, temperature, canned replies)
type: session
created: 2026-12-15
status: active
---

# Session: Nova sounds human (2026-12-15)

Mark: "the telegram agent for orova i want it to be able to speak like you
because right now it sounds very robotic". Status: **draft PR, not merged, not
deployed** (merging to `main` deploys; needs Mark's OK).

## Why it sounded robotic (checked in code)
- `NOVA_PERSONA` (`app/core/nova_chat.py`) was mostly compliance wording, and the
  free models (Gemma/Groq/Gemini) copy the register of their prompt, so replies
  came back in it ("external-action gate", "eligible untouched record").
- `temperature=0.2` made every turn read like the same form letter.
- Telegram gets plain text (`router._send_telegram` sets no parse_mode), so any
  `**bold**` or `##` heading from the model arrived as raw symbols.
- Canned replies (`/status`, `/focus`, the send/call intercept, fallbacks) were
  written in the same register.

## What changed
- Persona: a HOW YOU SOUND section first (lead with the answer, contractions,
  match his energy, plain text, no em dashes, no stock phrases, no jargon) with
  four short example exchanges that carry no facts or numbers. HOW YOU WORK and
  FACTS AND LIMITS keep every earlier rule in substance. ADR-0020's "name the
  exact gate" now reads "say exactly where you stopped and why, in plain words".
- `telegram_plain()` strips markdown from AI replies; words are untouched.
- Temperature 0.2 → 0.5.
- Canned replies rewritten; every safety fact in them kept ("nothing was sent",
  "labels do not prove delivery", "holds stay in place", "unavailable ≠ zero").
- Tests: `tests/test_nova_voice.py`; two assertions in
  `test_telegram_operator_autonomy.py` follow the new wording.

## Not done
- Proactive notifications (`telegram_voice.py`) were already rewritten in
  this style and are unchanged.
- Not live-tested against the free models; check a few real turns after deploy.
