"""Meta Lead Ads intake: webhook verification, payload parsing, lead fetch.

How Meta delivers a lead (Graph API "leadgen" webhooks on a Page):
  1. GET  with hub.mode=subscribe, hub.verify_token, hub.challenge  -> echo the
     challenge if the token matches (one-time subscription handshake).
  2. POST {"object":"page","entry":[{"id":PAGE,"changes":[{"field":"leadgen",
     "value":{"leadgen_id","page_id","form_id","ad_id","created_time"}}]}]}
     signed with X-Hub-Signature-256 = "sha256=" + HMAC-SHA256(app secret, body).
  3. The webhook carries ids only. The answers are fetched with a Page access
     token: GET /{leadgen_id}?fields=field_data,custom_disclaimer_responses,...

The consent checkbox answer lives in `custom_disclaimer_responses`, not in
`field_data` (09-first-client-delivery §2), so both are read and kept.

Fails closed: without META_APP_SECRET no POST is processed at all. An unsigned
lead endpoint would let anyone write leads, and fake "consent", into a client's
pipeline.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
from typing import Any, Optional

logger = logging.getLogger(__name__)

APP_SECRET_VAR = "META_APP_SECRET"
VERIFY_TOKEN_VAR = "META_WEBHOOK_VERIFY_TOKEN"
GRAPH_VERSION_VAR = "META_GRAPH_VERSION"
# Graph API versions expire about two years after release. Override with
# META_GRAPH_VERSION when Meta deprecates this one.
DEFAULT_GRAPH_VERSION = "v24.0"
_FETCH_FIELDS = "id,created_time,ad_id,form_id,field_data,custom_disclaimer_responses"


def verify_subscription(mode: str, token: str, challenge: str) -> Optional[str]:
    """The challenge to echo back, or None to refuse the handshake."""
    expected = os.getenv(VERIFY_TOKEN_VAR, "")
    if mode == "subscribe" and expected and token and hmac.compare_digest(token, expected):
        return challenge
    return None


def signature_valid(raw_body: bytes, header: str) -> bool:
    """True only when the body carries a valid X-Hub-Signature-256 from our app."""
    secret = os.getenv(APP_SECRET_VAR, "")
    if not secret:
        logger.error("[META] META_APP_SECRET not set — refusing an unverifiable lead webhook.")
        return False
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header[len("sha256="):], expected)


def parse_webhook(payload: Any) -> list[dict]:
    """Every leadgen notification in a webhook body, as {leadgen_id, page_id,
    form_id, ad_id, created_time}. Anything else is ignored."""
    out: list[dict] = []
    if not isinstance(payload, dict) or payload.get("object") != "page":
        return out
    for entry in payload.get("entry") or []:
        if not isinstance(entry, dict):
            continue
        for change in entry.get("changes") or []:
            if not isinstance(change, dict) or change.get("field") != "leadgen":
                continue
            value = change.get("value") or {}
            leadgen_id = str(value.get("leadgen_id") or "").strip()
            if not leadgen_id:
                continue
            out.append({
                "leadgen_id": leadgen_id,
                "page_id": str(value.get("page_id") or entry.get("id") or ""),
                "form_id": str(value.get("form_id") or ""),
                "ad_id": str(value.get("ad_id") or ""),
                "created_time": str(value.get("created_time") or ""),
            })
    return out


def page_token_for(page_id: str) -> str:
    """The Page access token for this client Page, from the environment.

    One env var per Page (META_PAGE_TOKEN_<page id>). A token is a credential:
    it is never stored in the DB, the repo or the client's settings row.
    """
    if not re.fullmatch(r"\d{3,30}", page_id or ""):
        return ""
    return os.getenv(f"META_PAGE_TOKEN_{page_id}", "")


async def fetch_lead(leadgen_id: str, page_id: str, http_get=None) -> Optional[dict]:
    """The lead's answers from the Graph API, or None when they can't be read.

    `http_get` is injectable for tests: an async callable (url, params) -> dict.
    """
    token = page_token_for(page_id)
    if not token:
        logger.warning(f"[META] No Page token for page {page_id}; lead {leadgen_id} "
                       f"can't be read; the owner is told to open it in Leads Center.")
        return None
    if not re.fullmatch(r"\d{3,30}", leadgen_id or ""):
        return None
    version = os.getenv(GRAPH_VERSION_VAR, DEFAULT_GRAPH_VERSION)
    url = f"https://graph.facebook.com/{version}/{leadgen_id}"
    params = {"fields": _FETCH_FIELDS, "access_token": token}
    try:
        if http_get is None:
            import httpx
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, params=params)
                if resp.status_code != 200:
                    logger.error(f"[META] Lead fetch failed for {leadgen_id}: HTTP {resp.status_code}")
                    return None
                return resp.json()
        return await http_get(url, params)
    except Exception as e:
        logger.error(f"[META] Lead fetch failed for {leadgen_id}: {type(e).__name__}")
        return None


def answers_from_graph(lead: dict) -> dict:
    """field_data -> {question key: answer}. Multi-select answers are joined."""
    out: dict = {}
    for item in (lead or {}).get("field_data") or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        values = item.get("values") or []
        if name:
            out[name] = ", ".join(str(v) for v in values if v is not None)
    return out


def consent_from_graph(lead: dict) -> list[dict]:
    """custom_disclaimer_responses as [{key, checked}], kept verbatim-ish."""
    out = []
    for item in (lead or {}).get("custom_disclaimer_responses") or []:
        if not isinstance(item, dict):
            continue
        raw = item.get("is_checked")
        checked = str(raw).strip().lower() in ("1", "true", "yes")
        out.append({"key": str(item.get("checkbox_key") or ""), "checked": checked,
                    "raw": str(raw)})
    return out
