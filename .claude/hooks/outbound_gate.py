#!/usr/bin/env python3
"""PreToolUse gate: anything that publishes, sends, schedules, spends, deletes
or deploys outside the repo must be confirmed by Mark in a permission prompt.

Why (ADR-0027): the rule "every post or send needs Mark's explicit yes" lived
only in prose (CLAUDE.md). A prompt-only rule can be talked around; this hook
makes it deterministic. It never blocks reads, and it never denies: it returns
"ask", so Mark sees the exact tool call and decides.

How it decides (B-07, 2 Jan 2027 audit: a list of tool names goes stale and
missed Buffer, Meta ads, Render and Apollo):
  * MCP tools are judged by the verb in the tool's name, so a connector that is
    new or registered under an opaque id is still covered.
  * Connectors that reach the public, prospects, money or production (GUARDED)
    fail closed: anything not recognisably a read asks.
  * Shell commands ask only when they deploy: a push or merge into main, or a
    write to Render. Everyday git, test and gh commands pass.

It is a guard against mistakes, not a sandbox. Not seen here: clicks in a
logged-in browser or computer use, a script that calls an API by itself, and a
command written to hide what it does.

Stdlib only. Fails open to "ask" (never to silent allow) on bad MCP input.
"""
import json
import re
import shlex
import subprocess  # noqa: S404
import sys
from urllib.parse import urlsplit

# Servers whose tools stay inside the session or the person's own machine.
INTERNAL = {
    "hearthbot", "memory", "claude_docs", "claude_in_chrome", "claude_artifacts",
    "claude_code_remote", "remote_devices", "playwright", "context7", "github",
}
# The few things on those servers that still need a yes.
INTERNAL_ASK = {
    "claude_artifacts": re.compile(r"^delete_"),
    "claude_code_remote": re.compile(r"^(create|update|delete|fire)_(trigger|environment)$"),
    "github": re.compile(r"^(merge_pull_request|enable_pr_auto_merge)$"),
}
GITHUB_BRANCH_WRITE = re.compile(r"^(push_files|create_or_update_file|delete_file)$")
GUARDED = re.compile(
    r"facebook|meta_ads|instagram|buffer|metricool|gmail|apollo|render|composio|(^|_)make($|_)"
)
# Named like reads, but they can spend Apollo credits: a company search costs
# one, and a reply to an Apollo agent can approve its spend or changes.
COSTS = re.compile(r"^apollo_(mixed_companies_search$|agent_(?!poll_|explain_))")
# Writes that never leave Mark's own mailbox and are easy to undo.
GMAIL_SAFE = {
    "create_draft", "update_draft", "create_label", "label_message", "label_thread",
    "unlabel_message", "unlabel_thread", "untrash_message", "untrash_thread",
}
READ_VERBS = set(
    "get list search fetch read query show describe find check preview count view "
    "lookup retrieve download inspect poll wait plan select suggest draft report "
    "status results insights stats usage history transcript analyze".split()
)
WRITE_VERBS = set(
    "create add update edit delete remove trash send reply forward publish schedule "
    "share invite approve activate deactivate deploy trigger boost launch duplicate "
    "apply upload import enrich match generate run start stop cancel suspend resume "
    "replay resend disable enable connect disconnect merge move rename archive "
    "unarchive set clear append insert write copy mark respond submit finalize "
    "configure assign unassign enroll pause unpause interact revoke rotate accept "
    "decline request restart rollback refund pay charge buy purchase refine upscale "
    "reschedule execute manage compose".split()
)


def words(action: str) -> list[str]:
    """createScheduledPost / ads_create_ad / GMAIL_SEND_EMAIL -> lowercase words."""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", action)
    return [w for w in re.split(r"[^a-z0-9]+", spaced.lower()) if w]


def is_write(action: str, guarded: bool) -> bool:
    tokens = words(action)
    if not tokens:
        return True
    # Apollo names reads REST-style: apollo_labels_index, apollo_deals_show.
    if tokens[0] == "apollo" and tokens[-1] in {"show", "search", "index"}:
        return False
    if tokens[0] == "post":
        return True
    for token in tokens:
        if token in READ_VERBS:
            return False
        if token in WRITE_VERBS:
            return True
    return guarded


def check_mcp(name: str, tin: dict) -> str | None:
    parts = name.split("__")
    server = re.sub(r"[^a-z0-9]+", "_", parts[1].lower()).removeprefix("claude_ai_")
    action = parts[-1]
    server = re.sub(r"^plugin_(.+)_\1$", r"\1", server)  # plugin_github_github
    if server in INTERNAL:
        pattern = INTERNAL_ASK.get(server)
        if pattern and pattern.search(action):
            return f"{name} changes something outside the repo."
        if server == "github" and GITHUB_BRANCH_WRITE.search(action):
            if tin.get("branch") in (None, "", "main", "master"):
                return f"{name} writes to main, which deploys."
        return None
    if action == "COMPOSIO_MULTI_EXECUTE_TOOL":
        tools = tin.get("tools")
        if not isinstance(tools, list) or not tools:
            return "Composio call with no readable action list."
        slugs = [str(t.get("tool_slug", "")) if isinstance(t, dict) else "" for t in tools]
        risky = [s or "(unnamed)" for s in slugs if is_write(s, guarded=True)]
        return "Composio write action(s): " + ", ".join(risky) if risky else None
    if "gmail" in server and action in GMAIL_SAFE:
        return None
    guarded = bool(GUARDED.search(server)) or action.startswith(("apollo_", "ads_"))
    if COSTS.search(action) or is_write(action, guarded):
        return f"{name} publishes, sends, spends or changes something outside the repo."
    return None


# --- shell commands ----------------------------------------------------------

MAIN_REFS = {"main", "master", "refs/heads/main", "refs/heads/master"}
SEPARATORS = set(";&|()\n")
WRAPPERS = {"sudo", "env", "nohup", "time", "command", "exec", "timeout", "then", "do", "else", "xargs"}
HTTP_CLIENTS = {"curl", "wget", "http", "https", "xh", "iwr", "irm",
                "invoke-webrequest", "invoke-restmethod"}
GH_API_WRITE = re.compile(
    r"(^|\s)(-X\s*|--method[\s=]+)(PUT|POST|PATCH|DELETE)\b|(^|\s)(-f|-F|--field|--raw-field|--input)\b",
    re.I,
)
HTTP_WRITE = re.compile(
    r"(^|\s)(-X\s*|--request[\s=]+|-Method\s+)(PUT|POST|PATCH|DELETE)\b"
    r"|(^|\s)(-d|--data\S*|--json|-F|--form\S*|--post-data\S*|-Body)\b",
    re.I,
)


def segments(command: str) -> list[list[str]]:
    """Split a shell line into simple commands, keeping quoted text whole."""
    command = command.replace("\\\n", " ")
    lex = shlex.shlex(command, posix=True, punctuation_chars=";&|()\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""
    try:
        tokens = list(lex)
    except ValueError:  # unbalanced quote (heredoc, comment): go line by line
        tokens = []
        for line in command.splitlines():
            tokens += line.split() + ["\n"]
    out: list[list[str]] = [[]]
    for token in tokens:
        if set(token) <= SEPARATORS:
            out.append([])
        else:
            out[-1].append(token)
    return [s for s in out if s]


def on_main(cwd: str) -> bool:
    try:
        branch = subprocess.run(  # noqa: S603
            ["git", "-C", cwd or ".", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except Exception:  # noqa: BLE001
        return True
    return branch in ("main", "master")


def pushes_main(args: list[str], cwd: str) -> bool:
    if "--all" in args or "--mirror" in args:
        return True
    plain = [a for a in args if not a.startswith("-") and ">" not in a]
    refs = plain[1:]  # plain[0] is the remote
    if not refs:
        return on_main(cwd)
    for ref in refs:
        dest = ref.lstrip("+").split(":")[-1]
        # HEAD or a shell variable: judge by the branch that is checked out.
        if dest in MAIN_REFS or ((dest == "HEAD" or "$" in dest) and on_main(cwd)):
            return True
    return False


def check_segment(seg: list[str], cwd: str) -> str | None:
    while seg and (seg[0] in WRAPPERS or re.match(r"^(\w+=|-|\d+[smh]?$|[{!]$)", seg[0])):
        seg = seg[1:]
    if not seg:
        return None
    head = re.split(r"[/\\]", seg[0])[-1].lower().removesuffix(".exe")
    args = seg[1:]
    line = " ".join(args)
    if head in ("bash", "sh", "zsh", "pwsh", "powershell"):
        for i, arg in enumerate(args[:-1]):
            if arg.lower() in ("-c", "-lc", "-command"):
                return check_command(args[i + 1], cwd)
    if head == "git":
        while args and args[0].startswith("-"):
            if args[0] == "-C" and len(args) > 1:
                cwd = args[1]
            args = args[2:] if args[0] in ("-C", "-c") else args[1:]
        if args[:1] == ["push"] and "--dry-run" not in args and pushes_main(args[1:], cwd):
            return "git push to main (deploys to Render)."
    if head == "gh":
        if args[:2] == ["pr", "merge"]:
            return "merging a pull request (a merge to main deploys)."
        if args[:2] == ["workflow", "run"] and "deploy" in line.lower():
            return "starting the deploy workflow."
        if args[:2] == ["api", "graphql"] and re.search(r"mutation[\s\S]*(merge|createcommit|updateref)", line, re.I):
            return "merging through the GitHub API (a merge to main deploys)."
        if args[:1] == ["api"] and re.search(r"/(merge|merges|auto_merge)\b|git/refs/heads/(main|master)", line):
            if GH_API_WRITE.search(line):
                return "merging through the GitHub API (a merge to main deploys)."
    if head == "render" and re.search(r"\b(create|trigger|restart|rollback|delete|update|suspend|resume|ssh)\b", line):
        return "Render CLI change to the live service."
    if head in HTTP_CLIENTS:
        if any(re.search(r"\$\{?\w*(RENDER|DEPLOY)\w*HOOK", a, re.I) for a in args):
            return "Render deploy hook."
        paths = render_paths(args)
        if any(p.startswith("/deploy/") for p in paths):
            return "Render deploy hook."
        if paths and HTTP_WRITE.search(line):
            return "Render API write."
    return None


def render_paths(args: list[str]) -> list[str]:
    """Paths of the arguments whose host is exactly Render's API."""
    paths = []
    for arg in args:
        url = arg.removeprefix("--url=")
        try:
            parsed = urlsplit(url if "://" in url else "//" + url)
            if parsed.hostname == "api.render.com":
                paths.append(parsed.path)
        except ValueError:
            continue
    return paths


def check_command(command: str, cwd: str) -> str | None:
    for seg in segments(command):
        reason = check_segment(seg, cwd)
        if reason:
            return reason
    return None


def decide(event: dict) -> str | None:
    name = event.get("tool_name", "")
    tin = event.get("tool_input") or {}
    if name.startswith("mcp__"):
        return check_mcp(name, tin)
    if name in ("Bash", "PowerShell"):
        return check_command(str(tin.get("command", "")), event.get("cwd", ""))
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
                + " Mark approves every post, send, schedule, spend, delete and deploy.",
            }
        }))
    sys.exit(0)


if __name__ == "__main__":
    main()
