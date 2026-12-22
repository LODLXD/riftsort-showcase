# Riftsort

[![CI](https://github.com/LODLXD/riftsort-showcase/actions/workflows/ci.yml/badge.svg)](https://github.com/LODLXD/riftsort-showcase/actions/workflows/ci.yml)
![License MIT](https://img.shields.io/badge/License-MIT-C8A24A)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-C8A24A)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-C8A24A)
![React](https://img.shields.io/badge/React-19-C8A24A)
![SQLite](https://img.shields.io/badge/SQLite-WAL-C8A24A)
![ESP32-S3](https://img.shields.io/badge/ESP32--S3-PlatformIO-C8A24A)
![Tests](https://img.shields.io/badge/Tests-37-C8A24A)

**Riftsort** is a home-built sorting machine for Riftbound trading cards, made by Aaron and Noah for our own collection. A Raspberry Pi photographs each card, reads its collector number and tells an ESP32-S3 which bin to turn to; every sorted card ends up in a local collection database. Everything runs locally on the Wi-Fi network, without cloud or tracking, operated from the browser and with real buttons on the machine.

> [!NOTE]
> **Status (2026-12-22): the web UI and the card recognition run on a real Raspberry Pi 3, the mechanics are not built yet.** The camera reads single cards at the press of a button; the automatic run is still simulated. See [What It Looks Like](#what-it-looks-like) and [Milestones](#milestones).
>
> This page shows the current state of the project (0.3.0). The code in this repository is still the scaffold (0.1.1); the newer code is not part of it.

## Contents

- [How It Works](#how-it-works)
- [What It Looks Like](#what-it-looks-like)
- [Reading a Card](#reading-a-card)
- [Where the Data Comes From](#where-the-data-comes-from)
- [Milestones](#milestones)
- [Architecture](#architecture)
- [Security and Privacy](#security-and-privacy)
- [Configuration](#configuration)
- [Backup and Restore](#backup-and-restore)
- [Development](#development)
- [Releases and Versions](#releases-and-versions)
- [Project Structure](#project-structure)
- [API](#api)
- [Limitations and Open Questions](#limitations-and-open-questions)
- [How This Was Built](#how-this-was-built)
- [License](#license)

## How It Works

```mermaid
flowchart LR
    E[Feeder] --> K[Camera at the scan position]
    K --> P[Pi: read collector number, pick bin]
    P -- ROTATE n --> R[Turntable]
    R -- EJECT --> F[Bin]
    P --> D[(Collection)]
```

1. **Feed:** the ESP32-S3 pulls one card up to the scan position.
2. **Recognise:** the Pi photographs it, reads the collector number with OCR and looks the card up in the card list. Uncertain matches go to the "unknown" bin.
3. **Sort:** the Pi applies the sorting rules, the ESP turns the turntable to the target bin and ejects the card. The card is stored in the database.

The full cycle including special cases is in [docs/cycle.md](docs/cycle.md).

## What It Looks Like

The UI is in German, because the machine is operated by German speakers. The cards, artwork, prices and figures in these five screenshots are made up and the machine is simulated.

![Main page during a run: feeder, recognised card with target bin and price, turntable with 20 bins](docs/screenshots/main.webp)

| All cards with search and filters | Statistics |
|---|---|
| ![Card page with images, prices and filters](docs/screenshots/cards.webp) | ![Statistics: key figures, cards per minute, cards per bin](docs/screenshots/statistics.webp) |
| **Sorting rules per bin** | **On the phone** |
| ![Settings with one rule for each bin](docs/screenshots/bins.webp) | <img src="docs/screenshots/phone.webp" alt="Main page on the phone" width="260"> |

- **Sorting rules:** each normal bin gets its own rule: identical cards together, hand-picked cards, or price, set, rarity, domain and type. When a bin is full, the run pauses.
- **Card page:** every card with image, price and how many we own. The search forgives typos.
- **Collection:** export as Excel or CSV.

## Reading a Card

This one is real: an old USB webcam (640 x 480) on the Pi, focused by hand. The left side shows the whole picture, the right side the magnifier on the collector number. The Pi reads exactly this area.

![Camera setup: webcam picture with the magnifier on the number SFD 008/221](docs/screenshots/camera.png)

The Pi crops the line of text in five slightly different ways and lets [Tesseract](https://github.com/tesseract-ocr/tesseract) read all of them. A card only counts as recognised if a clear majority of the readings agree and the number matches exactly one card in the card list. Everything else goes to the "unknown" bin, because an unknown card is better than one in the wrong bin.

Measured so far on 224 recreated pictures of 112 cards plus one real photo: 197 read correctly, 28 "unknown", none wrong. All of these pictures were also used for tuning; the first pass over 110 pictures it had not seen before gave 83 correct, 27 "unknown" and none wrong. A stack of real cards has not been tested yet. A photo plus reading takes about 6 seconds on the Pi 3, estimated from separate measurements (photo a good 3 seconds, reading 2.5) with a power supply that is too weak, so at half the clock speed.

## Where the Data Comes From

| What | Source | How often |
|---|---|---|
| Card list (set, number, name, rarity) | community list [riftbound-cards](https://github.com/LouisCourrian/riftbound-cards), unofficial | once a week |
| Prices | price guide and product list from [Cardmarket](https://www.cardmarket.com/) | once a week |
| Card images | the publisher's image server, scaled down | once per card |
| Collector number | our own camera, read on the Pi | per card |

The Pi downloads all of this itself and keeps it in its local database. None of it is in this repository: tests and UI screenshots use made-up cards, and the camera picture shows the corner of one of our own cards. The terms of use of these sources still have to be checked, see [open question 4](docs/open-questions.md).

## Milestones

| No. | Content | Status |
|---|---|---|
| 1 | Scaffold: backend, web UI, firmware, CI for all three parts | ✅ done |
| 2 | ESP protocol without hardware, simulated ESP for tests | 🟡 Pi side, simulated ESP and firmware state machine done, real hardware open |
| 3 | Manual mode: JOG, HOME, STATUS, live sensors, first motors | 🟡 UI done (simulation), real motors open |
| 4 | Camera and recognition | 🟡 camera setup and reading single cards done, not yet part of the run |
| 5 | Automatic cycle with special bins, pause, emergency stop | 🟡 UI and simulated run done, real cycle open |
| 6 | Collection and statistics, Excel and CSV export | 🟡 real cards and prices, scans are still simulated |
| 7 | Operation: systemd, backup timer, login, demo data, screenshots | 🟡 done and installed on a Pi 3, long-term use open |

The whole plan: [docs/project-plan.md](docs/project-plan.md).

## Architecture

```mermaid
flowchart LR
    B[Browser<br>phone or laptop] -- HTTP :8080 --> PI
    subgraph PI[Raspberry Pi 3 B+]
      API[FastAPI] --- DB[(SQLite)]
      API --- CAM[Camera + recognition]
      API --- HMI[Buttons and LEDs]
    end
    PI -- USB serial<br>text lines --> ESP[ESP32-S3]
    ESP --> M[Stepper, DC motors]
    S[Sensors, emergency stop] --> ESP
```

| Part | Task | Technology |
|---|---|---|
| Pi backend | decides: sorting logic, database, camera, serves the web UI | Python 3.11, FastAPI, uvicorn, sqlite3 |
| Web UI | control and status in the browser | React, Vite, Inter (self-hosted) |
| Firmware | executes: motors, sensors, homing, safety shutdown | ESP32-S3, PlatformIO, Arduino, C++17 |

**The Pi decides, the ESP executes.** The ESP knows no cards, but stops the motors on its own on timeout, position error, missing heartbeat or emergency stop, without waiting for the Pi. The protocol between them: [docs/protocol.md](docs/protocol.md). Hardware notes: [hardware/pinout.md](hardware/pinout.md) and [hardware/wiring.md](hardware/wiring.md).

Why Python instead of Node as in our other projects: camera (Picamera2), OpenCV and Tesseract live in the Python world, and two languages on a Pi with 1 GB RAM would be unnecessary. Why systemd instead of Docker: memory is tight, and camera access from a container is fiddly on the Pi.

## Security and Privacy

- No cloud, no CDN, no tracking. The Pi serves the font itself.
- By default the server only listens on `127.0.0.1`. It becomes reachable on the network only once the login is done (milestone 7).
- Strict security headers (Content-Security-Policy `'self'` only, no embedding in other sites), no automatic API docs.
- Errors reach the browser without details, the details only go to the log.
- Dependencies are pinned to exact versions with hashes, GitHub Actions to commit SHAs.
- The **emergency stop cuts motor power in hardware**. Software can report it, never replace it.

Known limitations and how to report vulnerabilities: [SECURITY.md](SECURITY.md).

## Configuration

Via environment variables, template in [.env.example](.env.example).

| Variable | Default | Meaning |
|---|---|---|
| `TZ` | (required) | must be `Europe/Berlin`, otherwise the server does not start |
| `RIFTSORT_HOST` | `127.0.0.1` | address the server listens on |
| `RIFTSORT_PORT` | `8080` | port of the web UI |
| `DB_PATH` | `data/riftsort.sqlite` | path to the database |
| `RIFTSORT_STATIC_DIR` | empty | folder with the built frontend, empty = API only |
| `BACKUP_KEEP_DAYS` | `14` | how many days backups are kept |

Setup on a fresh Raspberry Pi OS Lite (systemd service, `install.sh`) comes with milestone 7.

## Backup and Restore

```sh
cd pi
TZ=Europe/Berlin PYTHONPATH=src .venv/bin/python -m riftsort.backup
```

Writes `data/backups/riftsort-YYYY-MM-DD.sqlite` using `VACUUM INTO`. That gives a consistent copy even while the server is running, unlike a plain `cp`. Backups older than `BACKUP_KEEP_DAYS` are deleted.

Restore: stop the service, copy the backup file to `DB_PATH`, delete the old `-wal` and `-shm` files next to it, start the service.

## Development

This section and the ones below describe the code in this repository (0.1.1).

Requirements: Python 3.11 or newer, Node 22.12 or newer, [PlatformIO](https://platformio.org/) for the firmware.

**Backend**

```sh
cd pi
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.txt
TZ=Europe/Berlin .venv/bin/python -m pytest
TZ=Europe/Berlin PYTHONPATH=src .venv/bin/python -m riftsort.main   # http://127.0.0.1:8080
```

**Frontend**

```sh
cd frontend
npm ci
npm run dev     # http://127.0.0.1:5174, forwards /api to :8080
npm run build   # to frontend/dist, served by the backend with RIFTSORT_STATIC_DIR
```

**Firmware**

```sh
cd firmware
pio test -e native   # test the logic on your computer, no hardware needed
pio run -e esp32s3   # build
pio run -e esp32s3 -t upload && pio device monitor
```

**Tests:** 29 backend tests (pytest) and 8 firmware logic tests (Unity, native). The frontend is built in CI but has no tests of its own yet.

**Changing dependencies:** add them to `pi/pyproject.toml` and regenerate the lock files with [uv](https://docs.astral.sh/uv/). The exact command is in the header of `requirements.txt` and `requirements-dev.txt`. `--universal` makes the hashes fit Mac, CI and Pi alike. Dependabot opens update PRs weekly.

**Code conventions**

- Code, comments, commit messages and docs in English. Comments explain the *why*.
- UI text and API error messages in German, because the machine is operated by German speakers.
- Conventional Commits (`feat: …`, `fix: …`, `docs: …`).
- SQL with placeholders only, schema changes only additive via `add_column_if_missing`.
- Timestamps in UTC, time zone in production `Europe/Berlin`.
- If the protocol changes, `docs/protocol.md`, firmware and the Pi side change in the same PR.
- Anything not settled yet is listed in [docs/open-questions.md](docs/open-questions.md) and marked `OPEN:` in the code. Do not guess.
- Changes only via branch and pull request.

## Releases and Versions

| Version | Date | Content |
|---|---|---|
| 0.1.1 | 2026-11-28 | Public showcase: English docs and code comments, no functional change |
| 0.1.0 | 2026-11-23 | Scaffold |

Process: add an entry at the top of `frontend/src/changelog.js`, set the same version in `frontend/package.json`, `pi/pyproject.toml` and `pi/src/riftsort/__init__.py` (a test checks this), extend the table above, merge via PR. Once CI is green on `main`, [release.yml](.github/workflows/release.yml) creates the tag and GitHub release automatically. Never tag by hand.

The web UI shows the version at the bottom of the page, a click opens the history. If the Pi already runs a newer version, it shows "Update verfügbar".

## Project Structure

```
.
├── .github/          CI, release, Dependabot, issue and PR templates
├── pi/               everything that runs on the Raspberry Pi
│   ├── src/riftsort/ main (start, TZ check), app (routes), db, backup
│   └── tests/
├── frontend/         web UI (React, Vite)
├── firmware/         ESP32-S3 (PlatformIO), tests in test/
├── hardware/         pinout, wiring
└── docs/             project plan, protocol, cycle, open questions
```

## API

| Method | Path | Response |
|---|---|---|
| `GET` | `/api/health` | `{ "ok": true, "version": "0.1.1" }` |

Errors always come as `{ "error": "…" }` with a German message.

## Limitations and Open Questions

- The mechanics are not built yet: no real motors, sensors or automatic run (see milestones).
- Reading a card needs a USB webcam for now; the camera module comes later.
- The code in this repository is the scaffold: no control, camera, collection or login yet, so it is only reachable locally.
- Mechanics, sensors and sorting criteria are partly still open: [docs/open-questions.md](docs/open-questions.md).
- No third-party card data or images go into the repository before their terms of use have been checked.
- The firmware in this repository so far only answers `PING`; motors and sensors follow from milestone 3.

## How This Was Built

Built with AI assistance (Claude). Idea, architecture, requirements, testing and operations are ours; every change is reviewed and versioned.

## License

[MIT](LICENSE), © 2026 Aaron Penalver Höfler and Noah (LODLXD).

Riftbound is a trademark of its respective owner. Riftsort is a private hobby project and is not affiliated with or endorsed by them.
