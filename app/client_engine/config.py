"""Per-client settings for the Client Engine.

Stored as JSON in `clients.engine_config` (one canonical owner: the client's
row). Every field has a safe default, so a half-configured client degrades to
"draft a reply for a person to send", never to an automated contact.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

# Federal TCPA rules allow 8am-9pm in the called party's local time; several
# states are narrower (some stop at 8pm). The default window sits inside all of
# them. A client may narrow it further, never widen it past 8-21.
DEFAULT_CONTACT_START_HOUR = 9
DEFAULT_CONTACT_END_HOUR = 20
_MIN_START_HOUR = 8
_MAX_END_HOUR = 21


@dataclass
class ClientConfig:
    client_id: int = 0
    business_name: str = ""          # the name the lead saw on the ad / form
    timezone: str = "America/Los_Angeles"
    meta_page_id: str = ""           # routes a Meta webhook to this client
    service_zips: list = field(default_factory=list)   # empty = not screened
    # County or town names, for forms that ask "Is the project in X or Y?".
    # Meta bans ZIP, city and address questions on US Housing lead forms, so
    # those clients use this and leave service_zips empty.
    service_areas: list = field(default_factory=list)
    job_types: list = field(default_factory=list)      # jobs the client wants
    min_budget: int = 0              # 0 = no floor
    require_budget_for_hot: bool = True
    # How soon a job must start to be rated hot. 90 days unless the client's
    # work is planned further out (custom homes).
    hot_window_days: int = 90
    booking_url: str = ""            # the client's own booking page, if any
    contact_start_hour: int = DEFAULT_CONTACT_START_HOUR
    contact_end_hour: int = DEFAULT_CONTACT_END_HOUR
    # The Instant Form's optional consent checkbox (09-first-client-delivery §2).
    # Its key as Meta reports it in custom_disclaimer_responses, and the version
    # label of the exact wording shown, so the consent can be produced later.
    consent_checkbox_key: str = ""
    consent_text_version: str = ""
    # Which automated channels exist for this client. Empty in v1: no SMS
    # provider, no 10DLC registration, no AI calling for clients yet.
    auto_channels: list = field(default_factory=list)
    field_map: dict = field(default_factory=dict)      # our name -> form key

    def contact_window(self) -> tuple[int, int]:
        start = max(_MIN_START_HOUR, int(self.contact_start_hour or DEFAULT_CONTACT_START_HOUR))
        end = min(_MAX_END_HOUR, int(self.contact_end_hour or DEFAULT_CONTACT_END_HOUR))
        if end <= start:
            start, end = DEFAULT_CONTACT_START_HOUR, DEFAULT_CONTACT_END_HOUR
        return start, end

    def to_json(self) -> str:
        data = asdict(self)
        data.pop("client_id", None)
        data.pop("business_name", None)
        return json.dumps(data, ensure_ascii=False)

    @classmethod
    def from_row(cls, client_id: int, business_name: str, raw: Any) -> "ClientConfig":
        try:
            data = json.loads(raw) if isinstance(raw, str) and raw.strip() else (raw or {})
        except (TypeError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        known.pop("client_id", None)
        known.pop("business_name", None)
        cfg = cls(client_id=int(client_id or 0), business_name=business_name or "", **known)
        cfg.service_zips = [str(z).strip()[:5] for z in (cfg.service_zips or []) if str(z).strip()]
        cfg.service_areas = [str(a).strip().lower() for a in (cfg.service_areas or []) if str(a).strip()]
        cfg.job_types = [str(j).strip().lower() for j in (cfg.job_types or []) if str(j).strip()]
        try:
            cfg.hot_window_days = min(730, max(30, int(cfg.hot_window_days)))
        except (TypeError, ValueError):
            cfg.hot_window_days = 90
        cfg.auto_channels = [str(c).strip().lower() for c in (cfg.auto_channels or [])]
        return cfg
