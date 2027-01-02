---
name: project-brief
description: What OROVA / HermesClaw is and why it exists
type: brain
created: 2026-07-03
status: active
---

# Project Brief

**Goal:** get OROVA's first paying client, then three, as a very small AI-assisted agency. Offer and terms: [[business-model]]. Current state: [[active-context]].

**Codebase:** one Python/FastAPI app (`app/`, "Nova") on Render, serving the `mission-control/` dashboard and holding the client engine (`app/client_engine/`). The old Electron desktop app was removed from `main` ([[0006-sdr-refocus-and-subtraction]]) and lives on the `archive/electron-gui` branch. System map: [[ARCHITECTURE]].
