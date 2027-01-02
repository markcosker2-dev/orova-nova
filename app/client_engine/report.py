"""The client's weekly report, built only from what was recorded.

Rules from 09-first-client-delivery.md §3: report only numbers we have, always
with the denominator ("6 of 21 leads", not "29%"); booked and attended are
separate stages and never inferred; spend comes from the client's Ads Manager
and is passed in, never guessed.
"""
from __future__ import annotations

import html
import json
import statistics
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.client_engine import store


def _parse(ts: str) -> Optional[datetime]:
    if not ts:
        return None
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _minutes(a: str, b: str) -> Optional[float]:
    ta, tb = _parse(a), _parse(b)
    if not ta or not tb or tb < ta:
        return None
    return (tb - ta).total_seconds() / 60.0


def build(leads: list[dict], *, client_name: str, period_start: str, period_end: str,
          spend: Optional[float] = None, is_demo: bool = False) -> dict:
    leads = [lead for lead in leads if not lead.get("is_test")]
    n = len(leads)
    by_rating = {"hot": 0, "warm": 0, "cold": 0}
    for lead in leads:
        if lead.get("rating") in by_rating:
            by_rating[lead["rating"]] += 1
    ready_secs = [m * 60 for m in (_minutes(lead.get("received_at", ""), lead.get("reply_ready_at", ""))
                                   for lead in leads) if m is not None]
    reply_mins = [m for m in (_minutes(lead.get("received_at", ""), lead.get("first_reply_at", ""))
                              for lead in leads) if m is not None]
    replied = sum(1 for lead in leads if lead.get("first_reply_at"))
    booked = sum(1 for lead in leads if lead.get("booked_at"))
    attended = sum(1 for lead in leads if lead.get("outcome") in ("attended", "sold"))
    sold = sum(1 for lead in leads if lead.get("outcome") == "sold")
    opted_out = sum(1 for lead in leads if lead.get("opted_out_at"))
    consented = sum(1 for lead in leads
                    if json.loads(lead.get("consent_json") or "{}").get("has_consent"))
    data = {
        "client": client_name, "is_demo": is_demo,
        "period_start": period_start, "period_end": period_end,
        "leads": n, "by_rating": by_rating,
        "reply_ready_median_seconds": round(statistics.median(ready_secs), 1) if ready_secs else None,
        "replied": replied,
        "first_reply_median_minutes": round(statistics.median(reply_mins), 1) if reply_mins else None,
        "booked": booked, "attended": attended, "sold": sold,
        "opted_out": opted_out, "consented_to_automated_contact": consented,
        "spend": spend,
        "cost_per_lead": round(spend / n, 2) if spend and n else None,
        "cost_per_booked": round(spend / booked, 2) if spend and booked else None,
        "leads_table": [{
            "id": lead.get("id"), "received_at": lead.get("received_at"),
            "name": (lead.get("full_name") or "").split(" ")[0],
            "zip": lead.get("zip"), "rating": lead.get("rating"),
            "why": json.loads(lead.get("rating_reasons") or "[]"),
            "replied": bool(lead.get("first_reply_at")), "booked": bool(lead.get("booked_at")),
            "outcome": lead.get("outcome") or "", "opted_out": bool(lead.get("opted_out_at")),
        } for lead in leads],
    }
    return data


def _of(k: int, n: int, noun: str) -> str:
    return f"{k} of {n} {noun}"


def to_text(r: dict) -> str:
    n = r["leads"]
    lines = []
    if r["is_demo"]:
        lines.append("DEMO REPORT: sample data, not a real client or real results.")
    lines.append(f"{r['client']}: leads {r['period_start'][:10]} to {r['period_end'][:10]}")
    if not n:
        lines.append("No leads came in this period.")
        return "\n".join(lines)
    br = r["by_rating"]
    lines.append(f"- Leads: {n} ({br['hot']} hot, {br['warm']} warm, {br['cold']} cold)")
    if r["reply_ready_median_seconds"] is not None:
        secs = r["reply_ready_median_seconds"]
        took = "under a second" if secs < 1 else f"{secs:g} seconds"
        lines.append(f"- Reply ready: median {took} after the lead came in")
    # No time-to-reply figure for the client: /lead stamps when the command is
    # typed, and a hand-entered lead when it was entered, so it would be wrong.
    lines.append(f"- Replied to: {_of(r['replied'], n, 'leads')}")
    lines.append(f"- Booked: {_of(r['booked'], n, 'leads')}")
    lines.append(f"- Attended: {_of(r['attended'], r['booked'], 'booked visits')}"
                 if r["booked"] else "- Attended: no booked visits yet")
    if r["sold"]:
        lines.append(f"- Sold: {_of(r['sold'], r['booked'], 'booked visits')}")
    lines.append(f"- Opted out: {_of(r['opted_out'], n, 'leads')}")
    if r["spend"]:
        lines.append(f"- Spend: ${r['spend']:,.2f} · ${r['cost_per_lead']:,.2f} per lead"
                     + (f" · ${r['cost_per_booked']:,.2f} per booked visit" if r["cost_per_booked"] else ""))
    else:
        lines.append("- Spend: not entered (read it from Ads Manager)")
    return "\n".join(lines)


def to_html(r: dict) -> str:
    e = html.escape
    rows = "".join(
        f"<tr><td>{e(str(x['received_at'] or '')[:16].replace('T', ' '))}</td>"
        f"<td>{e(x['name'] or '')}</td><td>{e(x['zip'] or '')}</td>"
        f"<td class='{e(x['rating'] or '')}'>{e((x['rating'] or '').upper())}</td>"
        f"<td>{e(' · '.join(x['why']))}</td>"
        f"<td>{'yes' if x['replied'] else ''}</td><td>{'yes' if x['booked'] else ''}</td>"
        f"<td>{e(x['outcome'].replace('_', ' '))}{' (opted out)' if x['opted_out'] else ''}</td></tr>"
        for x in r["leads_table"])
    banner = ("<div class='demo'>DEMO: sample data for illustration. Not a real client, "
              "lead or result.</div>") if r["is_demo"] else ""
    summary = "".join(f"<li>{e(line[2:])}</li>" for line in to_text(r).splitlines()
                      if line.startswith("- "))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(r['client'])} lead report</title>
<style>
body{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#111}}
h1{{font-size:1.4rem;margin-bottom:.2rem}} .sub{{color:#666;margin-top:0}}
.demo{{background:#111;color:#fff;padding:.6rem 1rem;border-radius:6px;font-weight:600;margin-bottom:1rem}}
ul{{line-height:1.7}} table{{border-collapse:collapse;width:100%;font-size:.9rem}}
th,td{{border-bottom:1px solid #ddd;padding:.45rem;text-align:left;vertical-align:top}}
th{{background:#f4f4f4}} .hot{{font-weight:700}} .cold{{color:#888}}
footer{{color:#888;font-size:.8rem;margin-top:2rem}}
</style></head><body>
{banner}
<h1>{e(r['client'])}: lead report</h1>
<p class="sub">{e(r['period_start'][:10])} to {e(r['period_end'][:10])} · prepared by OROVA</p>
<ul>{summary or '<li>No leads came in this period.</li>'}</ul>
<table><thead><tr><th>Received (UTC)</th><th>Name</th><th>ZIP</th><th>Rating</th><th>Why</th>
<th>Replied</th><th>Booked</th><th>Outcome</th></tr></thead><tbody>{rows}</tbody></table>
<footer>Numbers come only from leads recorded in Nova; booked and attended are counted
separately and never assumed.</footer>
</body></html>"""


async def client_report(query, client_id: int, *, days: int = 7, spend: Optional[float] = None,
                        now: Optional[datetime] = None) -> Optional[dict]:
    cfg = await store.get_config(query, client_id)
    if cfg is None:
        return None
    now = now or datetime.now(timezone.utc)
    start = store.utcnow_iso(now - timedelta(days=max(1, int(days))))
    end = store.utcnow_iso(now + timedelta(seconds=1))
    leads = await store.leads_for_client(query, client_id, start, end)
    return build(leads, client_name=cfg.business_name or f"Client {client_id}",
                 period_start=start, period_end=end, spend=spend,
                 is_demo=bool(leads) and all(lead.get("is_demo") for lead in leads))
