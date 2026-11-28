# Wiring

> Will be filled in once the parts are wired. Photos of our own machine only.

```mermaid
flowchart LR
    NA[Emergency stop] -- cuts --> MV[Motor supply]
    MV --> ST[Stepper driver] --> SM[Stepper turntable]
    MV --> DT[Dual DC driver] --> DC1 & DC2
    ESP[ESP32-S3] --> ST & DT
    LS[Light barrier] & DG[Encoder] & ES[Limit switch] --> ESP
    NA -. is read .-> ESP
    PI[Raspberry Pi 3 B+] -- USB serial --> ESP
    CAM[Camera OV5647] -- CSI --> PI
    HMI[Buttons and LEDs] --- PI
    PI --> LED[Lighting]
```
