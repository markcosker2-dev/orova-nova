---
name: 2027-01-02-manual-delivery
description: Mark chose the manual delivery path for client one; workflow and housing ad check written
type: session
created: 2027-01-02
status: active
---

# Manual delivery for client one (2 Jan 2027)

**Mark decided:** client one runs on the manual path. Meta delivers leads to the client, tracking is a client-owned spreadsheet, Nova holds no client leads. No agreement, legal page or client campaign until the legal checks are done; Mark has no lawyer budget for now.

**Written (not set up or tested in any real account):** [manual delivery workflow](https://claude.ai/artifact/X7HC2bycqzMyma99zsLyKT) with roles, access, spreadsheet, opt-out, deletion, Housing ad check and a pre-launch test. The delete versus consent-evidence rule is the proposed one in the [legal consultation pack](https://claude.ai/artifact/RBTAezRW4dbJzCBnxmWqj3).

**Housing check:** declare Housing for remodelers, custom builders, HVAC and pool builders, which keeps [[0028-declare-housing-special-ad-category-when-in-doubt]].

**Still to do:** lawyer review, two agreement lines that don't match this path, the made-up-data test, confirming the consent answer is visible to OROVA.

**Added after Mark's review (2 Jan):** lead response and missed-lead sheet, spreadsheet security checks, opt-outs passed on at once, report definitions dated by Meta creation time, service boundary. The weekly report for client one is in the workflow doc.

**Lead categories (Mark, 2 Jan):** Qualified (budget confirmed), Needs confirmation, Not qualified, replacing hot and warm. Start bands: remodelers 0-3 and 4-6 months; builders 0-6 and 7-12 until Mark says otherwise.

**Budget rule:** confirmed means the homeowner confirmed it by phone to the client; a form answer alone is Needs confirmation (matches the decks; Mark can change it).

**Later on 2 Jan (Mark):** added an "Awaiting client outcome" reporting status; missing outcomes are shown in the report. Builder leads also need land and willingness to consult in an agreed period; builder bands stay provisional.

## Acceptance test (2 Jan, evening)

Wrote the client-one delivery acceptance test (five phases, pass/fail and evidence):
https://claude.ai/artifact/TkfvSgtxuzayMyUXSoB6HR. Test sheet and answer key are in
the project files (`manual-service/acceptance-test/`), not in git. Only the sheet
arithmetic was checked; every account and permission test is not run. Fixed in the
workflow: the deletion log now records the lead's week, and ads are paused the day
the client asks to stop. Open: how the caller is notified of a new lead, and whether
the consent-box answer can be seen.

## Safeguards added (2 Jan, 7:20 PM)

Mark's additions are in the acceptance test: access audit, permission change, missed
lead, silent contractor, repeats, and a failure and recovery section. The workflow
now sets a 15-minute checking interval in staffed hours, a repeat-submission rule and
a security incident procedure. The Meta rehearsal waits for a reviewed, published
privacy notice. Lawyer questions are at the end of the test. Test sheet and answer
key rebuilt; report figures rechecked.

Mark, 7:49 PM: 15-minute checking stays preferred; a longer written interval is
allowed only with stated cover, otherwise decline. Workflow and test 1.2 updated.
The new agreement draft does not contradict them on lead checking.
