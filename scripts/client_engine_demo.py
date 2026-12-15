#!/usr/bin/env python3
"""Run the Client Engine demo on fictional sample data (ADR-0029).

Offline and self-contained: an in-memory database, a fixed clock, no network,
no production config. Safe to run anywhere.

    python scripts/client_engine_demo.py                 # report + owner alerts as text
    python scripts/client_engine_demo.py --html demo.html  # also write the client report page
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.client_engine import demo, report  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--html", help="write the client-facing report page to this file")
    ap.add_argument("--spend", type=float, default=None,
                    help="optional ad spend to show cost per lead (sample figure only)")
    ap.add_argument("--quiet-alerts", action="store_true", help="skip the owner alerts")
    args = ap.parse_args()

    out = demo.run_demo_sync(spend=args.spend)
    print(report.to_text(out["report"]))
    if not args.quiet_alerts:
        print("\nWhat the owner's phone receives for each lead:\n")
        for alert in out["alerts"]:
            print(alert)
            print("-" * 60)
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(report.to_html(out["report"]))
        print(f"\nReport page written to {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
