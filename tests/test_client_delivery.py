"""Client delivery fixes from the 2 Jan rehearsal: the playbooks' own form
questions, deleting one client's lead, the second copy (ADR-0033), email
opt-outs, test leads and /lead commands. All data is fictional."""
from contextlib import closing
import sqlite3
import pytest

from app.client_engine import commands, durable, pipeline, qualify, report, store
from app.client_engine.config import ClientConfig

from tests.test_client_engine import answers, cfg, harness, run

AREA = "is_the_project_in_king_or_pierce_county?"


class FakeCopy:
    """Drive, in memory."""

    def __init__(self):
        self.leads, self.tombstones, self.ok = {}, {}, True

    async def save(self, lead):
        if self.ok:
            self.leads[durable.record_key(lead["intake_key"])] = dict(lead)
        return self.ok

    async def delete(self, key, tombstone):
        if self.ok:
            self.tombstones[key] = tombstone
            self.leads.pop(key, None)
        return self.ok

    async def load(self):
        return ([("deleted", k, v) for k, v in self.tombstones.items()]
                + [("lead", k, v) for k, v in self.leads.items()])


def setup(copy=None, **kw):
    h = harness(cfg(**kw)) if kw else harness()
    h.deps.copy = copy or FakeCopy()
    return h


def add(h, key="meta:1", **kw):
    return run(pipeline.process_lead(h.deps, run(store.get_config(h.query, 7)), intake_key=key,
                                     answers=answers(**kw), consent=[]))


def row(h, key="meta:1"):
    return run(store.get_lead_by_key(h.query, key))


# ── The playbooks' own questions ──────────────────────────────────────────

def rate(form, **kw):
    c = ClientConfig(business_name="x", service_areas=["king county"], **kw)
    return qualify.rate(qualify.extract_fields(form), c)


def remodel(**kw):
    form = {"full_name": "A B", AREA: "Yes", "what_would_you_like_done?": "Kitchen",
            "when_would_you_like_to_start?": "Within 30 days",
            "what_do_you_expect_it_to_cost?": "$30,000 to $60,000"}
    form.update(kw)
    return form


REMODEL = {"job_types": ["kitchen remodel", "bathroom remodel"], "min_budget": 15000}


@pytest.mark.parametrize("change,expected", [
    ({}, "hot"),
    ({"what_would_you_like_done?": "Bathroom"}, "hot"),
    ({"what_would_you_like_done?": "Both"}, "hot"),
    ({"when_would_you_like_to_start?": "1 to 3 months"}, "hot"),
    ({"when_would_you_like_to_start?": "3 to 6 months"}, "cold"),
    ({"what_do_you_expect_it_to_cost?": "Under $15,000"}, "cold"),
    ({"what_do_you_expect_it_to_cost?": "Not sure yet"}, "warm"),
    ({"what_would_you_like_done?": "Something else"}, "warm"),
    ({AREA: "No"}, "cold"),
    ({AREA: "Not sure"}, "warm"),
])
def test_remodeler_playbook_form(change, expected):
    assert rate(remodel(**change), **REMODEL)[0] == expected


def test_custom_builder_form_with_a_longer_hot_window():
    form = {"will_you_build_in_king_or_pierce_county?": "Yes",
            "where_are_you_with_land?": "Have it", "when_do_you_hope_to_start?": "Within 6 months",
            "what_do_you_expect_the_build_to_cost,_not_counting_land?": "$800,000+",
            "job_type": "Custom home"}
    assert rate(form, job_types=["custom home"])[0] == "cold"
    assert rate(form, job_types=["custom home"], hot_window_days=180)[0] == "hot"
    assert rate({**form, "will_you_build_in_king_or_pierce_county?": "No"},
                job_types=["custom home"])[0] == "cold"


def test_pool_and_hvac_questions_are_read():
    pool = qualify.extract_fields({
        "what_are_you_planning?": "New inground pool", "when_would_you_like_to_swim?": "Next year",
        "what_do_you_expect_the_whole_project_to_cost?": "$80,000 to $120,000"})
    assert pool["job_type"] and pool["timeline"] and pool["budget"]
    hvac = qualify.extract_fields({"what_do_you_need?": "Replace a system",
                                   "when_do_you_want_it_done?": "This week"})
    assert hvac["job_type"] and qualify.timeline_days(hvac["timeline"]) == 7
    assert qualify.is_open_job("Not sure if it's repair or replace")


# ── Second copy, restore and deletion ─────────────────────────────────────

def test_every_change_is_copied_at_once():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    key = durable.record_key("meta:1")
    assert h.deps.copy.leads[key]["phone"]
    run(pipeline.record_booking(h.deps, lead_id, "Thu 10:00"))
    assert h.deps.copy.leads[key]["booking_slot"] == "Thu 10:00"


def test_a_failed_copy_is_flagged_and_retried():
    h = setup()
    h.deps.copy.ok = False
    assert add(h)["durable"] is False
    assert "no second copy" in h.alerts[-1] and not row(h)["durable_at"]
    h.deps.copy.ok = True
    assert add(h)["durable"] is True          # Meta's retry of the same lead
    assert len(h.alerts) == 1 and row(h)["durable_at"]


def test_restore_rebuilds_a_wiped_database():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    run(pipeline.record_booking(h.deps, lead_id, "Thu 10:00"))
    fresh = setup(h.deps.copy)
    assert run(pipeline.restore_from_copy(fresh.deps))["restored"] == 1
    assert row(fresh)["booking_slot"] == "Thu 10:00" and row(fresh)["id"] == lead_id


def test_restore_never_overwrites_a_newer_copy_with_an_older_row():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    run(pipeline.record_booking(h.deps, lead_id, "Thu 10:00"))
    old = setup(FakeCopy())
    old.deps.copy.ok = False
    add(old)                                   # a snapshot row not yet marked copied
    run(old.query("UPDATE client_leads SET updated_at = '2000-01-01 00:00:00'"))
    old.deps.copy, h.deps.copy.ok = h.deps.copy, True
    run(pipeline.restore_from_copy(old.deps))
    assert row(old)["booking_slot"] == "Thu 10:00"
    assert h.deps.copy.leads[durable.record_key("meta:1")]["booking_slot"] == "Thu 10:00"


def test_restore_keeps_an_opt_out():
    h = setup()
    run(pipeline.record_opt_out(h.deps, add(h)["lead"]["id"]))
    fresh = setup(h.deps.copy)
    run(pipeline.restore_from_copy(fresh.deps))
    assert fresh.suppressed and "jordan@example.com" in fresh.emails


def test_delete_is_client_scoped():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    assert run(pipeline.delete_lead(h.deps, 8, lead_id, by="t")) == {"deleted": False}
    assert row(h)


def test_delete_removes_logs_and_stays_deleted():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    old_snapshot = setup(FakeCopy())
    add(old_snapshot)
    assert run(pipeline.delete_lead(h.deps, 7, lead_id, by="t"))["copy_removed"] is True
    assert row(h) is None and not h.deps.copy.leads
    log = run(h.query("SELECT * FROM client_lead_deletions", (), fetchall=True))
    assert [(r["lead_id"], r["deleted_by"]) for r in log] == [(lead_id, "t")]
    assert "Jordan" not in str(log) + str(h.deps.copy.tombstones)
    assert add(h)["deleted"] is True and row(h) is None          # a retried delivery
    old_snapshot.deps.copy = h.deps.copy                          # a restored old backup
    assert run(pipeline.restore_from_copy(old_snapshot.deps))["deleted"] == 1
    assert row(old_snapshot) is None


def test_a_failed_copy_removal_is_reported_and_retried():
    h = setup()
    lead_id = add(h)["lead"]["id"]
    h.deps.copy.ok = False
    result = run(pipeline.delete_lead(h.deps, 7, lead_id, by="t"))
    assert "could NOT be removed" in pipeline.deletion_message(result, lead_id)
    h.deps.copy.ok = True
    run(pipeline.retry_pending(h.deps))
    assert not h.deps.copy.leads and h.deps.copy.tombstones


# ── Email opt-out, test leads, commands ───────────────────────────────────

def test_email_only_opt_out_blocks_the_next_sign_up():
    h = setup()
    run(pipeline.record_opt_out(h.deps, add(h, phone_number="")["lead"]["id"]))
    again = add(h, key="meta:2", phone_number="")["lead"]
    assert again["reply_decision"].startswith("no_contact") and not again["reply_draft"]


def test_test_leads_stay_out_of_the_report():
    h = setup()
    add(h)
    add(h, key="meta:2", full_name="<test lead: dummy data for full_name>")
    assert h.alerts[-1].startswith("[TEST]")
    r = run(report.client_report(h.query, 7, now=h.clock[0]))
    assert r["leads"] == 1


def test_lead_commands():
    h = setup()
    lead_id = add(h)["lead"]["id"]

    def send(text):
        return run(commands.handle_lead_command(text, h.deps))

    assert send("/replied 3") is None and send("hello") is None
    assert send("/lead delete").startswith("Use /lead")
    assert "No lead" in send(f"/lead replied 8 {lead_id}")
    assert send(f"/lead replied 7 {lead_id}").startswith("Recorded")
    assert send(f"/lead booked 7 {lead_id} Thu 10:00").startswith("Recorded")
    assert row(h)["booking_slot"] == "Thu 10:00"
    assert "confirm" in send(f"/lead delete 7 {lead_id}") and row(h)
    assert "deleted and logged" in send(f"/lead delete 7 {lead_id} yes")
    assert row(h) is None


# ── The Drive calls themselves, against a fake Drive API ──────────────────

class _Call:
    def __init__(self, value):
        self.value = value

    def execute(self):
        return self.value


class FakeDriveApi:
    def __init__(self):
        self.store, self.n = {}, 0

    def files(self):
        return self

    def list(self, q, **_):
        if "mimeType" in q:
            return _Call({"files": [{"id": "folder"}]})
        hits = [{"id": i, "name": n} for i, (n, _d) in self.store.items()
                if "name=" not in q or f"name='{n}'" in q]
        return _Call({"files": hits})

    def create(self, body, media_body=None, **_):
        self.n += 1
        self.store[str(self.n)] = (body["name"], media_body.getbytes(0, media_body.size()))
        return _Call({"id": str(self.n)})

    def update(self, fileId, media_body):
        self.store[fileId] = (self.store[fileId][0], media_body.getbytes(0, media_body.size()))
        return _Call({})

    def delete(self, fileId):
        del self.store[fileId]
        return _Call({})

    def get_media(self, fileId):
        return _Call(self.store[fileId][1])


def test_drive_copy_saves_once_loads_and_deletes_for_good(monkeypatch):
    from app.skills import vault_skill
    api = FakeDriveApi()
    monkeypatch.setattr(vault_skill, "_get_drive_service", lambda: api)
    copy, lead = durable.DriveCopy(), {"intake_key": "meta:1", "phone": "+12065550101"}
    key = durable.record_key("meta:1")
    assert run(copy.save(lead)) is True and run(copy.save({**lead, "zip": "1"})) is True
    assert [n for n, _ in api.store.values()] == [f"lead_{key}.json"]
    assert run(copy.load()) == [("lead", key, {**lead, "zip": "1"})]
    assert run(copy.delete(key, {"client_id": 7})) is True
    assert run(copy.save(lead)) is True                    # never written back
    assert [n for n, _ in api.store.values()] == [f"deleted_{key}.json"]


def test_drive_copy_reports_unconfigured_and_failed(monkeypatch):
    from app.skills import vault_skill

    def missing():
        raise ValueError("No Google Drive credentials: set ...")

    monkeypatch.setattr(vault_skill, "_get_drive_service", missing)
    assert run(durable.DriveCopy().save({"intake_key": "x"})) is None

    def broken():
        raise OSError("down")

    monkeypatch.setattr(vault_skill, "_get_drive_service", broken)
    assert run(durable.DriveCopy().save({"intake_key": "x"})) is False


# ── Database backups never keep a deleted person ──────────────────────────

def _snapshot(tmp_path, durable_at):
    import sqlite3
    from app.client_engine.store import _schema_statements
    path = tmp_path / "snap.db"
    con = sqlite3.connect(path)
    for stmt in _schema_statements():
        con.execute(stmt)
    con.execute("INSERT INTO client_leads (client_id, intake_key, full_name, phone, durable_at) "
                "VALUES (7, 'meta:1', 'Jordan Sample', '+12065550101', ?)", (durable_at,))
    con.commit()
    con.close()
    return path


def test_backups_leave_out_copied_client_leads(tmp_path):
    from app.skills.vault_skill import _strip_client_leads
    path = _snapshot(tmp_path, "2027-01-02T00:00:00Z")
    assert b"Jordan Sample" in path.read_bytes()
    with closing(sqlite3.connect(str(path))) as con:
        _strip_client_leads(con)
    assert b"Jordan Sample" not in path.read_bytes()
    assert b"2065550101" not in path.read_bytes()


def test_backups_keep_a_lead_that_has_no_other_copy_yet(tmp_path):
    from app.skills.vault_skill import _strip_client_leads
    path = _snapshot(tmp_path, "")
    with closing(sqlite3.connect(str(path))) as con:
        _strip_client_leads(con)
    assert b"Jordan Sample" in path.read_bytes()


def test_the_uploaded_backup_and_the_backup_check(tmp_path, monkeypatch):
    from app.skills import vault_skill
    source = _snapshot(tmp_path, "2027-01-02T00:00:00Z")
    api = FakeDriveApi()
    monkeypatch.setattr(vault_skill, "DB_PATH", str(source))
    monkeypatch.setattr(vault_skill, "_get_drive_service", lambda: api)
    monkeypatch.setattr(vault_skill, "MediaIoBaseUpload",
                        lambda stream, **_: _Bytes(stream.read()), raising=False)
    monkeypatch.setitem(vault_skill._state, "last_sha256", None)
    for key in ("last_ok_at", "last_verified_at", "last_filename", "last_attempt_ok"):
        monkeypatch.setitem(vault_skill._state, key, vault_skill._state[key])
    assert vault_skill._backup_database_sync(force=True)["ok"]
    assert b"Jordan Sample" not in api.store["1"][1]
    assert b"Jordan Sample" in source.read_bytes()            # the live database keeps it
    assert [b["client_rows"] for b in vault_skill.client_rows_in_backups()] == [0]
    api.store["9"] = ("nova_backup_old.db", source.read_bytes())
    assert sorted(b["client_rows"] for b in vault_skill.client_rows_in_backups()) == [0, 1]


class _Bytes:
    def __init__(self, data):
        self.data = data

    def size(self):
        return len(self.data)

    def getbytes(self, start, length):
        return self.data[start:start + length]


def test_a_delete_that_drive_ignores_is_not_called_done(monkeypatch):
    from app.skills import vault_skill
    api = FakeDriveApi()
    monkeypatch.setattr(vault_skill, "_get_drive_service", lambda: api)
    run(durable.DriveCopy().save({"intake_key": "meta:1"}))
    api.delete = lambda fileId: _Call({})
    assert run(durable.DriveCopy().delete(durable.record_key("meta:1"), {})) is False


def test_delete_all_of_one_clients_leads():
    h = setup()
    add(h)
    add(h, key="meta:2")
    assert run(pipeline.delete_client_leads(h.deps, 8, by="t"))["deleted"] == 0
    assert run(pipeline.delete_client_leads(h.deps, 7, by="t")) == {
        "deleted": 2, "not_yet_removed_from_drive": 0}
    assert not h.deps.copy.leads
