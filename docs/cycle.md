# Automatic Cycle

How the Pi works in AUTO mode. Implemented in `pi/src/riftsort/cycle.py` (milestone 5).

> Placeholder for Noah's flowchart. Until then this is a sketch based on the project plan.

```mermaid
flowchart TD
    S([Start]) --> H[HOME]
    H --> F[FEED]
    F -- ERR HOPPER_EMPTY --> E([End run, message in UI and LED])
    F -- ERR DOUBLE_FEED --> X[Bin error / double feed] --> P
    F -- OK --> C[Photo, crop collector number, OCR, lookup]
    C --> R{Sorting rule}
    R -- recognition uncertain --> U[Bin unknown]
    R -- target bin full --> V[Overflow bin or pause with message]
    R -- target bin --> Z[ROTATE bin]
    U --> Z
    V --> Z
    Z --> J[EJECT]
    J --> D[DB entry, fill level +1, update UI]
    D --> P{Pause pressed?}
    P -- yes --> A([stop after this cycle])
    P -- no --> F
```

## Steps

1. Start: `HOME`, wait for `OK`
2. `FEED`
   - `ERR HOPPER_EMPTY`: end the run, message in UI and LED
   - `ERR DOUBLE_FEED`: cards into the error bin, continue
3. Photo, crop of the collector number, OCR, lookup in the card database
4. Apply the sorting rules, determine the target bin
   - recognition uncertain: bin "unknown"
   - target bin full: overflow bin or pause with a message
5. `ROTATE <bin>`, wait for `OK`
6. `EJECT`, wait for `OK`
7. DB entry (card, bin, time, confidence, image path), fill level +1, update UI
8. Pause pressed: stop after this cycle. Otherwise continue with 2.

## Modes

| Mode | Meaning |
|---|---|
| AUTO | cycle is running |
| PAUSE | stops after the current cycle |
| MANUAL/JOG | single commands from the UI, only while AUTO is off |
| E-STOP | motor power cut in hardware, then `RESET` and `HOME` |

Fixed special bins: "unknown", "error / double feed", optionally overflow.

> **Open:** on `DOUBLE_FEED` the card is not on the turntable yet. How it gets into the error bin (`ROTATE` to the error bin + `EJECT`?) depends on the mechanics of DC1/DC2.
