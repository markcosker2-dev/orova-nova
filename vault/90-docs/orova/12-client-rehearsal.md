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
| Lead deletion | `/lead delete <client> <lead>`, confirmed and logged. Drive copy removed and checked. Database backups no longer hold client leads | The real-Drive test below. Telegram alerts and Meta Leads Center are cleared by hand |
| Opt-out handling | Phone and email opt-outs block later sign-ups | A STOP text reaches the client, who must tell OROVA. Recording it needs an API call, not Telegram |
| Onboarding checklist | [[13-client-onboarding-checklist]] | Walk it once |
| Weekly report | Test leads left out: [[14-weekly-report-template]] | Nothing sends it |

## Deletion, retention and the 30-day promise

**Not yet fulfilled: none of this has run against real Drive.**

| Where a person's details can be | How long | How they go |
|---|---|---|
| Nova's database | Until deleted | `/lead delete`, or all of a client's leads: `DELETE /api/client-engine/clients/{id}/leads?confirm={id}` |
| Their own file in Drive (`OROVA_CLIENT_LEADS`) | Until deleted | Removed permanently by the same delete, then checked |
| Database backups in Drive | Never added | Client leads are stripped before upload. A lead whose copy failed stays in backups made before the copy succeeds |
| Opt-out list | Kept | Deliberate: phone or email only, so they are not contacted again |
| Nova's Telegram alerts (name, phone) | Until removed | By hand. Suggested: switch on Telegram's auto-delete for that chat, one month, if the chat offers it |
| Meta Leads Center, the client's own records, CSV files Mark downloads | Theirs, or until removed | By hand |

**Rule for an agreement that ends:** within 30 days, delete all of that client's leads, run the backup check, and clear alerts and downloads. **Lawyer question:** the agreement keeps consent and opt-out records for a period not yet set, and this delete removes the consent record with the lead. Settle that before using it on a real client.

**Google's own copies:** Google says fully removing deleted data from its systems generally takes about two months, and encrypted backups can hold it up to six ([retention policy](https://policies.google.com/technologies/retention)). So "deleted within 30 days" can only mean removed from OROVA's files and accounts. **Lawyer question:** word the agreement that way.

**Real-Drive test, before merge (Mark, 2 Jan):** on Mark's computer, on this branch, with the three Google values in `.env`:

    pip install -r requirements.txt
    python scripts/drive_deletion_test.py

It uses made-up people and its own `OROVA_DELETION_TEST_` folders, runs Nova's save, backup, restore and delete code against real Drive, and removes the folders. It never touches the real backup or lead folders. It must end `ALL PASSED`. `--keep` leaves the folders to look at. It does not test the deployed server or Meta.

**Check after merge and deploy (with Mark's yes):**
1. Send one test lead under a made-up client. Its file appears in `OROVA_CLIENT_LEADS`.
2. Send `/backup`, then open the backup check. It must say `"clean": true`. This also checks the older backups, which should hold no client leads because there has been no client.
3. `/lead delete`, then confirm. The file is gone from Drive and from Drive's bin.
4. Restart Nova. The test lead must not come back.

## Also open

- Adding a client and saving its settings still needs the dashboard key and a direct API call.
- The lead alert goes to Mark (Philippines time), not the client.
- `/lead` records replied, booked and delete only (Mark, 2 Jan). Outcome and opt-out need an API call.

## Then the live test (needs Mark, after merge and deploy)

1. Create a free Meta developer app and use OROVA's own Page with a test instant form.
2. Set the app secret, verify token and Page token on Render (this restarts Nova: health and backup check first).
3. Send a lead with Meta's Lead Ads Testing Tool, check it arrives, then delete it.

**Open risk:** reading leads from a **client's** Page may need Meta's Advanced Access (App Review and Business Verification, which needs a registered business). Meta's [access levels page](https://developers.facebook.com/documentation/development/graph-api/overview/access-levels) limits Standard Access to people with a role on the app; whether partner access to a client Page is enough is **unverified**. Client #1 should not depend on it: the client gets leads from Meta, and Mark downloads them and enters them by hand.
