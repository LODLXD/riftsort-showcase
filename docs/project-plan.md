# Riftsort: Project Plan

> The original brief the repository was set up from (as of 2026-11-23). Decisions made afterwards are in [open-questions.md](open-questions.md).

## 1. What it is about

Riftsort is a home-built sorting machine for Riftbound trading cards, built by Aaron and Noah. A stack of cards goes into a feeder, each card is photographed on its own, identified by its collector number and sorted into the right bin by a turntable. Every sorted card ends up in a database, so a collection overview comes along for free.

- For ourselves, not a product
- Runs on a local Wi-Fi network, not on the internet
- Web UI in the browser (phone or laptop), protected by a password
- Operated at the machine with real buttons and LEDs, no touch display

## 2. Hardware

| Part | Task |
|---|---|
| Raspberry Pi 3 B+ (1 GB) | main computer: web UI, camera, recognition, database, sequence control in automatic mode |
| Camera OV5647 (5 MP, CSI) | photo of the card at the scan position, fixed focus at about 10 to 15 cm |
| LED lighting | even light for recognition, switched by the Pi |
| ESP32-S3 | drive controller: motors, sensors, homing, timeouts, emergency stop monitoring. Knows no cards, only commands |
| Stepper + driver | turntable |
| DC1 + DC2 + dual driver | feed and eject (assignment still open) |
| Light barrier | card detected (position and purpose still open) |
| Encoder | actual position of the turntable, plausibility check against the step count |
| Limit switch | homing of the turntable |
| Analog HMI | buttons start, pause, stop + status LEDs on the Pi's GPIOs |
| Emergency stop | cuts motor power in hardware, also read by the ESP. Never software only |

Connection Pi to ESP: USB (serial port), text lines, 115200 baud.

## 3. Division of roles (binding)

- **The Pi decides, the ESP executes.** All sorting logic, the database and the UI live on the Pi.
- **The ESP is responsible for safety:** it stops the motors itself on timeout, position error, missing heartbeat or emergency stop, without waiting for the Pi.
- **No movement without homing.**

## 4. Protocol Pi to ESP

Pi to ESP:

```
HOME                 homing run of the turntable
FEED                 feed one card up to the scan position
ROTATE <n>           move the turntable to bin n
EJECT                eject the card into the current bin
JOG <axis> <value>   manual mode (only in state IDLE)
STOP                 controlled stop
STATUS               query state + sensors
PING                 heartbeat
RESET                acknowledge an error
```

ESP to Pi:

```
OK <command>
ERR <code>
STATE <state>
SENS <sensor>=<value>
PONG
```

Error codes: `HOPPER_EMPTY`, `DOUBLE_FEED`, `FEED_TIMEOUT`, `EJECT_TIMEOUT`, `HOME_FAIL`, `POS_ERROR`, `ESTOP`, `NO_HEARTBEAT`, `NOT_HOMED`, `BUSY`

`POS_ERROR` compares step count and encoder. If they differ by more than a tolerance, the ESP stops and reports the error.

ESP states:

```
BOOT -> NOT_HOMED -> (HOME) -> HOMING -> IDLE
IDLE -> FEEDING  -> IDLE
IDLE -> ROTATING -> IDLE
IDLE -> EJECTING -> IDLE
any state -> ERROR  (timeout/sensor error, motors off, waits for RESET)
any state -> ESTOP  (hardware emergency stop, then RESET + new HOME)
```

- Commands only in IDLE, otherwise `ERR BUSY`
- Movement without homing: `ERR NOT_HOMED`
- No PING for more than 2 s during a movement: stop motors, `ERR NO_HEARTBEAT`

The full reference is [protocol.md](protocol.md).

## 5. Automatic cycle (Pi)

1. Start: `HOME`, wait for OK
2. `FEED`
   - `ERR HOPPER_EMPTY`: end the run, message in UI and LED
   - `ERR DOUBLE_FEED`: cards into the error bin, continue
3. Photo, crop of the collector number, OCR, lookup in the card database
4. Apply the sorting rules, determine the target bin
   - recognition uncertain: bin "unknown"
   - target bin full: overflow bin or pause with a message
5. `ROTATE <bin>`, wait for OK
6. `EJECT`, wait for OK
7. DB entry (card, bin, time, confidence, image path), fill level +1, update UI
8. Pause pressed: stop after this cycle. Otherwise continue with 2.

Modes: AUTO, PAUSE, MANUAL/JOG (only while AUTO is off), E-STOP.
Fixed special bins: "unknown", "error / double feed", optionally overflow.

Details and flowchart: [cycle.md](cycle.md).

## 6. Deviations from our usual stack, and why

| Usual | Riftsort | Reason |
|---|---|---|
| Backend Node + Express | **Python 3 + FastAPI** | camera (Picamera2), OpenCV and Tesseract live in the Python world. Two languages on the Pi would be unnecessary |
| Tests vitest + supertest | **pytest + httpx (TestClient)** | matches the Python backend |
| Running with Docker Compose | **systemd service directly on the Pi** | the Pi 3 B+ has only 1 GB RAM, and camera access from Docker is fiddly on the Pi |
| Tailscale sidecar | **dropped** | runs on a Wi-Fi network we do not control, protected by a password |
| Tool without login | **tool with a single password** | foreign network, no VPN. No account system, just one login with a bcrypt hash and session cookie |
| One project | **monorepo with firmware** | the ESP firmware belongs to the same system and must match the protocol |

Everything else follows our usual conventions: Conventional Commits in English, code and docs in English with UI text in German, `TZ=Europe/Berlin`, no CDNs and no tracking, self-hosted fonts, no real data or host names, lock files, Actions pinned by SHA, automatic dependency updates, changelog in the app, release.yml, issue and PR templates, SECURITY.md.

## 7. Stack

- **Pi backend:** Python 3.11 (as in Raspberry Pi OS Bookworm Lite), FastAPI, uvicorn, sqlite3 from the standard library (no ORM, placeholder SQL only), pyserial, Picamera2, OpenCV (headless), pytesseract, gpiozero, bcrypt. Dependencies pinned (`requirements.txt` with hashes)
- **Frontend:** React + Vite, served as static files by the backend. Live status via WebSocket or server-sent events
- **Database:** SQLite in WAL mode
- **Firmware:** ESP32-S3, PlatformIO, Arduino framework, C++. Stepper e.g. with AccelStepper or FastAccelStepper
- **Target OS:** Raspberry Pi OS Lite 64-bit, no desktop, zram enabled

## 8. Repository structure (target)

```
riftsort/
├── .github/
│   ├── workflows/ci.yml          backend tests, frontend build, firmware build
│   ├── workflows/release.yml
│   ├── scripts/release-info.mjs
│   ├── ISSUE_TEMPLATE/
│   └── pull_request_template.md
├── pi/                           everything that runs on the Raspberry Pi
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── src/riftsort/
│   │   ├── main.py               entry point: TZ check, start server
│   │   ├── app.py                FastAPI app, routes, error handlers
│   │   ├── db.py                 schema, additive migrations
│   │   ├── backup.py             VACUUM INTO + rotation
│   │   ├── auth.py               password login, session
│   │   ├── esp_link.py           serial connection, protocol, heartbeat
│   │   ├── cycle.py              automatic cycle as a state machine
│   │   ├── camera.py             photo + lighting
│   │   ├── recognition.py        crop, OCR, lookup, confidence
│   │   ├── sorting.py            sorting rules -> target bin
│   │   ├── hmi.py                buttons and LEDs via GPIO
│   │   └── routes/
│   └── tests/
│       ├── fake_esp.py           simulated ESP for tests without hardware
│       └── ...
├── frontend/
│   ├── index.html, vite.config.js
│   └── src/
│       ├── main, App, style.css
│       ├── api.js
│       ├── changelog.js
│       └── components/
├── firmware/                     ESP32-S3
│   ├── platformio.ini
│   ├── src/main.cpp
│   ├── src/protocol.*            parse commands, send replies
│   ├── src/statemachine.*        states from section 4
│   ├── src/motion.*              stepper, DC motors
│   ├── src/sensors.*             light barrier, encoder, limit switch, emergency stop
│   └── test/                     unit tests for protocol and states (native)
├── hardware/
│   ├── pinout.md                 ESP and Pi pins, voltages
│   └── wiring.md
├── deploy/
│   ├── riftsort.service          systemd unit
│   └── install.sh                setup on a fresh Pi OS Lite
├── docs/
│   ├── protocol.md               section 4 as a reference
│   ├── cycle.md                  section 5 + flowchart
│   └── screenshots/
├── scripts/
│   ├── seed-demo.py
│   └── readme-screenshots.*
├── .editorconfig, .gitignore, .env.example
└── LICENSE, SECURITY.md, README.md
```

## 9. Data model (first draft)

- `cards`: card master data (set, collector number, name, rarity, colour/domain, type). Imported from a card list
- `bins`: bins (number, label, capacity, fill level, special bin yes/no)
- `sort_rules`: rule -> bin (e.g. by set, rarity or domain), with priority
- `runs`: sorting runs (start, end, count, errors)
- `scans`: every card of a run (run, card or null, recognised text, confidence, bin, image path, time)
- `settings`: password hash, camera and recognition parameters

Timestamps in UTC. Migrations additive only.

## 10. Milestones

1. **Scaffold** for Pi, web UI and firmware. Health check + first tests, CI for all three parts
2. **ESP protocol without hardware:** firmware with state machine and protocol, motors as placeholders first. On the Pi side `esp_link.py` + `fake_esp.py`, tests for all commands and error codes
3. **Manual mode:** UI page with JOG, HOME, STATUS and live sensors. First real motors attached
4. **Camera + recognition:** photo, crop of the collector number, Tesseract, lookup. Test images in the repo (our own photos, no third-party images)
5. **Automatic cycle:** `cycle.py` complete, special bins, pause and emergency stop
6. **Collection and statistics:** overview in the UI, CSV export
7. **Operation:** systemd, backup, login, README with demo data and screenshots

Every milestone via branch + PR, with tests.

## 11. Open questions before starting

To be settled by Aaron and Noah, not guessed:

1. What exactly do DC1 and DC2 do (feed, eject, singulation)?
2. Where is the light barrier, and should it detect double feeds or an empty hopper?
3. Encoder: incremental or absolute (e.g. AS5600)? How many bins does the turntable have?
4. Where does the card list (set, collector number, name) come from? Check the source and its terms of use, invent nothing
5. Which criteria to sort by (set, rarity, domain, type, duplicates)?
6. ~~Accent colour as hex, license~~ settled: `#C8A24A`, MIT (Aaron and Noah)
7. ~~Port for the web UI on the local network~~ settled: 8080
