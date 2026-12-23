---
name: 2026-12-23-github-audit
description: GitHub audit for the zero-to-3-clients mission; faults fixed in one PR, what is left, and what Mark must do
type: session
created: 2026-12-23
status: active
---

# GitHub audit, 23 Dec 2026

Goal: check the whole repository, fix what can be fixed safely, and give Mark one pull request to approve. It builds on [[2026-12-22-overnight-audit]]. Everything below is tested locally and **not live until Mark approves the merge**.

## Fixed (with tests)
- **Consent for AI calls is per client.** A tick on one client's form no longer has any way to unlock calls for another client or for OROVA. No tick, no stored wording, or an opt-out means no call. See [[03-consent-suppression-spec]].
- **Landlines** need a confirmed business before they skip consent. Homes have landlines too.
- **A spoken yes, a web form or a call to us** no longer lets the AI voice call. A written DM or email yes does.
- **Finished calls go where they belong.** A client's call stays out of OROVA's calendar, pipeline and numbers. A call to our line is no longer counted as a cold call. A repeated notice from Retell counts once.
- **Failed restore:** automated calls and emails stop, because the opt-out list exists only in the backup.
- **Learning job removed.** It failed every 6 hours: it read a column its table never had, and nothing else wrote to that table.
- **Service area without a ZIP.** Nova reads a county or town answer (`service_areas`), since Meta bans ZIP questions on US Housing forms.
- **Cal.com bookings** must be signed, and are read in the shape Cal.com really sends.
- **Delete-every-lead web address removed.** Nothing used it and it asked for no confirmation.
- Sales skill: out-of-date prices, the "I've signed clients before" line and the spoken-consent advice corrected.

## Mark must do
- [ ] The account clean-up steps in the private report (kept out of this public repo).
- [ ] Approve the merge. It restarts Nova, so a fresh Drive backup is checked first.

## Left as they are
- `main` has no protection, and docs-only merges still restart Nova until Build Filters are set in Render.
- The National DNC check is not set up and lets calls through when it is missing. This must change before any cold AI call.
- Database on a free disk: opt-outs live only in the hourly backup.
- About ten old scripts in the main folder are unused.
- Reel videos make the repository about 1.8 GB. Do not delete reel branches while Metricool loads videos from them.
- AI calls stay off: `CALLS_AUTOPILOT=0`, `ZERO_BUDGET_MODE=1`.
