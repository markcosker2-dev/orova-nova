---
name: adr-one-offer-and-target-customer
description: "ADR: one offer, one price and refund rule, one target customer"
type: decision
created: 2027-01-02
status: active
---

# ADR-0032: One offer and one target customer

## Context

The 2 January audit (B-03) found $4,000 and $5,000 packages and "partial
refunds" beside the founding offer and the no-refunds decision, and several
different target lists.

## Decision

Set by Mark on 2 January 2027. Primary: US home remodeling contractors and
custom home builders, prospected equally. Secondary: pool builders and HVAC
companies. Offer: qualified homeowner leads generated through Meta advertising,
with lead qualification, notification and reporting support, delivered as a
managed service and not as software. Price and terms stay as already decided:
$1,500 a month for 3 months then $2,000, prepaid, never refunded, 14 days'
notice after month one. The canonical copy is `knowledge/facts/company.json`,
and the compiler fails if `business_context.json` drifts from it.

This replaces the packages, the standalone AI caller offer, and the target
lists in ADR-0012, ADR-0015 and ADR-0024.

## Consequences

Nova's drafts no longer promise calls within minutes. Hunting drops luxury real
estate and interior design. The lead score no longer rewards plumbing,
electrical, roofing, real estate or landscaping names. The later price for
non-founding clients is undecided.
