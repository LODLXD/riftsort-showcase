import contextlib
import sqlite3
from datetime import date

import pytest

from riftsort.backup import backup
from riftsort.db import Database


@pytest.fixture
def dbfile(tmp_path):
    path = tmp_path / "riftsort.sqlite"
    db = Database(str(path))
    db.conn.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("probe", "42"))
    yield path
    db.close()


def test_backup_contains_data_despite_wal(dbfile):
    # The fixture's connection is still open, so the row may only be in the WAL
    target = backup(str(dbfile), today=date(2026, 11, 23))
    assert target.name == "riftsort-2026-11-23.sqlite"
    with contextlib.closing(sqlite3.connect(target)) as conn:
        value = conn.execute("SELECT value FROM settings WHERE key = 'probe'").fetchone()[0]
    assert value == "42"


def test_second_run_on_same_day(dbfile):
    backup(str(dbfile), today=date(2026, 11, 23))
    backup(str(dbfile), today=date(2026, 11, 23))
    assert len(list((dbfile.parent / "backups").iterdir())) == 1


def test_rotation(dbfile):
    folder = dbfile.parent / "backups"
    folder.mkdir()
    (folder / "riftsort-2026-11-01.sqlite").write_text("old")
    (folder / "riftsort-2026-11-10.sqlite").write_text("still fine")
    (folder / "other.txt").write_text("stays")
    backup(str(dbfile), keep_days=14, today=date(2026, 11, 23))
    names = sorted(p.name for p in folder.iterdir())
    assert names == ["other.txt", "riftsort-2026-11-10.sqlite", "riftsort-2026-11-23.sqlite"]


def test_missing_database(tmp_path):
    with pytest.raises(FileNotFoundError):
        backup(str(tmp_path / "missing.sqlite"))
