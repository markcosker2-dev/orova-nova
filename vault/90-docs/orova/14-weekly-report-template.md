---
name: orova-weekly-report-template
description: Weekly client report wording; numbers from Nova and the client's Ads Manager
type: doc
created: 2027-01-02
status: active
---

# Weekly client report

Rules: only recorded numbers, always as a count ("3 of 14"), never estimated. Booked and showed up are separate. Missing is written "not reported". Mark reviews it and sends it.

**Subject:** [Client]: your week, [date] to [date]

Hi [name],

**In short:** [one sentence: leads, visits booked, and the one thing to change]

| Measure | This week | Since start |
|---|---|---|
| Ad spend (Ads Manager) | $ | $ |
| Leads (test leads already excluded) | | |
| Cost per lead | $ | $ |
| Rated hot / warm / not a fit | / / | / / |
| Reached | of | of |
| Median minutes to first call | | |
| Visits booked | of leads | |
| Showed up | of booked | |
| Jobs sold | of booked | |
| Cost per booked visit | $ | $ |
| Opted out | | |

**What we saw:** [one or two facts from the numbers, or "too few leads to say"]

**What we will do next week:** [one change, or "leave it running"]

**What we need from you:** [call speed, results not yet reported, photos]

Nova's numbers: `GET /api/client-engine/clients/{id}/report?days=7&spend=…&format=text`. It gives leads, ratings, replied, booked, attended, sold, opt-outs and cost. "Since start" uses `days=92`, its maximum.
