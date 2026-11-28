"""Entry point: checks the environment and starts the web server."""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import uvicorn

from .app import create_app

TIMEZONE = "Europe/Berlin"


def check_timezone() -> None:
    # Timestamps in the database are UTC, but display and backup file names
    # follow the calendar day in Germany. With a wrong TZ it is better not to
    # start at all than to silently write the wrong days.
    if os.environ.get("TZ") != TIMEZONE:
        sys.exit(
            f"Riftsort only starts with TZ={TIMEZONE} (found: {os.environ.get('TZ') or 'not set'}). "
            "Set it in .env or in the systemd unit."
        )


def run() -> None:
    check_timezone()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    # Default 127.0.0.1: without a login (milestone 7) the server must not be
    # reachable on a network we do not control. Change it explicitly for production.
    host = os.environ.get("RIFTSORT_HOST") or "127.0.0.1"
    port = int(os.environ.get("RIFTSORT_PORT") or "8080")
    static = os.environ.get("RIFTSORT_STATIC_DIR")

    app = create_app(static_dir=Path(static) if static else None)
    uvicorn.run(app, host=host, port=port, proxy_headers=False, server_header=False)


if __name__ == "__main__":
    run()
