# Cold calling (human + Retell AI)

Assumes `positioning.md`. Retell talking points live in `business_context.json >
retell_pitch` — keep this in sync with them.

## The call in one arc

1. **Permission opener (2 sentences).** Name yourself + OROVA, one specific reason
   you're calling THEM, ask for 30 seconds.
   > "Hi, is this {name}? — it's Nova with OROVA. I'll be quick: I called because
   > {company} does {niche} work and we run ads that bring homeowner leads
   > for it. Got 30 seconds?"
2. **The promise (1 line).** The differentiator, spoken plainly:
   > "We run the ads, the leads come straight to you, and we check each one
   > against your rules."
3. **The honest status (1 line).**
   > "I'll be straight: OROVA is new, so I have no client results to show."
4. **One qualifying question.** Move the conversation to them:
   > "Are you happy with how many serious buyers you're actually talking to right
   > now, or is a lot of it tire-kickers?"
   >
   > Then **follow the answer** — don't jump to the ask. One question surfaces a
   > complaint; a complaint is not urgency. See `discovery.md` for the
   > surface → cost → stakes escalation, the sole-owner vs has-crew branch, and
   > when to qualify out.
5. **The ask — interest first, then the slot.** On a *cold* call an interest CTA
   books more than jumping straight to a specific time (Gong data). Confirm
   interest, *then* pin the slot:
   > "Does it make sense for me to share how this'd work for {company}?"
   > → if yes: "Great — 15 minutes with Mark, Thursday or Friday?"

## Voicemail (≤15 seconds)

> "Hi {name}, Nova at OROVA — we run Meta ads that bring homeowner leads to
> {niche} businesses. Worth a quick look; I'll send a note too. Thanks."

## Rules

- **Open with the reason for the call** — it books ~2x more than a vague opener,
  and **never** use "Did I catch you at a bad time?" (it tanks to ~1% success).
- Business lines only (TCPA). One call, ever, per the cadence — it's the final
  touch after emails, then the prospect is marked cold.
- Voice agent **discloses AI when asked** (CA bot-disclosure law). Never argues it.
- No fake urgency, no discount to close, no past-client claims.
- If they ask "am I your first?": *"Yes. OROVA is new and you'd be the
  first, so I have no results to show you and I won't pretend I do."* Then back
  to their business.
- Legal/press/big-name/anything harmful → escalate to Mark, don't improvise
  (`playbook/escalation.md`).

## Retell notes

The Retell agent's prompt should encode: this arc, the six non-negotiables, and
the objection bridges from `objection-handling.md`. When you improve a line here
that beats the current script, update the Retell agent prompt too (see
`integration.md`) — the skill is the source, Retell is a projection.
