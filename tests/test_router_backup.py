"""/backup must reach the router: Mark sends it right before approving a
merge, and it used to fall through to 'Unknown command'."""
import asyncio
from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture
def router(monkeypatch):
    monkeypatch.setenv("ADMIN_CHAT_ID", "42")
    from app.core.router import Router
    return Router()


def _run(router, text="/backup"):
    return asyncio.run(router.route(text, chat_id=42))


def test_backup_is_a_router_command_and_forces_a_fresh_snapshot(router):
    fake = AsyncMock(return_value={"ok": True, "filename": "orova_backup_20261215T120000Z.db"})
    with patch("app.skills.vault_skill.backup_database", fake):
        out = _run(router)
    fake.assert_awaited_once_with(force=True)
    assert out == "✅ Backup Complete: orova_backup_20261215T120000Z.db"
    assert "Unknown command" not in out


def test_backup_with_bot_suffix_also_works(router):
    fake = AsyncMock(return_value={"ok": True, "filename": "x.db"})
    with patch("app.skills.vault_skill.backup_database", fake):
        assert _run(router, "/backup@OrovaNovaBot") == "✅ Backup Complete: x.db"


def test_degraded_backup_says_do_not_merge(router):
    fake = AsyncMock(return_value={"ok": True, "degraded": True, "filename": "d.db"})
    with patch("app.skills.vault_skill.backup_database", fake):
        out = _run(router)
    assert out.startswith("⚠️ Saved as degraded: d.db")
    assert "Do not merge yet." in out


def test_failed_backup_reports_the_error(router):
    fake = AsyncMock(return_value={"ok": False, "error": "Drive unreachable"})
    with patch("app.skills.vault_skill.backup_database", fake):
        assert _run(router) == "❌ Failed: Drive unreachable"


def test_backup_that_raises_is_reported_not_crashed(router):
    fake = AsyncMock(side_effect=RuntimeError("boom"))
    with patch("app.skills.vault_skill.backup_database", fake):
        assert _run(router) == "❌ Failed: RuntimeError"


def test_backup_needs_the_operator_chat(router):
    fake = AsyncMock(return_value={"ok": True, "filename": "x.db"})
    with patch("app.skills.vault_skill.backup_database", fake):
        out = asyncio.run(router.route("/backup", chat_id=7))
    assert out == "Admin access required."
    fake.assert_not_awaited()


def test_help_lists_backup(router):
    assert "/backup" in asyncio.run(router._show_help())
