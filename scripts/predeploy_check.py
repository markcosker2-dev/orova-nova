#!/usr/bin/env python3
"""Pre-merge backup check: is it safe to deploy Nova right now?

Every merge to main redeploys Nova, and Render's free disk is wiped on deploy,
so the database survives only through the newest Drive backup. This reads the
PUBLIC /health endpoint (no dashboard key needed) and passes only when:

  * the live service reports a Drive backup confirmed within --max-age minutes
    (default 90; the backup lane runs hourly), and
  * the live boot is not DEGRADED (a failed restore whose good backup is being
    protected; deploying on top of that would compound the problem).

Exit 0 = safe to merge, 1 = not safe, 2 = could not tell (treat as not safe).
For the freshest possible snapshot, send /backup to Nova in Telegram first.

    python scripts/predeploy_check.py [--url https://orova-nova.onrender.com]
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

DEFAULT_URL = os.getenv("RENDER_EXTERNAL_URL") or "https://orova-nova.onrender.com"


def evaluate(health: dict, max_age_min: float, now: datetime | None = None) -> tuple[int, str]:
    """Pure decision on a /health payload. Returns (exit_code, reason)."""
    now = now or datetime.now(timezone.utc)
    backup = health.get("backup")
    if not isinstance(backup, dict):
        return 2, "live /health has no backup status (is the deploy older than this check?)"
    if backup.get("degraded"):
        return 1, ("live boot is DEGRADED: it failed to restore the Drive backup and is "
                   "protecting it. Fix that (/restore) before deploying anything.")
    stamp = backup.get("last_verified_at") or backup.get("last_ok_at")
    if not stamp:
        return 1, "no Drive backup has been confirmed since the last boot. Send /backup first."
    try:
        when = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return 2, f"unreadable backup timestamp {stamp!r}"
    age = (now - when).total_seconds() / 60
    if backup.get("last_attempt_ok") is False:
        return 1, f"the most recent backup attempt FAILED (last good one {age:.0f} min ago)."
    if age > max_age_min:
        return 1, f"last confirmed backup is {age:.0f} min old (limit {max_age_min:.0f}). Send /backup first."
    return 0, f"backup confirmed {age:.0f} min ago, boot healthy. Safe to merge."


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--max-age", type=float, default=90.0, help="minutes")
    args = ap.parse_args()
    try:
        with urllib.request.urlopen(args.url.rstrip("/") + "/health", timeout=60) as r:  # noqa: S310
            health = json.loads(r.read().decode())
    except Exception as e:
        print(f"UNKNOWN: could not read /health ({e})")
        return 2
    code, reason = evaluate(health, args.max_age)
    print(("SAFE: " if code == 0 else "NOT SAFE: " if code == 1 else "UNKNOWN: ") + reason)
    print(f"build {health.get('build')}, status {health.get('status')}")
    return code


if __name__ == "__main__":
    sys.exit(main())
