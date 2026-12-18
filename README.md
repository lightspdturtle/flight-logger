# Flight Logger

[![Build firmware](https://github.com/lightspdturtle/flight-logger/actions/workflows/build.yml/badge.svg)](https://github.com/lightspdturtle/flight-logger/actions/workflows/build.yml)

A small flight data logger: altitude, motion and GPS, saved to an SD card, with every requirement verified by a test.

Built with Claude Code to my design.

## Status
Week 1: altitude from the air-pressure sensor. Code builds and unit tests pass; parts ordered 2026-12-15.

## Files
- `docs/requirements.md`: what it must do
- `docs/test_plan.md`: how each requirement is proven, and the results
- `docs/parts.md`: every part, where it came from, and its status
- `docs/analysis/altitude_error.md`: error budget that predicts the altitude test results, with datasheet sources
- `src/main.cpp`: firmware
- `platformio.ini`: board and library settings
- `lib/altitude/altitude.h`: altitude math, kept separate so it can be unit-tested
- `test/`: unit tests, run on a computer with `pio test -e native`
- `tools/check_log.py`: checks a log file against the logging requirements (TP-04)
- `tools/error_budget.py`: computes every number in the error budget
- `.github/workflows/build.yml`: builds the firmware and runs all unit tests on every push

## Hardware (planned)
| Part | Model |
|---|---|
| Board | Adafruit ESP32-S3 Feather |
| Air pressure | SparkFun BMP581 (Qwiic) |
| Motion | LSM6DSOX (STEMMA QT) |
| GPS | u-blox M10 |
| Storage and clock | Adalogger FeatherWing (microSD plus real-time clock) |

Sensors plug in with STEMMA QT cables.

## Build and run
1. Open this folder in VS Code with the PlatformIO extension.
2. Plug in the board and click **Upload**, then **Monitor**.

## Design changes
| Date | Change | Reason |
|---|---|---|
| 2026-12-15 | Board: ESP32-S3 DevKitC to Adafruit ESP32-S3 Feather | Shares one core board with a second project; STEMMA QT port for plug-in sensors |
| 2026-12-15 | Pressure sensor: BMP390 to BMP581 | BMP390 out of stock at every distributor checked. BMP581 is Bosch's newer part with lower noise and data rates up to 240 Hz, which leaves room if the vehicle turns out to be a rocket. Only the sensor-reading code changed; the altitude math and its unit tests did not. |
| 2026-12-17 | Vehicle: model rocket, with car tests first | Real flight phases, and a peak altitude that can be predicted in OpenRocket and then measured. Logging rate rises from 50 to 100 per second because the boost lasts only 1 to 2 seconds. Details in `docs/requirements.md` under Decisions. |
| 2026-12-17 | First flight: a friend's camera drone; rocket becomes optional | Free, repeatable and gentle on the logger, and the drone records its own altitude, giving an independent measurement to compare against. |
