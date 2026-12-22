---
name: 2026-12-22-opus-5-6-migration
description: Checked what moving to Claude Opus 5.6 breaks; only diagnose_ai.py calls Claude
type: session
created: 2026-12-22
status: active
---

# Claude Opus 5.6 migration

- Only `diagnose_ai.py` calls the Claude API (via Vertex AI). Nova's live engine runs on Groq, Gemini and OpenRouter free models, so it is unaffected.
- Migrated that script (draft PR, not merged): model `claude-opus-5-6`, region `global`, more output tokens, read text by block type. Checked with a stubbed client; no live call (it would spend money).
- Prompts: no changes. Claude Code prompts don't need the Opus 5.6 additions; change one only when Mark sees the behaviour.
- Opus 5.6 needs 30-day data retention.
