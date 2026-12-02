#!/usr/bin/env python3
"""PreToolUse gate: anything that publishes, sends, schedules or deletes
outside the repo must be confirmed by Mark in a permission prompt.

Why (ADR-0027): the rule "every post or send needs Mark's explicit yes" lived
only in prose (CLAUDE.md). A prompt-only rule can be talked around; this hook
makes it deterministic. It never blocks reads, and it never denies: it returns
"ask", so Mark sees the exact tool call and decides.

Stdlib only. Fails open to "ask" (never to silent allow) on bad input.
"""
import json
import re
import sys

# Tool names that are always outward-facing.
ALWAYS_ASK = re.compile(
    r"(createScheduledPost|updateScheduledPost|sendScheduledPostForReview"
    r"|createScheduledPostForReview|Gmail__(send|reply|forward)"
    r"|Google_Calendar__(create|update|delete)_event|Google_Drive__(share|trash)"
    r"|Make__(scenarios_(activate|run|update|create|delete)|hooks_(create|update|delete))"
    r"|delete_trigger|create_trigger|update_trigger)",
    re.I,
)
# Composio / Firecrawl action slugs that write to the outside world.
WRITE_SLUG = re.compile(
    r"(CREATE|SEND|PUBLISH|POST|DELETE|UPDATE|REPLY|COMMENT|UPLOAD|SCHEDULE|"
    r"ARCHIVE|INVITE|SHARE|TRASH|REMOVE|DM|MESSAGE)",
)
READ_SLUG = re.compile(r"_(GET|LIST|SEARCH|FETCH|READ|FIND|RETRIEVE)(_|$)")


def decide(event: dict) -> str | None:
    name = event.get("tool_name", "")
    tin = event.get("tool_input") or {}
    if ALWAYS_ASK.search(name):
        return f"{name} publishes, sends or changes something outside the repo."
    if name.endswith("COMPOSIO_MULTI_EXECUTE_TOOL"):
        slugs = [t.get("tool_slug", "") for t in tin.get("tools", []) if isinstance(t, dict)]
        risky = [s for s in slugs if WRITE_SLUG.search(s) and not READ_SLUG.search(s)]
        if risky:
            return "Composio write action(s): " + ", ".join(risky)
    return None


def main() -> None:
    try:
        event = json.load(sys.stdin)
        reason = decide(event)
    except Exception as exc:  # noqa: BLE001 - never allow silently on bad input
        reason = f"outbound gate could not parse the call ({exc}); confirm by hand."
    if reason:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": "OROVA outbound gate (ADR-0027): " + reason
                + " Mark approves every post, send, schedule and delete.",
            }
        }))
    sys.exit(0)


if __name__ == "__main__":
    main()
