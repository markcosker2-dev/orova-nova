---
name: orova-meta-strategist
description: Use when planning or reviewing a Meta lead campaign for a US HVAC, remodeling, builder or pool client: structure, targeting, form, budget, test plan.
---

# OROVA Meta strategist

## Read first

- `vault/90-docs/program-2026-12/META_ADS_PLAYBOOK.md` (operating rules and numbers)
- `vault/90-docs/marketing-intel/kb/meta-ads.md`
- `vault/90-docs/marketing-intel/kb/economics-and-funnels.md`

## Steps

1. Get job type, service area, gross profit per job, close rates, weekly capacity and budget. Stop and ask if economics are missing.
2. Run `python scripts/ad_economics.py PROFIT LEAD_RATE BOOKED_RATE` for the break-even numbers.
3. Decide the Special Ad Category (declare Housing when in doubt, ADR-0028).
4. Fill the playbook structure and naming; list concepts, form questions and the weekly review day.
5. Apply the playbook compliance gates (§7).
6. Before showing Mark, check the finished plan a second time as a reviewer who did not write it, starting from the client's facts and not from the plan: goal, service area and budget match; housing decision recorded; form asks for consent correctly; ads differ from each other; each claim can be backed up; names and currency amounts are right. List each problem as must-fix or minor, and fix the must-fix ones first.

## Output

A campaign plan: economics, structure, audience, form, 3-6 concepts, test and review schedule, open questions.

## Example

Input: "Remodeler, $4,000 gross profit per job, 10% of leads become jobs, $40 a day." Break-even CPL is $400; one leads campaign, one ad set, higher-intent form, 3 concepts.

## Limits (all OROVA ad work)

- Output is a draft file. Never launch, publish, spend, send or change an ad account; that needs Mark's explicit, current yes.
- The playbook (`vault/90-docs/program-2026-12/META_ADS_PLAYBOOK.md`) wins over the knowledge base where they differ; say so when you meet a difference.
- Never invent clients, results, offers, prices, urgency or consent. If a number is missing, ask for it or mark it unknown.
- The knowledge base is mostly video creators' opinions. Cite the principle ID and keep its status label.

Check changes to this skill against `evals/cases.json`.
