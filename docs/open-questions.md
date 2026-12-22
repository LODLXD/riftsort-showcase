# Open Questions and Decisions

Whatever is open here is **not guessed** in the code. Places that depend on it are marked `OPEN:` in the code.

## Open

| No. | Question | Affects | Needed from |
|---|---|---|---|
| 1 | What exactly do DC1 and DC2 do (feed, eject, singulation)? | `firmware/src/motion.*`, wiring | milestone 3 |
| 2 | Where is the light barrier, and should it detect double feeds or an empty hopper? | `firmware/src/sensors.*`, error codes | milestone 3 |
| 3 | Incremental or absolute encoder (e.g. AS5600)? The turntable is planned with 20 bins, probably including the two special bins | `POS_ERROR`, `ROTATE <n>`, table `bins` | milestone 2/3 |
| 4 | Card list, prices and images: the sources are settled (see the README), their terms of use still have to be checked before anything is redistributed | table `cards`, import | milestone 4 |
| 5 | Should different versions of the same card share a bin? The sorting criteria themselves are settled: one rule per bin | `sorting.py`, table `sort_rules` | milestone 5 |
| 6 | Are `PING`, `STATUS`, `STOP`, `RESET` allowed in every state (see [protocol.md](protocol.md))? | firmware state machine | milestone 2 |
| 7 | Axes and units for `JOG`, timeouts, tolerance for `POS_ERROR` | protocol | milestone 2 |
| 8 | How does a card get into the error bin on `DOUBLE_FEED`? | `cycle.py`, mechanics | milestone 5 |
| 9 | Which GPIOs on the Pi for buttons and LEDs, which pins on the ESP? | [hardware/pinout.md](../hardware/pinout.md) | milestone 3 |

## Decided

| Date | Decision |
|---|---|
| 2026-11-23 | Accent colour `#C8A24A` (gold) |
| 2026-11-23 | MIT license, copyright Aaron Penalver Höfler and Noah (LODLXD) |
| 2026-11-23 | Web UI on port 8080. Until the login exists (milestone 7) the server only listens on `127.0.0.1` |
| 2026-11-23 | Web UI without PWA and offline mode: a machine control must never show a stale state from the cache |
| 2026-11-28 | Public repository `riftsort-showcase` with a fresh history; code, comments, commits and docs in English, UI and API messages stay German |
| 2026-11-28 | Dependabot instead of Renovate, because Renovate is not installed for this account |
