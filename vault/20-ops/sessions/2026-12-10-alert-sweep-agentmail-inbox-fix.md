---
name: 2026-12-10-alert-sweep-agentmail-inbox-fix
description: GitHub alert sweep and the AgentMail inbox-create fix (PR 268)
type: session
created: 2026-12-10
status: done
---

# Session: alert sweep and AgentMail inbox fix (2026-12-10)

## What changed
- Swept the repo: CI green on main and open branches; open items were only draft PRs 264, 265, 267.
- PR 268 (merged and deployed 10 Dec, Mark's OK, Drive backup nova_backup_20261210T134943Z.db checked first): `_get_nova_inbox` no longer creates an AgentMail inbox when listing inboxes fails. It creates only when the list works and is empty. Before, every reply-lane pass POSTed /v0/inboxes.
- Verified before merge: 1936 tests passed, dry run PASS (0 prospect sends), secrets gate OK. Live /health after deploy: not yet checked.

## Why
Blind creates on a failing list call could duplicate or error inboxes on every pass.

## Follow-ups
- [ ] CodeQL alerts 68-75 are on PR 265's reel HTML (`replace('*', ...)`); fix in that PR.
- [ ] CodeQL 47/49: dismiss as won't fix only if Mark confirms.
- [ ] Code scanning, Dependabot and secret-scanning lists were not readable from cloud sessions; Mark to check the Security tab.
- [ ] Standing rule (Mark, 10 Dec): log every change in the vault.
