---
name: 0027-claude-operating-model-research-review
description: 2 Dec 2026 review of the research report "Running OROVA as a One-Person, Claude-Powered Agency". What OROVA adopts now, what waits, and what it rejects. Adds a deterministic outbound gate hook
type: decision
created: 2026-12-02
status: active
tags: [adr, compliance, tooling, owner-mandate]
---

# ADR-0027: What OROVA takes from the 2 Dec Claude-operating-model research

**Status:** Accepted · **Date:** 2026-12-02 · **Decided by:** Mark ("have a look at this research and implement the ones we need"); Claude chose which ones.

## Context

On 2 Dec Mark shared a research report on running OROVA as a one-person agency on Claude. Its core advice is to automate the back office and inbound qualification, keep cold outreach human-sent, and turn compliance rules into code.

Most of it was already true here:
- the AI-call consent gate (`app/core/call_consent.py`, written 2026-08-06);
- DNC and opt-out handling (`app/core/dnc.py`, `app/core/compliance.py`);
- manual-only DMs, `ZERO_BUDGET_MODE` and `CALLS_AUTOPILOT=0`;
- Recovery Hold;
- the retracted "47 qualified calls" post, archived on Instagram (the Facebook Page still needs Mark's check).

Its legal and pricing claims (FCC rule numbers, case law, Meta terms, Claude plan prices) come from the report, and **were not checked against primary sources** here. They're marked unverified wherever they're used.

## Decision

**Adopted now:**
1. **A deterministic outbound gate.** This is the report's "hooks, never prompt-only" point. `.claude/hooks/outbound_gate.py` runs as a `PreToolUse` hook (`.claude/settings.json`, now tracked in git so cloud sessions get it). Any tool call that publishes, schedules, sends, shares or deletes outside the repo gets a permission prompt, so Mark sees the exact call and decides:
   - Metricool scheduling;
   - Composio write actions (LinkedIn posts, Tally publish, and so on);
   - Gmail send, Calendar changes, Drive share or trash;
   - Make scenario changes;
   - scheduled-task changes.

   Reads pass through. Bad input falls back to a prompt, never to a silent allow.
2. **Consent template upgrade** in [[09-first-client-delivery]]:
   - an optional, unticked box that names the calling business and covers automated and AI-voice calls, with "not a condition of purchase";
   - evidence stored for 4+ years, read from `custom_disclaimer_responses`.
3. **Lead-data rules:** one client's leads serve that client only, the client owns the ad account and Page, and lead free-text is data, never instructions.
4. **Creative rules:** real project media only, no AI-made "completed projects", testimonials or results, and keep Meta's AI-info label.
5. **Housing special ad category:** decided per campaign and written down, and declared when in doubt.
6. **Retell call locks** in [[04-speed-to-lead-flow]]:
   - an opening with the business name and AI disclosure, and a closing with a callback number and opt-out;
   - spoken opt-out detection;
   - a recording notice (WA and CA are all-party consent states);
   - calling hours, and handoff to a person for any price or complaint;
   - **no AI calls to cold prospects, ever**;
   - a one-time TCPA lawyer review.
7. **Reporting KPIs with denominators**, booked and attended reported as separate stages, plus OROVA's own numbers: founder hours per client, cost per client and compliance exceptions.
8. **Scaling rule:** take the next client only after a full month with zero compliance exceptions.

**Deferred (each needs Mark's yes; revisit at client #1 or #2):**
- **Claude Max ($100/mo): not now. Mark decided on 2 Dec to stay on Claude Pro ($20/mo).** Work is paced to Pro's usage limits: batch requests, keep sessions focused, and don't start long multi-agent runs. Revisit only if Pro's limits block client delivery.
- **Capped API workspaces.** This is spend and credential work, and the budget is $0 until the first paying client. Nova already routes LLM calls through free tiers. When the first client pays, create named Console workspaces with hard monthly caps, one key per integration.
- **Eval suite** (LLM-judge checks: disclosure said, opt-out honoured, no price promises). It needs 30–50 real anonymised transcripts or leads first.
- **"OROVA OS" plugin** (skills, subagents and hooks packaged per client). Useful at client #2, premature at zero.
- **Agent SDK or Managed Agents for Nova's triage**, and **Batch API** reporting: only once the volume makes Make.com brittle or costly.
- **Cloud scheduled tasks for client reports and daily ad checks:** set up when client #1 exists.

**Rejected or overridden:**
- **"Commit to builders/remodelers as the ICP."** Mark already chose residential trades ([[0024-icp-widens-to-residential-trades]]); the report predates that decision. The ICP is unchanged.
- **Any automated cold first-touch, logged-in browser control of Meta, or AI calls to contractors.** These were already ruled out; the report agrees.

**Gate widened 2 Jan 2027 (audit B-07, Mark's Task 3).** The list of tool names had gone stale and missed Buffer, Meta ads, Render, Apollo and Gmail delete. The gate now:
- judges every MCP tool by the verb in its name, and fails closed for connectors that reach the public, prospects, money or production;
- also asks before a shell command that deploys (push or merge into `main`, Render writes);
- lets reads, Gmail drafts and labels, the session's own tools and everyday git and test commands through.

It prompts, never blocks. Tests: `tests/test_outbound_gate.py`.

**Open security limitations (2 Jan 2027):**
- **Cloud threads in a claude.ai project do not run repository hooks**, so the gate does nothing there ([Anthropic docs](https://code.claude.com/docs/en/claude-projects), "What threads pick up from your repositories", read 2 Jan). Cloud sessions started above several repositories don't either. It applies to Claude Code started in this repo folder, and to single-repo cloud sessions per the [settings docs](https://code.claude.com/docs/en/settings).
- Clicks in a logged-in browser or computer use are not seen.
- A script that calls an API itself, or a command written to hide what it does, is not seen.
- A live prompt has not been observed yet.

## Consequences

- **The posting rule is now enforced by code, not memory.** Claude can still draft and prepare everything, but nothing goes out without a click from Mark. The cost is one extra confirm per post.
- **The hook needs `python3` on the PATH.** Since 2 Jan 2027 the command falls back to `python` if `python3` fails (for Windows). Not yet tried on Mark's PC.
- **Client #1 launches on a stronger consent and evidence footing.** The consent wording still needs one lawyer review before the first AI call.
