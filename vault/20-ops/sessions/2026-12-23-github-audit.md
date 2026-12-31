---
name: 2026-12-23-github-audit
description: GitHub audit for the zero-to-3-clients mission; faults fixed in one PR, what is left, and what Mark must do
type: session
created: 2026-12-23
status: active
---

# GitHub audit, 23 Dec 2026

Goal: check the whole repository, fix what can be fixed safely, and give Mark one pull request to approve. It builds on [[2026-12-22-overnight-audit]]. **PR 321 was merged with Mark's OK and went live on 23 Dec at 1:13 PM Manila time.** Nova restored the 12:27 PM backup with 397 leads, hourly backups continued, and the logs show no errors or warnings in the first 3 hours.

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
- [x] Approve PR 321 (merged 23 Dec).
- [x] Approve PR 327 (merged 23 Dec, live 9:17 PM Manila; restored the 9:14 PM backup, 397 leads, no errors at start-up).
- [x] "Am I your first client?" is answered yes (Mark, 24 Dec: OROVA has never signed a client).

## Follow-up, PR 327 (live)
- Approved rows in OROVA's sheet were read once per client, so a prospect could have been called twice. Now read once. Calls were off, so this never happened.
- The request limit trusted an address the caller can make up. It now uses the one Cloudflare sets.
- Ten unused scripts removed from the main folder. One of them could write test rows to the live sheet.
- Docs-only merges can skip the restart with `[skip render]` in the merge message ([Render docs](https://render.com/docs/deploys)). Not tried yet.

## 24 Dec, after Mark's answers
- Nova's saved answers, the sales skill and the owner playbook now say OROVA is new and the caller would be the first. The proof answer no longer hides behind a privacy policy. A test fails if the old claims come back.
- The objection list quoted retired package prices. It now leaves the price to Mark.
- OROVA is no longer on AWS. The old server unit file and two stale mentions are removed. AWS stays in the secret scanner and in the list of image hosts, because those protect or read other people's sites.
- PR 330 went live on 24 Dec at 7:44 PM Manila time, with 397 leads.
- These corrections (PR 331) went live on 31 Dec at 10:02 AM Manila time on Mark's OK: 404 leads restored, clean start. The logs since 24 Dec show two small errors: one empty answer from a free AI model, and one harmless connection clean-up message.
- Making the repository private is Mark's decision. Scheduled reels load from Metricool, so they are safe. On the free plan GitHub would switch off the Google app information site and code scanning ([GitHub docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)). The reason for staying public in [[0016-the-repo-stays-public]] was Make.com, which is retired.

## Left as they are
- `main` has no protection, and docs-only merges still restart Nova until Build Filters are set in Render.
- The National DNC check is not set up. The consent gate already stops AI calls to anyone who has not said yes in writing, except confirmed business lines. Calls Mark makes by hand are not checked.
- Database on a free disk: opt-outs live only in the hourly backup.
- Reel videos make the repository about 1.8 GB. Do not delete reel branches while Metricool loads videos from them.
- AI calls stay off: `CALLS_AUTOPILOT=0`, `ZERO_BUDGET_MODE=1`.
