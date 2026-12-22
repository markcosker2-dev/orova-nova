---
name: marketing-intel-claude-dev-research
description: Claude Code and AI-system research for OROVA (Phase 5) from official docs, read 22 Dec 2026, and how each piece applies
type: doc
created: 2026-12-22
status: active
---

# Claude Code and AI development research (Phase 5)

Sources: official Claude Code docs at code.claude.com, read 22 Dec 2026
(skills, hooks, sub-agents, memory, costs). The supplied video sources A02-A07
are not processed yet ([[SOURCES]]); their findings will be added as
"confirms / adds / contradicts" against this page.

Evidence label for every row: **verified (official docs)** unless marked.

| # | Finding | Source | OROVA application |
|---|---|---|---|
| C1 | A skill is a folder with `SKILL.md` + optional reference files and scripts. Only the description sits in context until the skill is invoked; supporting files load only when needed; scripts are run, not loaded | code.claude.com/docs/en/skills | KB excerpts go in each skill's `reference.md`, not SKILL.md, so five marketing skills cost almost nothing until used |
| C2 | Keep SKILL.md under 500 lines; write standing instructions (the loaded text stays in the conversation) | same | Size rule for the five planned skills |
| C3 | Outside Claude Code (claude.ai uploads, Skills API) only `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` frontmatter keys are accepted; others cause a hard error | same | Keep OROVA skills to those keys so they also work as claude.ai account skills (portability) |
| C4 | `disable-model-invocation: true` makes a skill user-only (for side-effect workflows) | same | Any future "launch campaign" skill must be user-only |
| C5 | Evaluate skills by comparing runs with and without the skill, in fresh sessions, on realistic prompts | same | The eval method in [[ARCHITECTURE]] §7 |
| C6 | `PreToolUse` hooks can deny a tool call (exit 2, or JSON `permissionDecision: "deny"`); hooks can be command, http, mcp_tool, prompt or agent; `if` uses permission-rule syntax | code.claude.com/docs/en/hooks | Extend the existing outbound gate (ADR-0027) with a matcher for any future Meta write tool, so a campaign write always stops for Mark |
| C7 | Subagents run in their own context, see none of the main conversation, return a summary; tools can be allow/deny-listed; model per agent (`haiku`, `sonnet`, …) | code.claude.com/docs/en/sub-agents | Transcript extraction runs as read-only forks per section batch; the analyst agent gets read-only tools; cheap model for bulk extraction, stronger model for cross-referencing |
| C8 | Use the main conversation, not subagents, for back-and-forth or shared context across phases | same | Strategy work with Mark stays in the main thread |
| C9 | CLAUDE.md loads every session; move workflow detail into skills (load on demand); aim for CLAUDE.md under 200 lines | code.claude.com/docs/en/costs, memory | OROVA's CLAUDE.md is ~300 lines: candidate for a later trim (not done here; it's Mark's rulebook) |
| C10 | Token use scales with context; clear between tasks; delegate verbose output to subagents; prefer CLI tools over MCP where possible; agent teams use ~7x tokens | code.claude.com/docs/en/costs | Matches Mark's Pro-usage rule: one heavy job at a time, Sonnet by default, extraction in small resumable sections |
| C11 | Hooks can preprocess data before Claude sees it (e.g. trim test output) | same | A hook or script trims transcripts to one section; that's what `chunk` does |

## How this shapes the system

1. **Knowledge in files, behaviour in skills, permission in code.** The model
   never "learns" between sessions; the vault KB, skills and tests do. That is
   the brief's continuous improvement, done honestly (C1, C5, C9).
2. **Hard rules as hooks and code, not prompts.** Budget caps and client
   separation live in tested Python plus the outbound gate hook (C6).
3. **Cheap, resumable extraction.** One 10-minute section per unit of work;
   a usage cut-off loses one section at most (C10, C11).
4. **Portable skills.** Restricting frontmatter keys keeps the skills usable on
   claude.ai and by other tools (C3).

## Still to research (needs network or sources)

- MCP server design for a read-only Meta insights tool (official MCP docs are
  reachable; deferred until the API app exists).
- Monitoring/observability: OpenTelemetry export is documented on the costs
  page as the per-user metrics path; only relevant if OROVA moves to API billing.
- Findings from A02-A07 once transcripts are in.
