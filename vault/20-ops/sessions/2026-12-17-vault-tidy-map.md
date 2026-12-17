---
name: 2026-12-17-vault-tidy-map
description: Vault tidy of 17 Dec 2026 - folder map, renames, merges, and files suggested for removal
type: session
created: 2026-12-17
status: done
---

# Vault tidy, 17 Dec 2026

Scope: OROVA notes in `vault/` only. Every note in this vault copy is OROVA; no ORACLE (trading) or personal notes live here, so none were touched. Nothing was deleted and no note text was edited, apart from link and path fixes. Mark's local OneDrive vault may hold more than this repo copy; pull this PR there and the same moves apply.

The top-level numbered folders stay as they are because code, tests, `CLAUDE.md`, skills and `scripts/vault_pull.py` point at them.

## Folder map

| Folder | What is in it |
|---|---|
| `10-brain/` | Operating brief, active context, business facts, plans (current state first) |
| `20-ops/sessions/` | One dated note per piece of work |
| `40-decisions/` | ADRs 0001-0029 |
| `hermesclaw-orova/` | Owner playbook, close-kit (agreement, invoice, onboarding), older status/diary |
| `90-docs/` (root) | Index and the July master reference only |
| `90-docs/runbooks/` | Pipeline, Retell, email, LLM routing, zero-budget, recovery runbooks |
| `90-docs/handoffs/` | August cold-start handoffs and the next-chat prompt |
| `90-docs/audits/` | Phase audits and the Sept project evaluation |
| `90-docs/plans-and-prompts/` | Instagram plan, presale offer, IG agent prompts |
| `90-docs/orova/` | Numbered OROVA specs (unchanged) |
| `90-docs/program-2026-12/` | December program docs and research (unchanged) |
| `90-docs/archive/` | Superseded snapshots |
| `_templates/` | Note templates |

## Moves (22 notes out of the `90-docs/` root)

Only the folder changed; the note names did not, so wikilinks still resolve. Path mentions in `README.md`, the `orova-experiments` skill and the next-chat prompt were updated. Older session notes keep the old paths as history.

## Renames (all in `90-docs/archive/`)

fable5 -> claude-system-prompt-dump · USER -> business-profile-old · implementation_plan -> implementation-plan · FULL_CODE_EXPORT -> full-code-export-2026-07 · AUDIT_REPORT_2026 -> audit-report-2026 · FINAL_AUDIT_REPORT -> final-audit-report · SYSTEM_AUDIT -> system-audit · PRODUCTION_READY -> production-ready-checklist · DEPLOYMENT_COMPLETE -> deployment-roadmap · DEPLOYMENT_GUIDE -> deployment-guide · HERMESCLAW_GUIDE -> hermesclaw-guide · ORACLE_CLOUD_DEPLOY -> oracle-cloud-deploy-guide (this is an Oracle *hosting* guide, not trading) · SETUP -> setup-guide

## Merges

None. A hash check found no identical notes, and no two notes cover the same ground closely enough to merge without losing detail.

## Suggested removals (Mark: yes or no, nothing removed yet)

- `90-docs/archive/claude-system-prompt-dump.md`: not OROVA, already marked unrelated.
- `90-docs/archive/full-code-export-2026-07.md`: 39 KB code dump, the code is in git.
- `90-docs/archive/production-ready-checklist.md`, `deployment-roadmap.md`, `final-audit-report.md`, `audit-report-2026.md`, `system-audit.md`: May-July claims, superseded by later audits.
- `hermesclaw-orova/STATUS.md` and `progress.md`: marked historical; the same facts are in `active-context` and the session notes.
- `90-docs/handoffs/next-chat-prompt-2026-08-28.md`: one-off prompt for a finished handoff.

## Follow-up, 17 Dec (Mark: "Do what's best")

- Removed `claude-system-prompt-dump.md` (not OROVA) and `full-code-export-2026-07.md` (the code is in git). Both stay in git history.
- Kept the May-July reports: they already sit in `90-docs/archive/` with an archived banner, so they cause no confusion.
- Kept `hermesclaw-orova/STATUS.md` and `progress.md`: `Home`, the HermesClaw README and the master reference link to them, and they are marked historical.
- Kept the next-chat prompt: the tidy updated paths in it and it is filed under handoffs.

## Known leftovers (not changed)

About 36 `links` already pointed at notes that do not exist, or contain escaped pipes in `Home.md` tables. They were broken before this tidy and the count did not change.
