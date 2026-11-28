"""Daily database backup.

VACUUM INTO writes a consistent copy, even while the server is running and
the WAL has not been written back yet. A plain cp of the .sqlite file could
catch a half-written state.

Run on the Pi (e.g. from a systemd timer or cron):
    TZ=Europe/Berlin PYTHONPATH=src .venv/bin/python -m riftsort.backup
"""

from __future__ import annotations

import os
import re
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

from .db import resolve_path

_BACKUP_FILE = re.compile(r"^riftsort-(\d{4}-\d{2}-\d{2})\.sqlite$")


def backup(db_path: str | None = None, keep_days: int | None = None, today: date | None = None) -> Path:
    source = Path(resolve_path(db_path))
    if not source.is_file():
        raise FileNotFoundError(f"Database not found: {source}")
    if keep_days is None:
        keep_days = int(os.environ.get("BACKUP_KEEP_DAYS") or "14")
    today = today or date.today()

    folder = source.parent / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"riftsort-{today.isoformat()}.sqlite"
    # VACUUM INTO fails if the file already exists: second run on the same day
    target.unlink(missing_ok=True)

    conn = sqlite3.connect(source)
    try:
        conn.execute("VACUUM INTO ?", (str(target),))
    finally:
        conn.close()

    cutoff = today - timedelta(days=keep_days)
    for file in folder.iterdir():
        match = _BACKUP_FILE.match(file.name)
        if match and date.fromisoformat(match.group(1)) < cutoff:
            file.unlink()
    return target


if __name__ == "__main__":
    try:
        print(f"Backup written: {backup()}")
    except Exception as exc:  # noqa: BLE001 keep the message readable for cron/systemd
        sys.exit(f"Backup failed: {exc}")
