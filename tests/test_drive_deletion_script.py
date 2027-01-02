"""scripts/drive_deletion_test.py against an in-memory Drive, so the script
itself is proven before anyone points it at a real one."""
import importlib.util
import queue
import re
import types
from pathlib import Path

import pytest

from app.client_engine import durable
from app.core import database
from app.skills import vault_skill

FOLDER = "application/vnd.google-apps.folder"


class _Call:
    def __init__(self, fn):
        self.execute = fn


class NotFound(Exception):
    resp = types.SimpleNamespace(status=404)


class Drive:
    def __init__(self):
        self.items, self.n = {}, 0

    def files(self):
        return self

    def list(self, q, **_):
        def go():
            name = re.search(r"name='([^']*)'", q)
            parent = re.search(r"'([^']*)' in parents", q)
            return {"files": [{"id": i, "name": f["name"], "trashed": False}
                              for i, f in self.items.items()
                              if (not name or f["name"] == name.group(1))
                              and (not parent or parent.group(1) in f["parents"])
                              and (FOLDER not in q or f["mime"] == FOLDER)]}
        return _Call(go)

    def create(self, body, media_body=None, **_):
        def go():
            self.n += 1
            data = media_body.getbytes(0, media_body.size()) if media_body else b""
            self.items[str(self.n)] = {"name": body["name"], "parents": body.get("parents", []),
                                       "mime": body.get("mimeType", ""), "data": data}
            return {"id": str(self.n)}
        return _Call(go)

    def update(self, fileId, media_body):
        def go():
            self.items[fileId]["data"] = media_body.getbytes(0, media_body.size())
        return _Call(go)

    def _item(self, file_id):
        if file_id not in self.items:
            raise NotFound()
        return self.items[file_id]

    def get(self, fileId, **_):
        return _Call(lambda: self._item(fileId) and {"id": fileId})

    def get_media(self, fileId):
        return _Call(lambda: self._item(fileId)["data"])

    def delete(self, fileId):
        def go():
            self._item(fileId)
            del self.items[fileId]
            for i in [i for i, f in self.items.items() if fileId in f["parents"]]:
                del self.items[i]
        return _Call(go)


@pytest.fixture
def script(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parent.parent / "scripts" / "drive_deletion_test.py"
    spec = importlib.util.spec_from_file_location("drive_deletion_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    db = str(tmp_path / "drive-test.db")
    from app.core import _db_base
    for owner, name in ((_db_base, "DB_PATH"), (database, "DB_PATH"), (vault_skill, "DB_PATH")):
        monkeypatch.setattr(owner, name, db)
    if not hasattr(database.DatabaseManager, "_pool"):     # closed at exit
        database.DatabaseManager._pool = queue.Queue()
    monkeypatch.setattr(database.DatabaseManager, "_pool", database.DatabaseManager._pool)
    # run() repoints these; put them back afterwards.
    for owner, name in ((durable, "FOLDER"), (vault_skill, "DRIVE_FOLDER"),
                        (vault_skill, "_get_drive_service")):
        monkeypatch.setattr(owner, name, getattr(owner, name))
    for key in list(vault_skill._state):
        monkeypatch.setitem(vault_skill._state, key, vault_skill._state[key])
    return module


def test_passes_and_removes_only_its_own_folders(script):
    drive, lines = Drive(), []
    drive.items["keep"] = {"name": "OROVA_BACKUPS", "parents": [], "mime": FOLDER, "data": b""}
    drive.items["real"] = {"name": "nova_backup_1.db", "parents": ["keep"], "mime": "",
                           "data": b"real"}
    ok = script.run(drive, "20270102T000000Z", wait=0, out=lines.append)
    assert ok, "\n".join(lines)
    assert set(drive.items) == {"keep", "real"}
    assert drive.items["real"]["data"] == b"real"


def test_fails_if_delete_only_pretends(script):
    class Sticky(Drive):
        def delete(self, fileId):
            if self.items.get(fileId, {}).get("name", "").startswith("lead_"):
                return _Call(lambda: None)
            return super().delete(fileId)

    lines = []
    assert script.run(Sticky(), "20270102T000000Z", wait=0, out=lines.append) is False
    assert any("FAIL" in line and "does not exist" in line for line in lines)


def test_the_client_rehearsal_script_runs_to_the_end():
    """CI otherwise never runs it, so a changed signature goes unnoticed."""
    import subprocess
    import sys

    root = Path(__file__).resolve().parent.parent
    done = subprocess.run([sys.executable, str(root / "scripts" / "client_rehearsal.py")],  # noqa: S603 — fixed arguments
                          capture_output=True, text=True, timeout=120, cwd=root)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "7. Record what happened" in done.stdout
