---
name: 0028-declare-housing-special-ad-category-when-in-doubt
description: Client repair/remodel ads on Meta declare the Housing special ad category by default whenever it is unclear whether it applies
type: decision
created: 2026-12-04
status: active
tags: [adr, meta-ads, compliance, owner-mandate]
---

# ADR-0028: Declare Meta's Housing special ad category when in doubt

**Status:** Accepted · **Date:** 2026-12-04 · **Decided by:** Mark ("yes" to open decision 1 of the 4 Dec handoff)

## Context

Meta's help pages disagree on whether repair and remodel ads are "Housing". The short category page names "housing repairs"; the detailed housing page does not list repairs or home improvement. Practitioners are split. Not declaring a category that applies risks ad rejection and account restrictions; declaring removes ZIP, age, gender, exclusion and lookalike targeting and forces a radius of at least 15 miles. Evidence and sources: [[Meta ads and outreach research]] §Housing and rule R7.

## Decision

On client ads for repair, remodel and other home-service work, **declare the Housing special ad category by default whenever it is unclear whether it applies.** Skip it only when the campaign clearly falls outside Housing, and write the reason in the client file. The client is told before launch what declaring costs in targeting.

Unchanged: any ad that mentions financing, 0% APR or $X/month must declare the Financial category, so financing stays out of the ad.

Out of scope: OROVA's own ads. Running them is spend and needs Mark's separate approval under the $0 rule; decide the category then.

## Consequences

- Plan every client campaign for a 15-mile minimum radius, ages 18–65+, all genders, no ZIP targeting and no exclusions. Screen out-of-area leads with a ZIP question in the Instant Form instead.
- Lower risk of rejected ads or a restricted client ad account; slightly broader, less precise delivery.
- Revisit if Meta publishes a definition that names or excludes home-service trades.

## Linked

[[META_ADS_PLAYBOOK]] §2 and §7 · [[09-first-client-delivery]] · [[0025-founding-client-offer]]
