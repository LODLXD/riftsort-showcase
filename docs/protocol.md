# Protocol Pi to ESP32

Reference for `pi/src/riftsort/esp_link.py` and `firmware/src/protocol.*`. If anything changes here, both sides and their tests must follow.

## Connection

- USB, serial port, 115200 baud, 8N1
- One message per line, ASCII, line ending `\n` (a preceding `\r` is ignored)
- Maximum line length 64 characters. The ESP discards longer lines and replies `ERR LINE_TOO_LONG`, so a transmission error cannot overflow a buffer

## Principle

**The Pi decides, the ESP executes.** The ESP knows no cards, only commands. It is responsible for safety itself: it stops the motors on timeout, position error, missing heartbeat or emergency stop, without waiting for the Pi. No movement without homing.

## Pi to ESP

| Command | Meaning | Allowed in |
|---|---|---|
| `HOME` | homing run of the turntable | `NOT_HOMED`, `IDLE` |
| `FEED` | feed one card up to the scan position | `IDLE` |
| `ROTATE <n>` | move the turntable to bin `n` | `IDLE` |
| `EJECT` | eject the card into the current bin | `IDLE` |
| `JOG <axis> <value>` | manual mode | `IDLE` |
| `STOP` | controlled stop | any state |
| `STATUS` | query state and sensors | any state |
| `PING` | heartbeat | any state |
| `RESET` | acknowledge an error | `ERROR`, `ESTOP` |

> **Assumption made when setting up, please confirm:** the plan says "commands only in IDLE". But `PING`, `STATUS`, `STOP` and `RESET` have to get through especially during a movement or an error, otherwise the heartbeat could never work. That is why they are allowed in every state. See [open-questions.md](open-questions.md).

## ESP to Pi

| Reply | Meaning |
|---|---|
| `OK <command>` | command is **finished** (for movements: target reached) |
| `ERR <code>` | command rejected or movement aborted |
| `STATE <state>` | state change, sent unprompted on every change |
| `SENS <sensor>=<value>` | sensor value, in reply to `STATUS` |
| `PONG` | reply to `PING` |

## Error codes

| Code | When |
|---|---|
| `HOPPER_EMPTY` | feeder is empty |
| `DOUBLE_FEED` | more than one card fed |
| `FEED_TIMEOUT` | card did not reach the scan position in time |
| `EJECT_TIMEOUT` | eject not confirmed in time |
| `HOME_FAIL` | limit switch not found during homing |
| `POS_ERROR` | step count and encoder differ by more than the tolerance |
| `ESTOP` | hardware emergency stop triggered |
| `NO_HEARTBEAT` | no `PING` for more than 2 s during a movement |
| `NOT_HOMED` | movement requested before homing |
| `BUSY` | command in a state where it is not allowed |
| `LINE_TOO_LONG` | line longer than 64 characters (added when setting up) |
| `UNKNOWN_COMMAND` | unknown command or invalid parameter (added when setting up) |

## States

```mermaid
stateDiagram-v2
    [*] --> BOOT
    BOOT --> NOT_HOMED
    NOT_HOMED --> HOMING: HOME
    HOMING --> IDLE: limit switch found
    IDLE --> FEEDING: FEED
    FEEDING --> IDLE
    IDLE --> ROTATING: ROTATE n
    ROTATING --> IDLE
    IDLE --> EJECTING: EJECT
    EJECTING --> IDLE
    HOMING --> ERROR: timeout / sensor error
    FEEDING --> ERROR
    ROTATING --> ERROR
    EJECTING --> ERROR
    ERROR --> IDLE: RESET (if still homed)
    ERROR --> NOT_HOMED: RESET after POS_ERROR / HOME_FAIL
    ESTOP --> NOT_HOMED: RESET
```

- From **any** state the ESP goes to `ESTOP` as soon as the emergency stop is pressed. Then `RESET` and a new `HOME`.
- In `ERROR` and `ESTOP` all motors are off.
- Movement without homing: `ERR NOT_HOMED`. Command in the wrong state: `ERR BUSY`.

> **Still to be defined (milestone 2):** axis names for `JOG`, unit of `<value>`, valid range for `ROTATE <n>` (depends on the number of bins), tolerance for `POS_ERROR`, timeouts for feed and eject, and whether `ERROR` stays homed after `RESET`. The arrows `ERROR → IDLE / NOT_HOMED` above are a proposal.
