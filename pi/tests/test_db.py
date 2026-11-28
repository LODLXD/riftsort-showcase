import pytest

from riftsort.db import Database


def test_wal_and_foreign_keys(tmp_path):
    db = Database(str(tmp_path / "x.sqlite"))
    assert db.conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert db.conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    db.close()


def test_path_from_environment(tmp_path, monkeypatch):
    target = tmp_path / "sub" / "folder" / "rs.sqlite"
    monkeypatch.setenv("DB_PATH", str(target))
    db = Database()
    assert db.path == str(target)
    assert target.exists()
    db.close()


def test_add_column_if_missing(db):
    assert db.add_column_if_missing("settings", "note", "TEXT") is True
    # second start: nothing happens, no error
    assert db.add_column_if_missing("settings", "note", "TEXT") is False
    columns = {r["name"] for r in db.conn.execute("PRAGMA table_info(settings)")}
    assert "note" in columns


@pytest.mark.parametrize("table,column", [("settings; DROP TABLE settings", "x"), ("settings", "x y")])
def test_add_column_rejects_foreign_identifiers(db, table, column):
    with pytest.raises(ValueError):
        db.add_column_if_missing(table, column, "TEXT")


def test_add_column_unknown_table(db):
    with pytest.raises(ValueError):
        db.add_column_if_missing("doesnotexist", "x", "TEXT")


def test_transaction_rolls_back_on_error(db):
    with pytest.raises(RuntimeError):
        with db.transaction() as c:
            c.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("a", "1"))
            raise RuntimeError
    assert db.conn.execute("SELECT COUNT(*) FROM settings").fetchone()[0] == 0


def test_timestamps_in_utc(db):
    db.conn.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("a", "1"))
    stamp, now = db.conn.execute("SELECT updated_at, datetime('now') FROM settings").fetchone()
    assert stamp == now
