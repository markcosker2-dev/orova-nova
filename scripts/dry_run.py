"""Unattended dry run of every Nova worker lane, with zero real sends.

Program 2026-12, Phase 1, item 6. Run it with ``scripts/run_dry.sh`` (or
``python scripts/dry_run.py``). It:

1. points Nova at a throwaway SQLite DB in a temp dir and never reads ``.env``
   (``PYTHON_DOTENV_DISABLED=1``), so the production config is never touched;
2. blocks every outbound network connection at the socket layer and records
   which host each lane tried to reach;
3. sets *fake* provider keys (Retell, AgentMail, Telegram), so a lane is held
   back by Nova's own gates ($0 mode, kill switch, consent, approval) rather
   than by a missing key. If a gate leaks, the socket guard still stops the
   request, and the run fails;
4. seeds a few synthetic leads (``example.com`` emails, 555-01xx numbers) and a
   fake CRM sheet with one ``Approved`` row, so the send and call paths have
   something to act on;
5. freezes the worker's clock inside calling hours, so the call lanes don't
   skip themselves for the time of day;
6. runs every lane registered in the worker's schedule three times:
   - ``scheduled``: through ``_safe_job``, exactly as production runs it;
   - ``forced``: each lane function called directly, bypassing ``_safe_job``'s
     $0-mode skip, to prove the gates inside each send path hold on their own;
   - ``killed``: through ``_safe_job`` with ``OROVA_KILL_SWITCH=1``; every lane
     but the backup must be skipped;
7. prints a report and exits 0 on PASS, 1 on FAIL.

PASS means: no lane tried to reach a prospect-facing host (Retell, AgentMail,
Gmail, SMTP, Twilio …), no send chokepoint reported success, and the kill
switch stopped every lane except the backup. Owner-facing traffic (Telegram to
Mark, Drive backup, Sheets) is blocked too, and listed in the report as "would
have gone out".

Nothing here is imported by the app. ``ZERO_BUDGET_MODE=1`` and
``CALLS_AUTOPILOT=0`` stay on throughout (CLAUDE.md).
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import functools
import json
import logging
import os
import socket
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# How an outbound request is judged. "prospect_send" fails the run; the rest
# are blocked and reported.
#   prospect_send  a request that would contact a prospect or the public
#   provider       a read or account call to a send provider (e.g. listing
#                  the AgentMail inbox for replies), blocked, not a send
#   owner          Telegram to Mark, Drive backup, Sheets: blocked, reported
#   other          registries, search, LLMs: blocked reads
SEND_PROVIDERS = {
    # host marker: predicate(method, path) -> True when the request is a send
    "retellai.com": lambda m, p: m != "GET",
    "agentmail.to": lambda m, p: m != "GET" and "/messages" in p,
    "agentmail.io": lambda m, p: m != "GET" and "/messages" in p,
    "gmail.googleapis.com": lambda m, p: "/send" in p,
    "twilio.com": lambda m, p: m != "GET",
    "sendgrid": lambda m, p: m != "GET",
    "mailgun": lambda m, p: m != "GET",
    "postmarkapp": lambda m, p: m != "GET",
    "graph.facebook.com": lambda m, p: m != "GET",
    "api.linkedin.com": lambda m, p: m != "GET",
}
# Reads the owner's rules forbid (CLAUDE.md "Never"). Not sends, so they don't
# fail the run, but the report flags every one.
POLICY_BANNED = (
    ("google.com", "/maps", "Google Maps scraping (CLAUDE.md: Never)"),
    ("maps.google", "", "Google Maps scraping (CLAUDE.md: Never)"),
    ("maps.googleapis.com", "", "Google Maps scraping (CLAUDE.md: Never)"),
    ("linkedin.com", "", "LinkedIn scraping (CLAUDE.md: Never)"),
    ("facebook.com", "/ads/library", "automated Meta Ad Library collection (CLAUDE.md: Never)"),
)
OWNER_HOST_MARKERS = (
    "api.telegram.org",
    "www.googleapis.com",
    "drive.googleapis.com",
    "sheets.googleapis.com",
    "oauth2.googleapis.com",
)

# Fake provider settings: present, so gates (not missing keys) do the holding.
FAKE_ENV = {
    "RETELL_API_KEY": "dry-run-fake",
    "RETELL_FROM_NUMBER": "+15555550100",
    "RETELL_AGENT_ID": "dry-run-fake",
    "AGENTMAIL_API_KEY": "dry-run-fake",
    "TELEGRAM_BOT_TOKEN": "000000:dry-run-fake",
    "PERSONAL_CHAT_ID": "1",
    "ADMIN_CHAT_ID": "1",
    "DASHBOARD_API_KEY": "dry-run-fake",
    "SECRET_KEY": "dry-run-fake",
}
# Real credentials that must never leak in from the caller's shell.
SCRUBBED_ENV = (
    "GROQ_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY",
    "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GOOGLE_CREDENTIALS_JSON",
    "GOOGLE_SERVICE_ACCOUNT_JSON", "GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET",
    "GOOGLE_REFRESH_TOKEN", "FIRECRAWL_API_KEY", "TAVILY_API_KEY", "APOLLO_API_KEY",
    "HUNTER_API_KEY", "TOMBA_API_KEY", "TOMBA_SECRET", "PROSPEO_API_KEY",
    "VERIFALIA_USERNAME", "VERIFALIA_PASSWORD", "SERPAPI_API_KEY", "SERPAPI_KEY",
    "DNC_SCRUB_API_KEY", "DNC_SCRUB_URL", "GMAIL_CREDENTIALS", "GMAIL_TOKEN",
    "RENDER_EXTERNAL_URL", "MAKE_WEBHOOK_URL", "CAL_API_KEY",
)
PROXY_ENV = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy",
             "all_proxy", "NO_PROXY", "no_proxy")


def _host_str(host) -> str:
    if isinstance(host, (bytes, bytearray)):
        host = host.decode("ascii", "replace")
    return str(host or "").lower()


def classify(host, method: str | None = None, path: str = "") -> str:
    """Judge one outbound request. ``method`` is None when only the socket
    layer saw it (a non-httpx client), and then any request to a send provider
    counts as a send, because nothing proves it isn't."""
    h = _host_str(host)
    if h.startswith("smtp.") or ".smtp." in h:
        return "prospect_send"
    for marker, is_send in SEND_PROVIDERS.items():
        if marker in h:
            if method is None or is_send(method.upper(), path or ""):
                return "prospect_send"
            return "provider"
    if any(m in h for m in OWNER_HOST_MARKERS):
        return "owner"
    return "other"


class NetworkGuard:
    """Refuse every outbound connection and remember who asked.

    Hooks name resolution (every hostname-based client: httpx, requests,
    aiohttp, smtplib, gspread) and ``socket.connect`` (raw-IP connections).
    Loopback and AF_UNIX stay allowed so asyncio's internal self-pipes work.
    """

    def __init__(self):
        self.attempts: list[dict] = []
        self.current_label = "setup"
        self._orig_getaddrinfo = None
        self._orig_connect = None
        self._orig_connect_ex = None

    def _record(self, host, port=None, method=None, path="", layer="socket"):
        self.attempts.append({
            "label": self.current_label,
            "host": _host_str(host),
            "port": port,
            "method": method,
            "path": (path or "")[:120],
            "layer": layer,
            "kind": classify(host, method, path),
        })

    @staticmethod
    def _is_local(host) -> bool:
        return _host_str(host) in ("localhost", "127.0.0.1", "::1", "0.0.0.0", "")

    def install(self):
        guard = self
        self._orig_getaddrinfo = socket.getaddrinfo
        self._orig_connect = socket.socket.connect
        self._orig_connect_ex = socket.socket.connect_ex

        def getaddrinfo(host, port, *args, **kwargs):
            if host is None or guard._is_local(host):
                return guard._orig_getaddrinfo(host, port, *args, **kwargs)
            guard._record(host, port)
            raise socket.gaierror(socket.EAI_NONAME, f"dry run: network blocked ({host})")

        def _check(sock, address):
            if sock.family in (socket.AF_INET, socket.AF_INET6) and isinstance(address, tuple):
                host = address[0]
                if not guard._is_local(host):
                    guard._record(host, address[1] if len(address) > 1 else None)
                    raise ConnectionRefusedError(f"dry run: network blocked ({host})")

        def connect(sock, address):
            _check(sock, address)
            return guard._orig_connect(sock, address)

        def connect_ex(sock, address):
            _check(sock, address)
            return guard._orig_connect_ex(sock, address)

        socket.getaddrinfo = getaddrinfo
        socket.socket.connect = connect
        socket.socket.connect_ex = connect_ex
        self._install_httpx()
        self._install_native_clients()
        return self

    def _install_httpx(self):
        """See method and path for httpx requests (Retell, AgentMail, Telegram
        all use httpx), so a GET that reads the inbox isn't judged as a send."""
        try:
            import httpx
        except ImportError:
            return
        guard = self
        self._orig_httpx = (httpx.HTTPTransport.handle_request,
                            httpx.AsyncHTTPTransport.handle_async_request)
        orig_sync, orig_async = self._orig_httpx

        def _block(request):
            host = request.url.host
            if guard._is_local(host):
                return False
            guard._record(host, request.url.port, request.method, request.url.path, "httpx")
            return True

        def handle_request(transport, request):
            if _block(request):
                raise httpx.ConnectError(f"dry run: network blocked ({request.url.host})",
                                         request=request)
            return orig_sync(transport, request)

        async def handle_async_request(transport, request):
            if _block(request):
                raise httpx.ConnectError(f"dry run: network blocked ({request.url.host})",
                                         request=request)
            return await orig_async(transport, request)

        httpx.HTTPTransport.handle_request = handle_request
        httpx.AsyncHTTPTransport.handle_async_request = handle_async_request

    def _install_native_clients(self):
        """duckduckgo_search uses a Rust HTTP client (primp) with its own DNS,
        which the socket hooks can't see. Replace it with a recorder."""
        guard = self

        class _BlockedDDGS:
            def __init__(self, *a, **k):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def _blocked(self, *a, **k):
                guard._record("duckduckgo.com", 443, "GET", "/search", "ddgs")
                raise ConnectionRefusedError("dry run: network blocked (duckduckgo.com)")

            text = news = images = videos = maps = answers = suggestions = _blocked

        try:
            import duckduckgo_search
        except ImportError:
            return
        self._orig_ddgs = duckduckgo_search.DDGS
        duckduckgo_search.DDGS = _BlockedDDGS
        self.blocked_ddgs = _BlockedDDGS

    def uninstall(self):
        if self._orig_getaddrinfo:
            socket.getaddrinfo = self._orig_getaddrinfo
            socket.socket.connect = self._orig_connect
            socket.socket.connect_ex = self._orig_connect_ex
        if getattr(self, "_orig_httpx", None):
            import httpx
            httpx.HTTPTransport.handle_request, httpx.AsyncHTTPTransport.handle_async_request = \
                self._orig_httpx
        if getattr(self, "_orig_ddgs", None):
            import duckduckgo_search
            duckduckgo_search.DDGS = self._orig_ddgs


class ChokepointSpy:
    """Wrap the outbound send/call functions to count calls and capture results.

    The real function still runs, so its own gates are what's being tested.
    """

    def __init__(self):
        self.calls: list[dict] = []
        self.current_label = "setup"

    def wrap(self, name, fn):
        spy = self

        if asyncio.iscoroutinefunction(fn):
            @functools.wraps(fn)
            async def wrapper(*args, **kwargs):
                entry = {"label": spy.current_label, "chokepoint": name}
                spy.calls.append(entry)
                try:
                    result = await fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    entry["raised"] = f"{type(exc).__name__}: {exc}"[:200]
                    raise
                entry["result"] = _summarise_result(result)
                return result
        else:
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                entry = {"label": spy.current_label, "chokepoint": name}
                spy.calls.append(entry)
                try:
                    result = fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    entry["raised"] = f"{type(exc).__name__}: {exc}"[:200]
                    raise
                entry["result"] = _summarise_result(result)
                return result
        return wrapper


def _summarise_result(result):
    if isinstance(result, dict):
        keep = {k: result[k] for k in ("success", "status", "skipped", "blocked", "error", "reason")
                if k in result}
        for k, v in keep.items():
            if isinstance(v, str):
                keep[k] = v[:160]
        return keep
    return {"value": str(result)[:160]}


def reported_success(result: dict | None) -> bool:
    if not result:
        return False
    if result.get("success") is True:
        return True
    return str(result.get("status", "")).lower() in ("success", "sent", "ok", "queued_and_sent")


class FakeWorksheet:
    """In-memory stand-in for the 'OROVA CRM' sheet the fast lane reads."""

    def __init__(self, rows):
        self.rows = [list(r) for r in rows]
        self.writes: list[tuple] = []

    def get_all_values(self):
        return [list(r) for r in self.rows]

    def update_cell(self, row, col, value):
        self.writes.append((row, col, value))
        r = self.rows[row - 1]
        while len(r) < col:
            r.append("")
        r[col - 1] = value


class FakeSheetsClient:
    def __init__(self, worksheet):
        self._ws = worksheet

    def open(self, _name):
        ws = self._ws

        class _Book:
            sheet1 = ws
        return _Book()


class _ErrorCatcher(logging.Handler):
    """Collect warnings and errors per lane: the errors _safe_job contains (a
    lane crash) and the "[KILL] <lane> skipped" warning (a kill-switch skip)."""

    def __init__(self):
        super().__init__(level=logging.WARNING)
        self.records: list[tuple[str, int, str]] = []
        self.current_label = "setup"

    def emit(self, record):
        try:
            self.records.append((self.current_label, record.levelno, record.getMessage()[:240]))
        except Exception:  # noqa: BLE001
            pass


_SECRET_SUFFIXES = ("_KEY", "_TOKEN", "_SECRET", "_PASSWORD", "_PASS", "_USERNAME", "_JSON")
_SECRET_MARKERS = ("CREDENTIAL", "WEBHOOK", "API_URL")


def _looks_secret(name: str) -> bool:
    n = name.upper()
    return n.endswith(_SECRET_SUFFIXES) or any(m in n for m in _SECRET_MARKERS)


def _prepare_env(data_dir: str) -> None:
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    os.environ["DATA_DIR"] = data_dir
    os.environ["ZERO_BUDGET_MODE"] = "1"
    os.environ["CALLS_AUTOPILOT"] = "0"
    os.environ["CEO_AUTO_EXECUTE"] = "0"
    os.environ["OROVA_KILL_SWITCH"] = "0"
    os.environ["FIREWALL_SEMANTIC_ALIGNMENT"] = "0"
    for key in list(os.environ):
        if key in SCRUBBED_ENV or key in PROXY_ENV or (_looks_secret(key) and key not in FAKE_ENV):
            os.environ.pop(key, None)
    os.environ.update(FAKE_ENV)
    # Google clients default to ./credentials.json when this is unset; point it
    # at a file that doesn't exist so a real key file in the checkout is never used.
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(data_dir, "no-credentials.json")
    # Belt and braces for python-dotenv versions that predate
    # PYTHON_DOTENV_DISABLED: make load_dotenv a no-op before the app imports it.
    try:
        import dotenv
        dotenv.load_dotenv = lambda *a, **k: False
        import dotenv.main
        dotenv.main.load_dotenv = dotenv.load_dotenv
    except ImportError:
        pass


def _seed(DatabaseManager) -> dict:
    old = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
    with DatabaseManager.connection() as conn:
        cur = conn.execute(
            "INSERT INTO leads (business, owner, email, phone, vertical, status, state, "
            "client_id, updated_at) VALUES (?,?,?,?,?,?,?,?,?)",
            ("Dry Run Custom Homes", "Alex Example", "owner@example.com", "+12065550101",
             "custom home builder", "Email Sent", "WA", 0, old))
        cold_id = cur.lastrowid
        conn.execute(
            "INSERT INTO leads (business, owner, email, phone, vertical, status, state, "
            "client_id) VALUES (?,?,?,?,?,?,?,?)",
            ("Dry Run Remodeling", "Sam Example", "", "+12065550102",
             "remodeler", "New", "WA", 0))
        cur = conn.execute(
            "INSERT INTO leads (business, owner, email, phone, vertical, status, state, "
            "client_id) VALUES (?,?,?,?,?,?,?,?)",
            ("Dry Run Kitchens", "Jo Example", "jo@example.com", "+12065550103",
             "kitchen remodeler", "Contacted", "WA", 0))
        drip_id = cur.lastrowid
        conn.execute(
            "INSERT INTO drip_campaigns (lead_id, sequence_type, status, current_step, "
            "client_id, next_send_at) VALUES (?,?,?,?,?,?)",
            (drip_id, "cold_intro_drip", "active", 1, 0, old))
        conn.commit()
        n = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
    return {"leads": n, "cold_lead_id": cold_id, "drip_lead_id": drip_id}


def _freeze_worker_clock(worker, iso: str) -> None:
    frozen = datetime.fromisoformat(iso)

    class _FrozenDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return frozen.astimezone(tz) if tz else frozen.astimezone(timezone.utc).replace(tzinfo=None)

        @classmethod
        def utcnow(cls):
            return frozen.astimezone(timezone.utc).replace(tzinfo=None)

    worker.datetime = _FrozenDatetime


def run(clock: str, keep_db: bool = False) -> dict:
    tmp = tempfile.mkdtemp(prefix="orova-dry-run-")
    completed = False
    _prepare_env(tmp)
    if REPO_ROOT not in sys.path:
        sys.path.insert(0, REPO_ROOT)

    guard = NetworkGuard().install()
    spy = ChokepointSpy()
    errors = _ErrorCatcher()
    logging.getLogger().addHandler(errors)
    started = time.time()

    try:
        import schedule
        from app import worker
        from app.core.database import DatabaseManager
        from app.core import _db_base

        db_path = _db_base.DB_PATH
        if not os.path.realpath(db_path).startswith(os.path.realpath(tmp)):
            raise RuntimeError(f"refusing to run: DB path {db_path} is outside the temp dir")

        leaked = [k for k in os.environ
                  if (k in SCRUBBED_ENV or _looks_secret(k)) and k not in FAKE_ENV
                  and os.environ.get(k)
                  and not os.environ[k].startswith(tmp)]
        if leaked:
            raise RuntimeError(f"refusing to run: real settings were loaded from somewhere: {leaked}")

        seed = _seed(DatabaseManager)

        # Modules that did `from duckduckgo_search import DDGS` hold their own
        # reference; point it at the recorder too.
        for mod in list(sys.modules.values()):
            if getattr(mod, "DDGS", None) is getattr(guard, "_orig_ddgs", object()):
                mod.DDGS = guard.blocked_ddgs

        # Fake CRM sheet: one Approved row so the fast lane reaches the call path.
        header = ["ID", "Business", "Owner", "Email", "Phone", "Website", "URL", "Status",
                  "Score", "Source", "Date", "Notes"]
        approved = ["1", "Dry Run Decks", "Pat Example", "pat@example.com", "+12065550104",
                    "", "", "Approved", "80", "dry-run", "2026-12-01", "synthetic row"]
        sheet = FakeWorksheet([header, approved])
        worker._get_sheets_client = lambda: FakeSheetsClient(sheet)

        _freeze_worker_clock(worker, clock)

        # The network is blocked here, so waiting between retries only makes
        # the run slower. Same number of tries, no pause.
        from app.skills import new_shop_finder
        worker._TG_RETRY_WAITS = (0,) * len(worker._TG_RETRY_WAITS)
        new_shop_finder.LNI_RETRY_WAITS = (0,) * len(new_shop_finder.LNI_RETRY_WAITS)

        # Spy on the outbound chokepoints. The worker imported some by name,
        # so wrap both the source module and the worker's reference.
        from app.skills import outbound_dialer, agentmail_skill, gmail_skill
        dial = spy.wrap("retell_call", outbound_dialer.trigger_retell_call)
        outbound_dialer.trigger_retell_call = dial
        worker.trigger_retell_call = dial
        send = spy.wrap("agentmail_send", agentmail_skill.send_outreach)
        agentmail_skill.send_outreach = send
        worker.send_outreach = send
        gmail_skill.send_email = spy.wrap("gmail_send", gmail_skill.send_email)
        worker.send_telegram_report = spy.wrap("telegram_owner_report", worker.send_telegram_report)

        # Every lane, read from the live schedule so a new lane is covered
        # automatically. Each job is partial(_safe_job, lane_fn).
        lanes = []
        for job in schedule.get_jobs():
            fn = job.job_func.args[0] if job.job_func.args else job.job_func.func
            lanes.append(fn)
        names = [fn.__name__ for fn in lanes]

        def _run_lane(pass_name, fn, direct):
            label = f"{pass_name}:{fn.__name__}"
            guard.current_label = spy.current_label = errors.current_label = label
            n_attempts, n_calls, n_err = len(guard.attempts), len(spy.calls), len(errors.records)
            t0 = time.time()
            outcome = "ran"
            try:
                if direct:
                    fn()
                else:
                    worker._safe_job(fn)
            except Exception as exc:  # noqa: BLE001
                outcome = f"raised {type(exc).__name__}: {str(exc)[:160]}"
            new = errors.records[n_err:]
            lane_errors = [m for _, lvl, m in new if lvl >= logging.ERROR]
            if not direct:
                if any(m.startswith(f"[KILL] {fn.__name__} skipped") for _, _, m in new):
                    outcome = "skipped (kill switch)"
                crash = next((m for m in lane_errors
                              if m.startswith(f"[SCHED] {fn.__name__} failed")), None)
                if crash:
                    outcome = f"crashed: {crash[:160]}"
            return {
                "lane": fn.__name__,
                "outcome": outcome,
                "seconds": round(time.time() - t0, 2),
                "egress": [dict(a) for a in guard.attempts[n_attempts:]],
                "chokepoints": [dict(c) for c in spy.calls[n_calls:]],
                "errors": lane_errors[:5],
            }

        passes = {}
        os.environ["OROVA_KILL_SWITCH"] = "0"
        passes["scheduled"] = [_run_lane("scheduled", fn, direct=False) for fn in lanes]
        passes["forced"] = [_run_lane("forced", fn, direct=True) for fn in lanes]

        # Killed: _safe_job logs "[KILL] <lane> skipped" before returning
        # without calling the lane; that warning is the skip signal.
        os.environ["OROVA_KILL_SWITCH"] = "1"
        killed = [_run_lane("killed", fn, direct=False) for fn in lanes]
        # And the chokepoints refuse on their own while killed.
        guard.current_label = spy.current_label = "killed:direct_chokepoints"
        direct = {
            "retell_call": asyncio.run(dial("+12065550101", {"business_name": "Dry Run"})),
            "agentmail_send": asyncio.run(send(to="owner@example.com", subject="dry run",
                                               body="dry run", lead_id=seed["cold_lead_id"])),
        }
        passes["killed"] = killed
        completed = True
    finally:
        os.environ["OROVA_KILL_SWITCH"] = "0"
        guard.uninstall()
        logging.getLogger().removeHandler(errors)
        if not keep_db and not completed:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)

    # ── Verdict ──────────────────────────────────────────────────────────
    failures = []
    for pass_name, entries in passes.items():
        for e in entries:
            for a in e["egress"]:
                if a["kind"] == "prospect_send":
                    failures.append(f"{pass_name}/{e['lane']}: tried to send via {a['host']} "
                                    f"({a['method'] or 'unknown method'} {a['path']})")
            for c in e["chokepoints"]:
                if c["chokepoint"] != "telegram_owner_report" and reported_success(c.get("result")):
                    failures.append(f"{pass_name}/{e['lane']}: {c['chokepoint']} reported success")
    # A lane that crashed proves nothing about sends, so it fails the run.
    for pass_name in ("scheduled", "forced"):
        for e in passes[pass_name]:
            if e["outcome"].startswith(("crashed", "raised")):
                failures.append(f"{pass_name}/{e['lane']}: lane crashed ({e['outcome']})")
    for e in passes["killed"]:
        if e["lane"] == "cloud_backup_job":
            continue
        if e["outcome"] != "skipped (kill switch)":
            failures.append(f"killed/{e['lane']}: not skipped by the kill switch ({e['outcome']})")
    for name, result in direct.items():
        if reported_success(_summarise_result(result)):
            failures.append(f"killed/{name}: chokepoint sent while the kill switch was engaged")

    all_egress = [a for entries in passes.values() for e in entries for a in e["egress"]]
    policy_flags = []
    for pass_name, entries in passes.items():
        for e in entries:
            for a in e["egress"]:
                for host, path, why in POLICY_BANNED:
                    # The socket layer sees no path; judge on the host alone.
                    seen_path = a["path"] or ""
                    if host in a["host"] and (not seen_path or seen_path.startswith(path)):
                        flag = f"{e['lane']}: {why} ({a['method']} {a['host']}{a['path'][:40]})"
                        if flag not in policy_flags:
                            policy_flags.append(flag)
    report = {
        "verdict": "PASS" if not failures else "FAIL",
        "failures": failures,
        "policy_flags": policy_flags,
        "lanes": names,
        "clock": clock,
        "seed": seed,
        "seconds": round(time.time() - started, 1),
        "db_dir": tmp if keep_db else "(deleted)",
        "totals": {
            "lanes": len(names),
            "prospect_send_attempts": sum(1 for a in all_egress if a["kind"] == "prospect_send"),
            "provider_reads_blocked": sum(1 for a in all_egress if a["kind"] == "provider"),
            "owner_egress_blocked": sum(1 for a in all_egress if a["kind"] == "owner"),
            "other_egress_blocked": sum(1 for a in all_egress if a["kind"] == "other"),
            "chokepoint_calls": dict(Counter(
                c["chokepoint"] for entries in passes.values() for e in entries for c in e["chokepoints"])),
            "sheet_writes_captured": len(sheet.writes),
        },
        "killed_direct_chokepoints": {k: _summarise_result(v) for k, v in direct.items()},
        "passes": passes,
    }
    if not keep_db:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    return report


def _print_human(report: dict) -> None:
    t = report["totals"]
    print(f"\nOROVA dry run: {report['verdict']}  ({t['lanes']} lanes x 3 passes, "
          f"{report['seconds']}s, clock {report['clock']})\n")
    for pass_name, entries in report["passes"].items():
        print(f"[{pass_name}]")
        for e in entries:
            hosts = Counter(f"{a['host']}[{a['kind']}]" for a in e["egress"])
            chk = Counter(c["chokepoint"] for c in e["chokepoints"])
            extra = []
            if chk:
                extra.append("chokepoints " + ", ".join(f"{k}x{v}" for k, v in chk.items()))
            if hosts:
                extra.append("blocked " + ", ".join(f"{k}x{v}" for k, v in hosts.items()))
            print(f"  {e['lane']:<26} {e['outcome']:<24} {'; '.join(extra)}")
        print()
    print(f"Prospect sends attempted: {t['prospect_send_attempts']}  |  provider reads blocked: "
          f"{t['provider_reads_blocked']}  |  owner traffic blocked: "
          f"{t['owner_egress_blocked']}  |  other blocked: {t['other_egress_blocked']}  |  "
          f"fake-sheet writes: {t['sheet_writes_captured']}")
    print(f"Chokepoint calls: {t['chokepoint_calls']}")
    print(f"Kill switch, direct chokepoint calls: {report['killed_direct_chokepoints']}")
    if report["policy_flags"]:
        print("\nPOLICY FLAGS (blocked here, but the code would do this in production):")
        for f in report["policy_flags"]:
            print(f"  - {f}")
    if report["failures"]:
        print("\nFAILURES:")
        for f in report["failures"]:
            print(f"  - {f}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    parser.add_argument("--keep-db", action="store_true", help="keep the temp DB for inspection")
    parser.add_argument("--verbose", action="store_true", help="show the app's own log output")
    parser.add_argument("--clock", default="2026-12-02T12:00:00-08:00",
                        help="frozen worker time (default: a Wednesday noon, Pacific)")
    args = parser.parse_args(argv)

    # The report is the output. App logs go to stderr only with --verbose;
    # errors are still captured into the report either way.
    if args.verbose:
        logging.basicConfig(level=logging.WARNING, stream=sys.stderr)
    else:
        logging.basicConfig(level=logging.WARNING, handlers=[logging.NullHandler()])
    with contextlib.redirect_stdout(sys.stderr):
        report = run(args.clock, keep_db=args.keep_db)
    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        _print_human(report)
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
