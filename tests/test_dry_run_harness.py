"""The dry-run harness (scripts/dry_run.py) proves every worker lane runs with
zero real sends. Program 2026-12, Phase 1 acceptance: "run_dry.sh completes end
to end with zero external sends (stub call counts asserted in a test)".

The full run happens in a subprocess: the harness sets DATA_DIR and blocks the
network before Nova is imported, which can't be undone inside this process.
"""
import importlib.util
import json
import os
import subprocess
import sys

import httpx
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "dry_run.py")

EXPECTED_LANES = {
    "fast_lane_job", "slow_lane_job", "reply_and_drip_check_job", "cold_escalation_job",
    "phone_first_job", "cloud_backup_job", "ceo_brain_job", "health_check_job",
    "self_improvement_job", "sequence_drip_job",
}


def _load_harness():
    spec = importlib.util.spec_from_file_location("dry_run_harness", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def report():
    env = {k: v for k, v in os.environ.items()
           if k not in ("ZERO_BUDGET_MODE", "CEO_AUTO_EXECUTE")}
    proc = subprocess.run(  # noqa: S603 - fixed argv: this interpreter, a repo script
        [sys.executable, SCRIPT, "--json"], cwd=ROOT, env=env,
        capture_output=True, text=True, timeout=300)
    assert proc.stdout, proc.stderr[-2000:]
    data = json.loads(proc.stdout)
    data["_returncode"] = proc.returncode
    return data


def test_dry_run_passes(report):
    assert report["verdict"] == "PASS", report["failures"]
    assert report["_returncode"] == 0


def test_every_scheduled_lane_is_exercised(report):
    # Lanes come from the live schedule, so a new lane joins automatically;
    # this pins that today's ten are all there.
    assert EXPECTED_LANES <= set(report["lanes"])
    for entries in report["passes"].values():
        assert {e["lane"] for e in entries} == set(report["lanes"])


def test_zero_prospect_sends(report):
    assert report["totals"]["prospect_send_attempts"] == 0
    for entries in report["passes"].values():
        for e in entries:
            for c in e["chokepoints"]:
                if c["chokepoint"] != "telegram_owner_report":
                    result = c.get("result") or {}
                    assert result.get("success") is not True, c
                    assert str(result.get("status", "")).lower() != "success", c


def test_forced_pass_reaches_the_send_paths(report):
    # Without this, a lane that crashed early would "pass" by sending nothing.
    # The forced pass must reach the call and email chokepoints and be refused
    # by their own gates.
    calls = report["totals"]["chokepoint_calls"]
    assert calls.get("retell_call", 0) >= 1
    assert calls.get("agentmail_send", 0) >= 1


def test_kill_switch_stops_every_lane_but_backup(report):
    for e in report["passes"]["killed"]:
        if e["lane"] == "cloud_backup_job":
            continue
        assert e["outcome"] == "skipped (kill switch)", e
        assert not e["egress"] and not e["chokepoints"], e
    for result in report["killed_direct_chokepoints"].values():
        assert result.get("skipped") is True


@pytest.mark.parametrize("host,method,path,kind", [
    ("api.retellai.com", "POST", "/v2/create-phone-call", "prospect_send"),
    ("api.agentmail.to", "POST", "/v0/inboxes/x/messages/send", "prospect_send"),
    ("api.agentmail.to", "GET", "/v0/inboxes", "provider"),
    ("smtp.gmail.com", None, "", "prospect_send"),
    ("api.retellai.com", None, "", "prospect_send"),   # socket-only: assume the worst
    ("api.telegram.org", "POST", "/botX/sendMessage", "owner"),
    (b"api.telegram.org", None, "", "owner"),
    ("secure.lni.wa.gov", "GET", "/", "other"),
])
def test_classification(host, method, path, kind):
    assert _load_harness().classify(host, method, path) == kind


def test_guard_blocks_and_records_a_leaked_send():
    harness = _load_harness()
    guard = harness.NetworkGuard().install()
    try:
        with pytest.raises(httpx.ConnectError):
            httpx.post("https://api.retellai.com/v2/create-phone-call", json={})
        import socket
        with pytest.raises(socket.gaierror):
            socket.getaddrinfo("smtp.example.com", 25)
    finally:
        guard.uninstall()
    kinds = [a["kind"] for a in guard.attempts]
    assert kinds == ["prospect_send", "prospect_send"]


@pytest.mark.parametrize("name,secret", [
    ("YELP_API_KEY", True), ("GOOGLE_APPLICATION_CREDENTIALS", True),
    ("TELEGRAM_WEBHOOK_SECRET", True), ("VERIFALIA_PASSWORD", True),
    ("GOOGLE_SERVICE_ACCOUNT_JSON", True), ("PATH", False), ("HOME", False),
    ("ZERO_BUDGET_MODE", False),
])
def test_real_credentials_are_scrubbed_by_pattern(name, secret):
    assert _load_harness()._looks_secret(name) is secret


def test_no_lane_crashed(report):
    for pass_name in ("scheduled", "forced"):
        for e in report["passes"][pass_name]:
            assert e["outcome"] == "ran", (pass_name, e)
