"""Storage for the Client Engine: `client_leads` rows and client settings.

The schema's one owner is `CANONICAL_SCHEMA_SQL` in app/core/_db_base.py (so
restored Drive snapshots migrate like every other table). `ensure_tables`
replays just this package's statements from it, for tests and the demo, which
run on their own in-memory database.

Every function takes a `query` callable with DatabaseManager.query's shape, so
the demo can run the real code on a throwaway database while a live webhook
keeps writing to the real one.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable, Optional

from app.client_engine.config import ClientConfig

Query = Callable[..., Awaitable[Any]]

# Stage columns a person (or a booking webhook) may set after intake. Kept as an
# allow-list because the column name is put into SQL text.
STAGE_COLUMNS = frozenset({
    "first_reply_at", "booked_at", "booking_slot", "outcome", "outcome_at",
    "opted_out_at", "reply_decision",
})
OUTCOMES = frozenset({"attended", "no_show", "sold", "lost", "not_a_fit"})


def utcnow_iso(now: Optional[datetime] = None) -> str:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_query() -> Query:
    from app.core.database import DatabaseManager
    return DatabaseManager.query


def _schema_statements() -> list[str]:
    from app.core._db_base import CANONICAL_SCHEMA_SQL
    wanted = ("TABLE IF NOT EXISTS clients ", "TABLE IF NOT EXISTS client_leads ",
              "idx_client_leads_client",
              "TABLE IF NOT EXISTS client_lead_deletions ")
    out = []
    for stmt in CANONICAL_SCHEMA_SQL.split(";"):
        body = "\n".join(line for line in stmt.splitlines()
                         if not line.strip().startswith("--")).strip()
        if body and any(w in body for w in wanted):
            out.append(body)
    return out


async def ensure_tables(query: Query) -> None:
    for stmt in _schema_statements():
        await query(stmt, ())


# ── Clients ───────────────────────────────────────────────────────────────

async def save_config(query: Query, cfg: ClientConfig) -> bool:
    result = await query("UPDATE clients SET engine_config = ? WHERE id = ?",
                         (cfg.to_json(), int(cfg.client_id)))
    return isinstance(result, dict) and result.get("rows_affected") == 1


async def get_config(query: Query, client_id: int) -> Optional[ClientConfig]:
    row = await query("SELECT id, business_name, engine_config FROM clients WHERE id = ?",
                      (int(client_id),), fetchone=True)
    if not row:
        return None
    return ClientConfig.from_row(row["id"], row["business_name"], row["engine_config"])


async def config_for_page(query: Query, page_id: str) -> Optional[ClientConfig]:
    """The active client whose settings name this Meta Page, or None."""
    if not page_id:
        return None
    rows = await query("SELECT id, business_name, engine_config FROM clients "
                       "WHERE is_active = 1 AND engine_config LIKE ?",
                       (f'%"{page_id}"%',), fetchall=True)
    for row in rows or []:
        cfg = ClientConfig.from_row(row["id"], row["business_name"], row["engine_config"])
        if cfg.meta_page_id and cfg.meta_page_id == str(page_id):
            return cfg
    return None


# ── Leads ─────────────────────────────────────────────────────────────────

_LEAD_COLUMNS = (
    "client_id", "intake_key", "source", "is_demo", "page_id", "form_id", "ad_id",
    "submitted_at", "received_at", "full_name", "phone", "email", "zip",
    "answers_json", "consent_json", "rating", "rating_reasons", "reply_draft",
    "reply_decision", "reply_ready_at", "is_test",
)


async def insert_lead(query: Query, lead: dict) -> tuple[int, bool]:
    """Insert once per intake_key. Returns (id, created). A repeat delivery of
    the same Meta lead (Meta retries webhooks) returns the existing row."""
    existing = await get_lead_by_key(query, lead["intake_key"])
    if existing:
        return int(existing["id"]), False
    values = []
    for col in _LEAD_COLUMNS:
        v = lead.get(col, "")
        if col in ("answers_json", "consent_json", "rating_reasons") and not isinstance(v, str):
            v = json.dumps(v if v is not None else {}, ensure_ascii=False)
        if col in ("client_id", "is_demo", "is_test"):
            v = int(v or 0)
        values.append(v)
    placeholders = ", ".join("?" for _ in _LEAD_COLUMNS)
    try:
        await query(f"INSERT INTO client_leads ({', '.join(_LEAD_COLUMNS)}) "  # noqa: S608 — fixed column list
                    f"VALUES ({placeholders})", tuple(values))
    except Exception:
        # A concurrent duplicate delivery lost the race on the UNIQUE key.
        existing = await get_lead_by_key(query, lead["intake_key"])
        if existing:
            return int(existing["id"]), False
        raise
    row = await get_lead_by_key(query, lead["intake_key"])
    return int(row["id"]), True


async def get_lead_by_key(query: Query, intake_key: str) -> Optional[dict]:
    row = await query("SELECT * FROM client_leads WHERE intake_key = ?", (intake_key,),
                      fetchone=True)
    return dict(row) if row else None


async def get_lead(query: Query, lead_id: int) -> Optional[dict]:
    row = await query("SELECT * FROM client_leads WHERE id = ?", (int(lead_id),), fetchone=True)
    return dict(row) if row else None


async def update_lead(query: Query, lead_id: int, **fields) -> bool:
    cols = [c for c in fields if c in STAGE_COLUMNS]
    if not cols or len(cols) != len(fields):
        raise ValueError(f"not a settable stage column: {sorted(set(fields) - STAGE_COLUMNS)}")
    sets = ", ".join(f"{c} = ?" for c in cols)
    result = await query(f"UPDATE client_leads SET {sets}, updated_at = CURRENT_TIMESTAMP "  # noqa: S608 — allow-listed columns
                         f"WHERE id = ?", tuple(fields[c] for c in cols) + (int(lead_id),))
    return isinstance(result, dict) and result.get("rows_affected") == 1


async def leads_for_client(query: Query, client_id: int, since_iso: str = "",
                           until_iso: str = "") -> list[dict]:
    sql = "SELECT * FROM client_leads WHERE client_id = ?"
    params: list = [int(client_id)]
    if since_iso:
        sql += " AND received_at >= ?"
        params.append(since_iso)
    if until_iso:
        sql += " AND received_at < ?"
        params.append(until_iso)
    rows = await query(sql + " ORDER BY received_at", tuple(params), fetchall=True)
    return [dict(r) for r in rows or []]


# ── Second copy, restore and deletion ────────────────────────────────────

_ALL_COLUMNS = ("id",) + _LEAD_COLUMNS + (
    "first_reply_at", "booked_at", "booking_slot", "outcome", "outcome_at",
    "opted_out_at", "updated_at")


async def set_durable(query: Query, lead_id: int, at: str) -> None:
    await query("UPDATE client_leads SET durable_at = ? WHERE id = ?", (at, int(lead_id)))


async def pending_copy(query: Query) -> list[dict]:
    rows = await query("SELECT * FROM client_leads WHERE durable_at = '' AND is_demo = 0",
                       (), fetchall=True)
    return [dict(r) for r in rows or []]


async def get_deletion(query: Query, key: str) -> Optional[dict]:
    row = await query("SELECT * FROM client_lead_deletions WHERE record_key = ?", (key,),
                      fetchone=True)
    return dict(row) if row else None


async def pending_deletions(query: Query) -> list[dict]:
    rows = await query("SELECT * FROM client_lead_deletions WHERE copy_removed = 0", (),
                       fetchall=True)
    return [dict(r) for r in rows or []]


async def log_deletion(query: Query, key: str, client_id: int, lead_id: int,
                       at: str, by: str) -> None:
    await query("INSERT OR IGNORE INTO client_lead_deletions (record_key, client_id, lead_id, "
                "deleted_at, deleted_by) VALUES (?, ?, ?, ?, ?)",
                (key, int(client_id), int(lead_id), at, by))


async def mark_copy_removed(query: Query, key: str) -> None:
    await query("UPDATE client_lead_deletions SET copy_removed = 1 WHERE record_key = ?", (key,))


async def remove_lead(query: Query, lead_id: int) -> None:
    await query("DELETE FROM client_leads WHERE id = ?", (int(lead_id),))


async def put_record(query: Query, record: dict) -> bool:
    """Apply one copied lead over the database. The newer `updated_at` wins."""
    if not record.get("intake_key"):
        return False
    current = await get_lead_by_key(query, record["intake_key"])
    cols = [c for c in _ALL_COLUMNS if c in record]
    if current:
        if str(record.get("updated_at") or "") <= str(current.get("updated_at") or ""):
            return False
        cols = [c for c in cols if c != "id"]
        sets = ", ".join(f"{c} = ?" for c in cols)
        await query(f"UPDATE client_leads SET {sets} WHERE id = ?",  # noqa: S608 — fixed column list
                    tuple(record[c] for c in cols) + (int(current["id"]),))
        return True
    if await get_lead(query, int(record.get("id") or 0)):
        cols = [c for c in cols if c != "id"]      # number taken since: take a new one
    await query(f"INSERT INTO client_leads ({', '.join(cols)}, durable_at) "  # noqa: S608 — fixed column list
                f"VALUES ({', '.join('?' for _ in cols)}, ?)",
                tuple(record[c] for c in cols) + (utcnow_iso(),))
    return True
