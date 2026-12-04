---
name: program-2026-12-audit
description: Phase 1 audit findings for the 3 Dec 2026 program. Each finding with severity, evidence, mitigation and status
type: doc
created: 2026-12-03
status: active
---

# Phase 1 audit findings

Severity: **high** = can cause an unwanted send, spend or data loss now; **medium** = would, if a disabled feature were switched on; **low** = hygiene.

| # | Finding | Severity | Evidence | Mitigation / status |
|---|---|---|---|---|
| A1 | No single global kill switch | high | Only `ZERO_BUDGET_MODE` and per-source flags existed | **Fixed** (PR #248): `kill_switch_engaged()`, fails closed |
| A2 | **Call lanes mark a lead as called only after Retell returns.** A crash, or a failed status write, between the dial and the `UPDATE leads SET status = 'Cold Call Initiated'` leaves the lead eligible again. A raised exception after Retell placed the call reverts it to `Ready for Call` | medium | `app/worker.py` cold-escalation (~l.1010–1046) and phone-first (~l.1229–1265) lanes | **Fixed on branch `claude/project-thread-ue3tvx` (2026-12-04, tested locally, not merged):** both lanes now compare-and-swap the lead to `Calling` before dialling; a crash leaves it in `Calling`, which neither selection query matches; an exception or ambiguous failure (5xx, timeout) goes to `Call Outcome Unknown`, a Retell 4xx to `Call Failed`, a skipped dial back to its old status. Settles only move a lead out of `Calling`, so they never overwrite a webhook outcome. Tests: `tests/test_call_claim.py`. Leads stuck in `Calling` or `Call Outcome Unknown` need a person to review; nothing surfaces them on the dashboard yet. *Was:* every dial also needs a **single-use** approval (`gate_allows`), and `ZERO_BUDGET_MODE` / `CALLS_AUTOPILOT=0` block calls entirely, so a repeat would only re-ask Mark. **Must fix before `CALLS_AUTOPILOT=1` is ever set:** claim before dialing (atomic `status='Calling'` where the status is still eligible), then on an unknown outcome move to `Call Outcome Unknown` for a person to review, never back to `Ready for Call` |
| A3 | 15 root-level scripts unused by app code | low | [[ARCHITECTURE]] §8 | Phase 1, slice 5: move to `scripts/legacy/` |
| A4 | Email sends: AgentMail prospect outreach is blocked by policy; drips are blocked in $0 mode; the CAN-SPAM footer is idempotent | — (ok) | `agentmail_skill.send_outreach` | No change. The kill switch now also covers it |
