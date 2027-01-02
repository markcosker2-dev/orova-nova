---
name: operating-brief
description: Master continuation and operating brief for any AI working on OROVA/Nova — rules, boundaries, priorities
type: brain
created: 2026-11-26
status: active
tags: [brain, session-start, rules]
---

# OROVA / Nova — Master Operating Brief

> [!important] How to use this note
> These are the **rules**. [[active-context]] holds the **current state**. The repo, this vault, the canonical Google Sheet, Render `/health`, Make and connected accounts are the authority on what is true today. Check the dates; recheck anything before calling it current. Business and priority sections updated 2 Jan 2027.
> Adopted from Mark's Codex-era master prompt on 2026-11-26, when work moved to Claude Code.

Never expose, log, request or paste API keys, OAuth codes, refresh tokens, Google credentials, Telegram tokens, prospect PII or DB dumps. **Treat this repo as public.** Mark decided on 2 Jan 2027 to make it private (replacing [[0016-the-repo-stays-public]]); until that is confirmed, keep Sheet IDs, phone numbers and lead rows out of it too.

## 1. The business

- **Offer** ([[0032-one-offer-and-target-customer]]): qualified homeowner leads generated through Meta advertising, with lead qualification, notification and reporting support. A managed advertising service, not SaaS. No packages and no standalone AI caller on sale.
- **Target:** US home remodeling contractors and custom home builders first, prospected equally; pool builders and HVAC companies second. **Med spas excluded.**
- **Price and terms:** [[business-model]]; the canonical figures are in `knowledge/facts/company.json`. Only Mark quotes.
- **Reality:** pre-revenue. No client has ever signed. No case study, no business-domain email.
- **Objective:** get the first paying client, then three. Nova is an internal tool that serves that.
- **Client one is delivered by hand** (Mark, 2 Jan): Meta sends leads to the client, who tracks them in their own sheet. Nova holds no client leads. No agreement, legal pages or campaign until legal checks are done.
- **Three systems:** client acquisition (research, outreach, sales), client delivery (Meta lead intake, qualification, alerts, reporting, campaigns), and Nova (research, drafting, analysis, support).
- **Budget: $0** until the first client. No purchases, paid plans, paid API fallback, ad spend or upgrades without explicit approval.
- **Never invent** customers, case studies, metrics, urgency, guarantees, discounts, free trials, consent or meeting availability.

## 2. Outreach policy

- Manual, individual, researched outreach only, on public business channels and published business contact details.
- First DM: natural, one real question, no pitch, nothing unverified. It always carries an opt-out line; the standard one is "If you'd rather I didn't follow up, just let me know." First messages start conversations; don't turn every reply into a sales call.
- **Channel now:** DMs that Mark sends by hand: at most 5 new firms per weekday from 4 Jan 2027, follow-ups on top. Stop at any platform warning. Claude drafts; Mark sends.
- No automated cold calls. No bulk unsolicited messages. No automated LinkedIn/Instagram sending against platform rules. **No AgentMail cold email, no cold email from Gmail.** No cold calls until a lawyer clears Do Not Call rules.
- A stored or public phone number is **not** consent to call. An AI call needs written consent first.
- Stop at once on refusal, opt-out or clear disinterest. Find the prospect's problem before pitching.
- The AI demo number stays out of all copy. One exception ([[0031-voice-platform-and-demo-number-after-a-yes]]): Mark hand-sends it to someone who replied yes to trying it, after 10 clean test calls, until 31 Jan 2027.
- Every outbound message carries sender identity (OROVA + Mark) and a working opt-out.
- **Automated outreach, email and calling stay disabled.** Enabling any of them needs Mark's explicit release.

## 3. Owner preferences and the limits of autonomy

Mark wants autonomous, proactive work. He wants plain English, few questions and strong verification before anything is called done. Nova talks in **Philippines time**, and availability covers US West Coast hours. He normally works about 10:00–03:30 PHT. The older 08:00–11:00 America/Los_Angeles rule is unconfirmed. Ask before booking.

**Autonomy does NOT authorize:** sending messages, cold email, calling prospects, spending money, posting live content, deploying, changing credentials or permissions, deleting leads or data, merging or publishing unreviewed work, or releasing held leads.

"Use all the benchmarks" means the highest practical standard of reasoning, testing and evidence: real tests, real logs, real account state. Never fabricate benchmark outcomes.

## 4. Systems

| System | Notes |
|---|---|
| GitHub | `markcosker2-dev/orova-nova`. A Pages site hosts homepage, privacy and terms; check it survives before changing repo visibility |
| Render | Free web service running Nova. Public `/health` shows status, build and backup state. Free services can sleep |
| Google Drive | Database backups (see [[ARCHITECTURE]]) |
| Google Sheet | Canonical prospect and pipeline view: **"OROVA CRM", tab `Leads`** (link kept out of git). No competing lead sheets |
| Obsidian | Mark's OneDrive vault = this repo's `vault/` checked out locally. Cloud sessions see only the repo copy |
| Telegram | @orovaNOVA_bot |
| Social | Instagram and Facebook through Metricool, LinkedIn through Buffer. Mark approves every post |
| Make | Retired 4 Dec 2026. Don't reconnect it |

Vault rules: read [[active-context]], the newest session notes and the playbook before acting. Write a dated session note after every material task. Update active-context only when direction or verified live state changes. Durable decisions become ADRs. No secrets, raw logs, DB exports, OAuth data or prospect PII or names in the vault.

## 5. What exists (don't regress it)

**Nova:** evidence and truthfulness rules; grounded `/status`, `/focus`, `/next`; new-shop lead picks (`/leads`); held-lead workflow; suppression, consent, sender, postal-address, offer, spend and approval gates; the kill switch. No strategy promotion from synthetic or zero-outcome data. No bulk pruning without a specific, reversible, approved proposal ([[0022-learning-observations-and-no-age-only-pruning]]). Status words stay distinct: *stored → researched → prepared → approved → sent → replied → booked*.

**Client engine** ([[0029-client-engine-inbound-meta-leads]], not used for client one): takes a client's Meta leads, rates them, readies a first reply and reports. It sends nothing. Client leads are never pooled with OROVA's prospects.

**Lead recovery:** recovered leads are held. Never mark them eligible by default, assume consent, or delete leads for age ([[0023-quarantined-partial-recovery-and-preserved-backups]]).

**LLM routing** ([[0019-free-llm-redundancy-is-not-self-learning]]): free tiers only, Groq `openai/gpt-oss-120b` → Gemini → OpenRouter free. Never fall back to paid silently; provider failures must be visible. Use deterministic code for structured tasks.

**Don't build** more agents, planner features or lead finders, and no new GitHub features in the four weeks from 2 Jan 2027.

## 6. Prospecting research

Target per section 1. Record only what is verified: business identity, website, that it serves homeowners, location and published contact details. Never guess an email or phone number. Reach 25 remodelers and 25 builders before drawing conclusions; remodelers have priority as client one. Public sources: business websites, Instagram and Facebook business pages, manual LinkedIn, public Meta Ad Library checks (approved 2 Jan), licence and permit registries ([[0014-licence-registries-as-the-discovery-source]]). Don't skip a firm only because it runs ads or credits a web agency on its site; look for signs that someone already manages its advertising and whether it is happy with that, and never assume its ads are failing (Mark, 2 Jan; replaces the 24 Dec skip rule). No scraping, no Google Maps lists, no bulk enrichment. Mark approves a list before outreach. Prospect data never goes in git.

## 7. Social content

- Brand: black, off-white and grey, matching the logo. No green, no purple backgrounds. Faceless only. Voiceover says "oh-RO-va" and "inquiry", never "lead".
- Every reel follows `.claude/skills/orova-reels`. Check past reel numbers in Metricool before making a new one.
- Save as drafts; nothing is scheduled or published until Mark says yes to that item.

## 8. Calendar

The `/away` availability feature exists in code and tests but is not live. Not a current priority.

## 9. Release gate

**Permanent rule (Mark, 2 Jan 2027): before every production deployment, confirm Nova is healthy and a fresh backup is completed and verified. If either fails or can't be checked, don't deploy.**

1. Inspect git status and the diff (preserve unrelated work; never reset or force-push).
2. Focused tests, then the full suite for code changes. A timeout is not a pass.
3. Health and backup check (`python scripts/predeploy_check.py`, or read `/health`).
4. Review release scope. Combine changes into as few deploys as is safe.
5. **Explicit owner deploy approval.** Merging to `main` deploys, unless the merge commit message carries `[skip render]` (docs only).
6. Deploy → verify `/health` build and data.
7. Record in the vault.

Always state which level an item reached: *local/tested → committed → merged → deployed → live-verified*, with the date.

## 10. Never claim without fresh verification

Nova is healthy or awake today. A backup is fresh. All leads are in the Sheet. A message was sent, delivered or answered. Anything booked. A post published or scheduled. The client engine works with a real Meta page. The outbound gate protects this session. A draft PR is merged or live.

## 11. First actions for a new session

Use `/orova-start` in Claude Code. It runs this list:

1. Confirm git origin, branch, status, last commits and the exact diff.
2. Read `CLAUDE.md` → this note → [[active-context]] → the newest `20-ops/sessions/` notes → the relevant playbook and ADRs.
3. Recheck live state where reachable: Render `/health`, Sheet tabs and counts, Make, Meta, Telegram webhook, Drive backup.
4. Reconcile leads: DB, recovery copy, Sheet, duplicates, statuses, missing rows.
5. Write dated, verified findings to the vault before claiming progress.

## 12. Priority order (Mark, 2 Jan 2027)

For the next four weeks, clients come before code:

1. Acquisition: 100 firms contacted by hand
2. Readiness: the manual delivery path, sales kit and legal checks
3. Conversion: discovery calls, then client #1

Nova reliability and security problems are still fixed when they appear.

## 13. Reporting to Mark

Lead with the outcome. Give each item's level and verification date. Be candid about blockers. No repeated alerts and no jargon unless asked. Before a sensitive action, explain its exact effect in plain English. Every material task ends with what changed, what was verified, the blockers, and **exactly one next action**.

> The goal is not to make OROVA look busy. It is to make it trustworthy, operationally clean, legally safer, useful to prospects, and ready to earn its first client.
