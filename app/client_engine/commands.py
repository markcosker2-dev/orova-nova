"""Telegram status commands for client leads. Records only; sends nothing.

    /lead replied <client> <lead>
    /lead booked  <client> <lead> [time]
    /lead delete  <client> <lead>        (asks first)
    /lead delete  <client> <lead> yes
"""
from __future__ import annotations

from typing import Optional

from app.client_engine import pipeline, store

USAGE = ("Use /lead replied <client> <lead>, /lead booked <client> <lead> [time] "
         "or /lead delete <client> <lead>. Both numbers are in the lead's alert.")


async def handle_lead_command(text: str, deps: Optional[pipeline.Deps] = None) -> Optional[str]:
    """The reply, or None when the message isn't a /lead command."""
    parts = (text or "").split()
    if not parts or parts[0].lower().split("@")[0] != "/lead":
        return None
    if len(parts) < 4 or not (parts[2].isdigit() and parts[3].isdigit()):
        return USAGE
    action, client_id, lead_id = parts[1].lower(), int(parts[2]), int(parts[3])
    rest = " ".join(parts[4:])
    deps = deps or pipeline.Deps()
    lead = await store.get_lead(deps.query, lead_id)
    if not lead or int(lead["client_id"]) != client_id:
        return f"No lead {lead_id} for client {client_id}."
    who = f"lead {lead_id} of client {client_id} ({(lead['full_name'] or 'no name').split(' ')[0]})"
    if action == "replied":
        ok = await pipeline.mark_replied(deps, lead_id)
        return f"Recorded: replied to {who}." if ok else f"Couldn't record that for {who}."
    if action == "booked":
        ok = await pipeline.record_booking(deps, lead_id, rest)
        return f"Recorded: booked {who}." if ok else f"Not booked: {who} opted out."
    if action == "delete":
        if rest.lower() != "yes":
            return (f"This permanently deletes {who}. To confirm, send "
                    f"/lead delete {client_id} {lead_id} yes")
        result = await pipeline.delete_lead(deps, client_id, lead_id, by="telegram")
        return pipeline.deletion_message(result, lead_id)
    return USAGE
