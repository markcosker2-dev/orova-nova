---
name: 2026-12-15-client-engine-v1
description: Built Client Engine v1 (client Meta lead in, rated, reply drafted, booked, reported, plus demo) as a draft PR
type: session
created: 2026-12-15
status: active
---

# Client Engine v1 (15 Dec 2026)

**Ask (Mark, 15 Dec):** "now help me run this", on the finding that Nova had
no client-side flow. Built as a draft PR for his review; not merged, not
deployed, no config or secrets changed.

**What it does:** see [[0029-client-engine-inbound-meta-leads]]. Package
`app/client_engine/` (config, store, meta, qualify, contact, pipeline, report,
demo, routes), table `client_leads`, column `clients.engine_config`, router
mounted in `app/main.py`, env capability "client Meta lead intake".

**Checks:** 56 new unit tests pass locally (`tests/test_client_engine.py`);
route tests (`tests/test_client_engine_routes.py`) need FastAPI and run in CI.
The rest of the suite gave the same results before and after the change in
this environment (it lacks some app dependencies, so CI is the real gate).
`check_secrets.py`, `compile_knowledge.py --check` and the CI ruff security
rules pass.

**Run the demo:** `python scripts/client_engine_demo.py --html demo.html`, or
`GET /api/client-engine/demo` with the dashboard key once deployed.

**Waiting on Mark:** review and merge (merging deploys); then the Meta app,
secret, verify token, Page token and webhook subscription for the first client.
