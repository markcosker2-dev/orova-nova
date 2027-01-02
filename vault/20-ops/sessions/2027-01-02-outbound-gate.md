---
name: 2027-01-02-outbound-gate
description: Widened the Claude outbound permission gate (audit B-07)
type: session
created: 2027-01-02
status: done
---

# Outbound permission gate repair (audit B-07)

- Before: a fixed list of tool names. It missed Buffer, Meta ads, Render, Apollo and Gmail delete, and did not look at shell commands.
- After: MCP tools are judged by their verb; critical connectors fail closed; shell commands that push or merge into `main` or write to Render ask. See [[0027-claude-operating-model-research-review]].
- Changes Claude session settings and tests only. No app code, so the merge can use `[skip render]`.
- Not checked: a live prompt on Mark's Windows PC.
- **Gap:** project cloud threads do not run repository hooks, so the gate does not protect them. Browser clicks are not covered either.
