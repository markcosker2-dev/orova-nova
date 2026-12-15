"""Client Engine v1 (ADR-0029): a CLIENT's inbound Meta leads, end to end.

    Meta lead form ──► intake (signed webhook or manual) ──► stored + consent
    evidence ──► rated hot / warm / cold ──► first reply drafted in seconds
    ──► contact gate decides: auto-send (never, in v1) or a human sends it
    ──► booked / attended / opted out recorded ──► weekly client report

This is the "future clients' consent-checked inbound Meta-lead qualification"
lane named in CLAUDE.md. It never touches OROVA's own prospect `leads` table,
event log or outbound lanes, and nothing in it sends a text or places a call:
the only outbound channel in v1 is a draft that a person sends by hand
(vault/90-docs/orova/09-first-client-delivery.md §2). Deterministic code owns
every permission (consent, suppression, contact hours, approval); no LLM is
called anywhere in this package.
"""
