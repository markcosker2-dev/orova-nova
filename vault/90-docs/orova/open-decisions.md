---
name: orova-open-decisions
description: Owner decisions needed before building — Google Maps scraping, the Meta ad data source, and the consent model for outbound calls
type: doc
created: 2026-11-29
status: active
---

# Open decisions for Mark (29 Nov 2026)

Nothing below is built. Each needs an explicit decision.

## 1. Google Maps data

- **Risk:** Google Maps Platform terms restrict scraping and caching of Maps content. The exact clause is **unverified**: the terms page didn't render for automated reading.
- **Options:**
  - **A.** Don't use Google Maps.
  - **B.** Official Places API: paid per request, with caching limits.
  - **C.** Manual lookups only, by hand, for released leads.
- **Recommendation: C now, B later only with a budget.** Never A-plus-scraper.

## 2. Meta ad data source (which contractors run ads)

- **Fact:** Meta describes its Ad Library API as covering ads about social issues, elections and politics, plus ads delivered to the EU. US commercial ads aren't in it. **Unverified:** consistent search summaries; Meta's page is JavaScript-rendered and couldn't be read directly.
- **Options:**
  - **A.** Manual browsing of the public Ad Library web UI (allowed).
  - **B.** A third-party ad-intelligence vendor: paid; check their data source is licensed.
  - **C.** Scraping the Ad Library: **not allowed** (Meta terms bar automated collection), so excluded.
- **Recommendation: A** for the first cells, about 30 minutes per cell.

## 3. Consent model for outbound calls

- **Fact (verified):** AI-voice calls need the called party's prior express consent (FCC 24-17).
- **Options:**
  - **A.** Human-only outbound: Mark dials by hand, AI is never used outbound, Retell is inbound or consented-only. Lowest risk.
  - **B.** AI follow-up calls only after the prospect gives written consent in a form or DM.
  - **C.** AI cold calls: **excluded**, because there's no consent.
- **Recommendation: A now. B once a lawyer approves the consent wording.**
- **Also decide:**
  - Pay for a National DNC scrub before any outbound calling? It costs money; Nova's registry check currently fails open.
  - Which states' rules does a lawyer need to review? Start with WA and OR.

## 4. The old Instagram DM agents

- "Orova lead prospecting agent" (Mon/Thu) and "Orova dm reply agent" are **disabled** scheduled tasks.
- Their prompts auto-send replies, put the demo number in cold DMs, target off-ICP trades, and use a second lead sheet.
- **Decide:** rewrite them to current policy (manual send, single CRM, no demo number), or delete them.
