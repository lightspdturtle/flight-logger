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
