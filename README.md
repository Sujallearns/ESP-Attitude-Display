# ESP8266 Attitude Display

An educational desktop pitch-and-roll display driven by an ADXL345 accelerometer and an ESP8266. Built to learn sensor interfacing, I²C, calibration, serial communication and coordinate transformations.

**Status:** the original hardware/software combination was demonstrated by the project author. Calibration is provisional; this is not a flight instrument. The packaged Python version adds port selection and basic serial-error reporting; 

## What it does

- Reads a three-axis accelerometer over I²C.
- Applies sensor-specific offset and scale corrections.
- Estimates static or gently moving tilt from the acceleration vector.
- Sends newline-terminated `pitch,roll` values at 115200 baud.
- Draws a moving sky/ground horizon with a fixed aircraft reference in Tkinter.
- Clips the displayed pitch to ±30° and roll to ±60°.

This measures **attitude (orientation)**, not altitude (height). It does not measure yaw.
## Hardware and software

| Item | Used in this build |
|---|---|
| Controller | NodeMCU-style ESP8266 with ESP-12E module |
| Sensor | ADXL345 breakout, address `0x53` |
| Connections | Breadboard, soldered headers, jumper wires |
| Computer connection | Micro-USB data cable |
| Firmware environment | Arduino IDE with ESP8266 board support |
| Libraries | Adafruit ADXL345, Adafruit Unified Sensor and dependencies |
| Desktop | Python 3, Tkinter and pyserial |

No gyroscope is present. An Arduino Uno and joystick were used during earlier development, but are not required for this sensor-driven version.

## Limitations

- Acceleration from shaking or translation is mistaken for tilt; no gyroscope fusion is implemented.
- Sensor-specific calibration is approximate and should be repeated for another module.
- Static total-acceleration checks do not establish angle accuracy.
- Pitch uses a limited-range tilt formula; this is not an all-orientation estimator. Roll becomes ill-conditioned near a vertical X axis.
- Display values are clipped, so the readout also stops at ±30° pitch and ±60° roll.
- No smoothing, logging, reconnect loop or stale-data timeout is implemented. If the stream stops without a serial exception, the last display remains visible.
- A detected serial error changes the window title; restart after reconnecting. Frozen angles are not a live measurement.

# Documentation and references

- [ADXL345 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf)
- [ADXL345 quick-start guide](https://www.analog.com/en/resources/app-notes/an-1077.html)
- [Adafruit ADXL345 library](https://github.com/adafruit/Adafruit_ADXL345)
- [ESP8266 Arduino installation](https://arduino-esp8266.readthedocs.io/en/stable/installing.html)
- [I²C specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf)
