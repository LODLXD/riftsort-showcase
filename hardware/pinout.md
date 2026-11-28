# Pinout

> Not defined yet (see [open-questions.md](../docs/open-questions.md), item 9). Only fill this in once it is wired, then use the same numbers in the code.

## Voltages

- Raspberry Pi and ESP32-S3 GPIOs run at **3.3 V** and are not 5 V tolerant. 5 V sensors need a level shifter or voltage divider.
- Motors have their own power supply. Connect the grounds of motor supply, ESP and Pi.
- The **emergency stop cuts motor power** in hardware. The ESP also reads it, but never relies on that alone.

## ESP32-S3

| Function | Pin | Note |
|---|---|---|
| Stepper STEP | open | |
| Stepper DIR | open | |
| Stepper ENABLE | open | motors off = driver disabled |
| DC1 | open | purpose open (question 1) |
| DC2 | open | purpose open (question 1) |
| Light barrier | open | position open (question 2) |
| Encoder | open | type open (question 3) |
| Homing limit switch | open | |
| Emergency stop (read) | open | |

## Raspberry Pi

| Function | GPIO | Note |
|---|---|---|
| Button start | open | |
| Button pause | open | |
| Button stop | open | |
| LED status | open | |
| LED error | open | |
| Camera lighting | open | switch via transistor/MOSFET, not directly from the GPIO |
| Camera OV5647 | CSI | ribbon cable |
| ESP32-S3 | USB | serial port, 115200 baud |
