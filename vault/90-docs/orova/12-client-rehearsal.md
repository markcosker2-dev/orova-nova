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

## The seven must-haves

| Must-have | Today | Still needed before a live client |
|---|---|---|
| Meta lead integration | Code works with a faked Meta: signed lead accepted, forged one refused, repeat stored once | A Meta app, three settings on Render, and a real test lead. With no Page token a lead is **not stored**, Mark only gets an alert |
| Per-client field mapping | A setting exists and works for one question at a time | The trade playbooks' own questions are mostly not read (table below) |
| Durable lead storage | Leads are in the database snapshot that goes to Drive hourly | A restart can lose up to an hour of leads. Take a backup right after each new lead |
| Lead deletion | **None.** A delete request is refused (HTTP 405) | A delete for one person, and a written rule for old backups and Telegram alerts |
| Opt-out handling | Phone opt-out blocks a repeat sign-up | An email-only opt-out does not. A STOP text reaches the client, so the client must tell OROVA |
| Onboarding checklist | Written: [[13-client-onboarding-checklist]] | Walk it once with Mark |
| Weekly report | Nova builds it; template: [[14-weekly-report-template]] | Test leads are counted in it; nothing sends it |

## Field mapping, with no per-client map

| Form (from the playbooks) | Not read | Effect |
|---|---|---|
| Remodeler | budget ("What do you expect **it** to cost?") | No lead can be rated hot |
| Remodeler, job answer "Both" | read, but matched to no job | Rated **cold** even with the budget mapped |
| Custom builder | job, timing, budget, and the area question "Will you build in…?" | An out-of-area "No" is not rated cold |
| Pool builder | job, timing, budget | Everything rated warm |
| HVAC | job, timing | Everything rated warm |

Also: the hot window is 3 months (Mark, 16 Dec), so a custom-home lead who says "Within 6 months" is rated cold even when mapped.

## Other things found

- Adding a client replies with id `0`, not the stored id.
- Client settings, replied, booked, outcome and opt-out have **no screen and no Telegram command**. They need the dashboard key and a direct API call.
- The lead alert goes to Mark (Philippines time), not the client. The client relies on Meta's own lead notices.
- Old Drive backups are kept forever unless `BACKUP_PRUNE_ENABLED` is set, so a deleted person stays in them. The agreement draft (section 5) promises OROVA deletes its copies within 30 days of the end: **neither the delete path nor the backups can keep that promise today.**
- How long consent evidence must be kept, against a deletion request, is a lawyer question.

## Proposed fixes (not built; needs Mark's yes)

One small pull request with tests, no new services:

1. Read the four playbooks' questions and "Both"; let a client have its own hot window.
2. Delete one person's lead data, keeping only the opt-out entry.
3. Block email-only opt-outs.
4. Back up right after each new client lead.
5. Return the right id when adding a client; leave test leads out of reports.
6. A few Telegram commands to record replied, booked, outcome, opt-out and delete.

## Then the live test (needs Mark, after the fixes are deployed)

1. Create a free Meta developer app and use OROVA's own Page with a test instant form.
2. Set the app secret, verify token and Page token on Render (this restarts Nova: health and backup check first).
3. Send a lead with Meta's Lead Ads Testing Tool, check it arrives, then delete it.

**Open risk:** reading leads from a **client's** Page may need Meta's Advanced Access (App Review and Business Verification, which needs a registered business). Meta's [access levels page](https://developers.facebook.com/documentation/development/graph-api/overview/access-levels) limits Standard Access to people with a role on the app; whether partner access to a client Page is enough is **unverified**. Client #1 should not depend on it: the client gets leads from Meta, and Mark downloads them and enters them by hand.
