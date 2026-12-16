# Flight Logger: Test Plan

Every test records: date, firmware version (git commit), setup photo, raw data file, and pass or fail.

| Test | Covers | Method | Pass if |
|---|---|---|---|
| TP-01 Stair test | FL-REQ-001, 002 | Measure stair height with a tape measure. Start at the bottom, wait 30 s, carry the logger up, wait 30 s. Repeat 5 times. | Average error ≤ 1.0 m on every run |
| TP-02 Still drift | FL-REQ-003 | Leave on a table indoors for 10 minutes. | Altitude stays within ±1.0 m |
| TP-03 Tilt and spin | FL-REQ-004, 005 | Lay flat on each of 6 sides; each should read about 1 g on one axis. Rotate slowly by a known 90°. | Within 0.05 g of 1 g; rotation within 5° |
| TP-04 Long log | FL-REQ-010 to 012, 014 | Log for 30 minutes, then run `python tools/check_log.py LOGFILE`. | Rate ≥ 50 per second, no gap > 100 ms |
| TP-05 GPS loss | FL-REQ-006, 013 | Walk outside, then indoors, then back out. | GPS fields blank indoors, sensor data never stops |
| TP-06 Battery and weight | FL-REQ-020, 021 | Full charge, log until it stops. Weigh on a kitchen scale. | ≥ 60 minutes, < 100 g |

## Results
| Test | Date | Commit | Result | Notes |
|---|---|---|---|---|
| TP-01 | | | | |
| TP-02 | | | | |
| TP-03 | | | | |
| TP-04 | | | | |
| TP-05 | | | | |
| TP-06 | | | | |

## Predictions from analysis
Made before any hardware, in `analysis/altitude_error.md`. Compare each result with its prediction.

| Test | Predicted | Conditions to record |
|---|---|---|
| TP-01 | Error about 0.27 m on a 10 m climb (bad case 0.62 m): pass | Stairwell air temperature; hold the logger at the same height on each floor; average the last 20 s at each level |
| TP-02 | Under 0.2 m from the sensor; weather adds 0.23 m at 0.5 hPa per 3 h, 0.69 m at 1.5 | Nearest weather station's pressure tendency and its start and end pressure; run only under 1 hPa per 3 h; power on 5 minutes before starting |
