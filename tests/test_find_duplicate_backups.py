from scripts.find_duplicate_backups import find_extras

P = "nova_backup_"


def _f(i, ts):
    return {"id": str(i), "name": f"{P}{ts}.db"}


def test_keeps_the_later_copy_of_each_pair_and_lone_backups():
    files = [_f(1, "20261215T085014Z"), _f(2, "20261215T085056Z"),   # pair, 42s
             _f(3, "20261215T095017Z"), _f(4, "20261215T095059Z"),   # pair
             _f(5, "20261209T103409Z"),                             # lone
             {"id": "6", "name": "nova_degraded_20261215T095000Z.db"}]
    assert sorted(f["id"] for f in find_extras(files, P)) == ["1", "3"]


def test_never_bins_the_newest_or_unparseable_names():
    files = [_f(1, "20261215T095017Z"), _f(2, "20261215T095017Z"),
             {"id": "3", "name": f"{P}today.db"}]
    assert [f["id"] for f in find_extras(files, P)] == ["1"]
