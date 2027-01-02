"""The Claude Code outbound gate (.claude/hooks/outbound_gate.py, ADR-0027)."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "outbound_gate.py"
_spec = importlib.util.spec_from_file_location("outbound_gate", HOOK)
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)


def mcp(name, **tool_input):
    return gate.decide({"tool_name": name, "tool_input": tool_input})


def bash(command, cwd=""):
    return gate.decide({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd})


MUST_ASK = [
    # Buffer
    "Buffer__create_post", "Buffer__edit_post", "Buffer__delete_post", "Buffer__upload_asset",
    # Meta ads
    "Facebook_MCP__ads_create_campaign", "Facebook_MCP__ads_create_ad",
    "Facebook_MCP__ads_activate_entity", "Facebook_MCP__ads_update_entity",
    "Facebook_MCP__ads_boost_ig_post", "Facebook_MCP__ads_apply_recommendation",
    "Facebook_MCP__ads_delete_custom_audience", "Facebook_MCP__ads_catalog_create",
    "Facebook_MCP__ads_duplicate_entity", "Facebook_MCP__ads_fb_partner_permission_manager",
    # Gmail
    "Gmail__send_message", "Gmail__reply", "Gmail__forward", "Gmail__trash_thread",
    "Gmail__delete_draft", "claude_ai_Gmail__send_message",
    # Apollo
    "Apollo_io__apollo_emailer_messages_send_now", "Apollo_io__apollo_emailer_campaigns_approve",
    "Apollo_io__apollo_emailer_campaigns_add_contact_ids", "Apollo_io__apollo_contacts_create",
    "Apollo_io__apollo_people_match", "Apollo_io__apollo_organizations_enrich",
    "Apollo_io__apollo_phone_calls_create", "Apollo_io__apollo_autonomous_agents_run_now",
    "Apollo_io__apollo_agent_connect_mailbox", "Apollo_io__apollo_agent_workflow_automation",
    "Apollo_io__apollo_mixed_companies_search", "Apollo_io__apollo_agent_find_prospects",
    "vidIQ__vidiq_compose",
    # Render
    "Render__trigger_deploy", "Render__update_environment_variables", "Render__suspend_service",
    "Render__create_web_service", "Render__approve_blueprint", "Render__run_cron_job",
    # Metricool, Make, Drive, Calendar, Sheets
    "Metricool_Social_Media_Management__createScheduledPost",
    "Metricool_Social_Media_Management__updateScheduledPost",
    "Make__scenario_run", "Make__scenario_activate", "Make__data_store_record_delete",
    "Google_Drive__share_file", "Google_Drive__trash_file", "Google_Calendar__create_event",
    "Google_Calendar__respond_to_event", "Google_Sheets__batch_clear_values",
    # Publishing and spend elsewhere
    "vidIQ__vidiq_social_post_publish", "vidIQ__vidiq_generate_video",
    "Composio__COMPOSIO_REMOTE_BASH_TOOL", "Composio__COMPOSIO_MANAGE_CONNECTIONS",
    # Connectors registered under an opaque id
    "0b6c1f2e-9a41__send_message", "0b6c1f2e-9a41__create_post", "0b6c1f2e-9a41__apollo_widgets",
    # Internal servers' exceptions
    "claude-code-remote__create_trigger", "claude-code-remote__update_environment",
    "claude-artifacts__delete_artifact", "github__merge_pull_request",
    "plugin_instagram_instagram__reply",
]

MUST_PASS = [
    "Buffer__list_posts", "Buffer__get_post", "Buffer__search_instagram_audio",
    "Facebook_MCP__ads_get_ad_entities", "Facebook_MCP__ads_insights_performance_trend",
    "Facebook_MCP__ads_library_search", "Facebook_MCP__ads_catalog_list_products",
    "Facebook_MCP__ads_catalog_get_product_feed_upload_sessions",
    "Gmail__get_thread", "Gmail__search_threads", "Gmail__create_draft", "Gmail__label_thread",
    "Apollo_io__apollo_contacts_search", "Apollo_io__apollo_mixed_people_api_search",
    "Apollo_io__apollo_labels_index", "Apollo_io__apollo_deals_show",
    "Apollo_io__apollo_domain_purchase_index", "Apollo_io__apollo_analytics_sync_report",
    "Apollo_io__apollo_organizations_lookup", "Apollo_io__apollo_agent_poll_task",
    "Render__list_services", "Render__get_deploy", "Render__list_logs",
    "Render__select_workspace", "Render__query_render_postgres",
    "Metricool_Social_Media_Management__getScheduledPosts",
    "Make__scenario_list", "Google_Drive__read_file_content", "Google_Sheets__get_values",
    "vidIQ__vidiq_job_poll", "Firecrawl_Search__firecrawl_scrape",
    "Composio__COMPOSIO_SEARCH_TOOLS", "Composio__COMPOSIO_GET_TOOL_SCHEMAS",
    "hearthbot__post_message", "memory__memory_write", "Claude_Docs__update",
    "claude-artifacts__publish_version", "claude-code-remote__send_later",
    "claude-in-chrome__computer", "github__create_pull_request", "github__get_file_contents",
    "context7__resolve-library-id", "plugin_github_github__create_pull_request",
]


@pytest.mark.parametrize("tool", MUST_ASK)
def test_outward_tools_ask(tool):
    assert mcp(f"mcp__{tool}")


@pytest.mark.parametrize("tool", MUST_PASS)
def test_reads_and_internal_tools_pass(tool):
    assert mcp(f"mcp__{tool}") is None


def test_composio_slugs():
    name = "mcp__Composio__COMPOSIO_MULTI_EXECUTE_TOOL"
    assert mcp(name, tools=[{"tool_slug": "GMAIL_FETCH_EMAILS"}]) is None
    for slug in ("GMAIL_SEND_EMAIL", "LINKEDIN_CREATE_LINKED_IN_POST", "X_NEW_THING", ""):
        assert mcp(name, tools=[{"tool_slug": "GMAIL_FETCH_EMAILS"}, {"tool_slug": slug}])
    assert mcp(name, tools=[])
    assert mcp(name)


def test_github_file_writes_ask_only_on_main():
    assert mcp("mcp__github__push_files", branch="main")
    assert mcp("mcp__github__push_files", branch="claude/x") is None


@pytest.mark.parametrize("command", [
    "git push origin main",
    "git push -u origin HEAD:main",
    "git push origin +claude/x:refs/heads/main",
    "git -C /tmp/repo push origin main",
    "git add . && git commit -m x && git push origin main",
    "git push --all",
    "bash -c 'git push origin main'",
    "echo x | xargs git push origin main",
    "gh workflow run render-deploy.yml",
    "gh api graphql -f query='mutation{mergePullRequest(input:{})}'",
    "curl -X POST $RENDER_DEPLOY_HOOK",
    "gh pr merge 12 --squash",
    "gh api -X PUT repos/o/r/pulls/12/merge",
    "gh api --method=PUT repos/o/r/pulls/12/ccr/auto_merge -f merge_method=squash",
    "gh api repos/o/r/merges -f base=main -f head=x",
    "curl -s https://api.render.com/deploy/srv-abc?key=x",
    "curl -X POST https://api.render.com/v1/services/srv-1/deploys",
    "curl -d '{}' https://api.render.com/v1/services",
    "Invoke-RestMethod -Method Post https://api.render.com/v1/services/srv-1/restart",
    "render deploys create srv-1",
    "curl --url=api.render.com/deploy/srv-abc",
    "echo \"it's done\ngit push origin main",
])
def test_deploy_commands_ask(command):
    assert bash(command)


@pytest.mark.parametrize("command", [
    "git status && git log --oneline -3",
    "git push -u origin claude/project-thread-x",
    "git push origin fix-main-page",
    "git push --dry-run origin main",
    "git fetch origin main && git merge --no-edit FETCH_HEAD",
    "git pull origin main",
    "git commit -m 'docs: explain git push origin main'",
    "git commit -m \"merge; gh pr merge is gated\"",
    "gh api repos/o/r/pulls/12/merge",
    "gh api -X POST repos/o/r/pulls -f head=x -f base=main",
    "gh pr view 12",
    "gh api graphql -f query='query{viewer{login}}'",
    "curl -s $RENDER_EXTERNAL_URL/health",
    "curl -s https://orova-nova.onrender.com/health",
    "curl -s https://api.render.com/v1/services",
    "grep -r 'api.render.com/deploy/' .",
    "curl -d x https://example.com/?u=api.render.com",
    "python -m pytest tests -q",
    "pip install -r requirements.txt",
    "rm -rf .pytest_cache",
])
def test_everyday_commands_pass(command):
    assert bash(command) is None


def test_bare_push_depends_on_current_branch(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)  # noqa: S603

    git("init", "-b", "main")
    git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "--allow-empty", "-m", "x")
    assert bash("git push", str(tmp_path))
    assert bash("git push origin HEAD", str(tmp_path))
    git("checkout", "-b", "feature")
    assert bash("git push", str(tmp_path)) is None
    assert bash("git push -u origin HEAD", str(tmp_path)) is None
    assert bash('git push -u origin "$BRANCH"', str(tmp_path)) is None
    git("checkout", "main")
    assert bash("git push origin $BRANCH", str(tmp_path))


def test_other_tools_are_ignored():
    assert gate.decide({"tool_name": "Edit", "tool_input": {"command": "git push origin main"}}) is None


def test_script_emits_ask_and_asks_on_bad_input():
    def run(stdin):
        return subprocess.run(  # noqa: S603
            [sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True, check=True,
        ).stdout

    out = json.loads(run(json.dumps({"tool_name": "mcp__Buffer__create_post"})))
    assert out["hookSpecificOutput"]["permissionDecision"] == "ask"
    assert "ask" in run("not json")
    assert run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})) == ""


def test_settings_route_mcp_and_shell_to_the_gate():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    entry = settings["hooks"]["PreToolUse"][0]
    assert set(entry["matcher"].split("|")) == {"mcp__.*", "Bash", "PowerShell"}
    assert "outbound_gate.py" in entry["hooks"][0]["command"]
