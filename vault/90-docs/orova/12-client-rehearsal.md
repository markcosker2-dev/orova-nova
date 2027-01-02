---
name: orova-client-rehearsal
description: Fake-client rehearsal of 2 Jan 2027, what works, what is missing before a live client
type: doc
created: 2027-01-02
status: active
---

# Fake-client rehearsal (2 Jan 2027)

A made-up remodeler, run from lead form to weekly report with the real app code on a throwaway database. Network blocked, Meta faked, nothing sent. Run it again with `python scripts/client_rehearsal.py`.

**Not proven:** anything about a real Meta page (form approval, permissions, delivery, alerts on a phone).

## The seven must-haves, after the fixes

The first run (2 Jan, morning) found no delete, hourly-only storage, playbook questions unread, no email opt-out block, test leads counted and no way to record replied or booked. Mark approved fixing them. They are **in draft PR 344, not merged or deployed**.

| Must-have | Rehearsal now | Still needed before a live client |
|---|---|---|
| Meta lead integration | Works with a faked Meta | A Meta app, three settings on Render, a real test lead. With no Page token a lead is not stored, Mark only gets an alert |
| Per-client field mapping | The playbooks' questions and "Both" are read; each client can set a longer hot window | A real form's question keys, checked with one test lead per question |
| Durable lead storage | Each lead and change is copied to Drive at once and replayed after a restart ([[0033-client-lead-second-copy-in-drive]]) | Confirm on the live Google sign-in; nothing has run against real Drive |
| Lead deletion | `/lead delete <client> <lead>`, confirmed, logged, copy removed, stays deleted | Old database backups, Telegram alerts and Meta Leads Center still hold the person |
| Opt-out handling | Phone and email opt-outs block later sign-ups | A STOP text reaches the client, who must tell OROVA. Recording it needs an API call, not Telegram |
| Onboarding checklist | [[13-client-onboarding-checklist]] | Walk it once |
| Weekly report | Test leads left out: [[14-weekly-report-template]] | Nothing sends it |

## Deletion and the agreement

The agreement draft (section 5) promises OROVA deletes its copies within 30 days of the end. The new delete removes one lead at a time from Nova and its copy. **Older Drive backups are kept forever unless `BACKUP_PRUNE_ENABLED` is set**, so that promise still cannot be kept without removing them by hand. How long consent evidence must be kept is a lawyer question.

## Also open

- Adding a client and saving its settings still needs the dashboard key and a direct API call.
- The lead alert goes to Mark (Philippines time), not the client.
- `/lead` records replied, booked and delete only (Mark, 2 Jan). Outcome and opt-out need an API call.

## Then the live test (needs Mark, after merge and deploy)

1. Create a free Meta developer app and use OROVA's own Page with a test instant form.
2. Set the app secret, verify token and Page token on Render (this restarts Nova: health and backup check first).
3. Send a lead with Meta's Lead Ads Testing Tool, check it arrives, then delete it.

**Open risk:** reading leads from a **client's** Page may need Meta's Advanced Access (App Review and Business Verification, which needs a registered business). Meta's [access levels page](https://developers.facebook.com/documentation/development/graph-api/overview/access-levels) limits Standard Access to people with a role on the app; whether partner access to a client Page is enough is **unverified**. Client #1 should not depend on it: the client gets leads from Meta, and Mark downloads them and enters them by hand.
