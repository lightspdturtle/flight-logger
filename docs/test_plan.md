# Flight Logger: Test Plan

Every test records: date, firmware version (git commit), setup photo, raw data file, and pass or fail.

Order: bench and walking tests (TP-01 to TP-06), then the car drive (TP-07), then the drone flight (TP-08), then the optional rocket flight (TP-09). Each stage must pass before the next, so the logger only flies once it has worked on the ground.

| Test | Covers | Method | Pass if |
|---|---|---|---|
| TP-01 Stair test | FL-REQ-001, 002 | Measure stair height with a tape measure. Start at the bottom, wait 30 s, carry the logger up, wait 30 s. Repeat 5 times. | Average error ≤ 1.0 m on every run |
| TP-02 Still drift | FL-REQ-003 | Leave on a table indoors for 10 minutes. Remove the weather as described under "TP-02 weather correction". | Corrected altitude stays within ±1.0 m |
| TP-03 Tilt and spin | FL-REQ-004, 005 | Lay flat on each of 6 sides; each should read about 1 g on one axis. Rotate slowly by a known 90°. | Within 0.05 g of 1 g; rotation within 5° |
| TP-04 Long log | FL-REQ-010 to 012, 014 | Log for 30 minutes, then run `python tools/check_log.py LOGFILE`. | Rate ≥ 100 per second, no gap > 100 ms |
| TP-05 GPS loss | FL-REQ-006, 013 | Walk outside, then indoors, then back out. | GPS fields blank indoors, sensor data never stops |
| TP-06 Battery and weight | FL-REQ-020, 021 | Full charge, log until it stops. Weigh on a kitchen scale. | ≥ 60 minutes, < 100 g |
| TP-07 Car drive | FL-REQ-006, 011, 013 | Secure the logger in the car with a view of the sky. Drive at least 30 minutes on a route with a hill and a tunnel or parking garage. Run `python tools/check_log.py LOGFILE`. Compare the altitude change over the hill with a map's elevation. | Checker passes; GPS track matches the route; sensor data continues while GPS is lost |
| TP-08 Drone flight | FL-REQ-007, 010, 015, 023, 024 | The drone's owner flies and is responsible for the rules and the site. Before flight: weigh the logger, mount it under the drone in a foam-filled case with a backup tether, clear of the camera, sensors and propellers. Flight: 30 s on the ground, climb to about 30 m, hover 60 s, climb to about 60 m, hover 60 s, descend and land, 30 s on the ground. Afterwards export the drone's flight log and run `python tools/check_log.py LOGFILE --min-duration-s 60`. | Checker passes; peak altitude and both hover altitudes recorded; logger works after landing. The logger's hover altitudes are compared with the drone's own log and reported, but that comparison is not pass or fail: the drone's altitude has its own error |
| TP-09 Rocket flight (optional) | FL-REQ-007, 010, 015, 022, 023, 024 | Before flight: check the payload bay vents, simulate the flight in OpenRocket and write down the predicted peak altitude. Fly at a club launch, in Light's own rocket or a club member's. Run `python tools/check_log.py LOGFILE --min-duration-s 60`. | Log covers pad to landing with no gap > 100 ms; peak altitude recorded; logger works after landing. The peak altitude is compared with the OpenRocket prediction and reported, but that comparison is not pass or fail: it tests the simulation as much as the logger |

## Results
| Test | Date | Commit | Result | Notes |
|---|---|---|---|---|
| TP-01 | | | | |
| TP-02 | | | | |
| TP-03 | | | | |
| TP-04 | | | | |
| TP-05 | | | | |
| TP-06 | | | | |
| TP-07 | | | | |
| TP-08 | | | | |
| TP-09 | | | | |

## Predictions from analysis
Made before any hardware, in `analysis/altitude_error.md`. Compare each result with its prediction.

| Test | Predicted | Conditions to record |
|---|---|---|
| TP-01 | Error about 0.27 m on a 10 m climb (bad case 0.62 m): pass | Stairwell air temperature; hold the logger at the same height on each floor; average the last 20 s at each level |
| TP-02 | Under 0.2 m after the weather correction; the correction itself adds about 0.02 m | Station name, its 3-hour pressure tendency and report time; power on 5 minutes before starting |

## TP-02 weather correction
Outdoor pressure changes with the weather, and the logger reads that as climbing or sinking. TP-02 takes it out, the way pilots set their altimeter to the local pressure.

1. Before starting, look up the nearest airport weather station's 3-hour pressure tendency in hPa, for example on aviationweather.gov (the METAR remark `5appp`; `ppp` is tenths of hPa, and `a` = 0 to 3 means rising, 5 to 8 falling). Record the station, the report time and the tendency. Rising is positive.
2. Skip the test if the tendency is 3 hPa per 3 h or more. A front is passing and the change is not steady enough to remove.
3. Power the logger on, wait 5 minutes, then log for 10 minutes.
4. Corrected altitude at time t (minutes from the start) = logged altitude + 0.0463 × tendency × t.

Example: tendency +1.5 hPa per 3 h. After 10 minutes the weather alone makes the logger read 0.69 m low, and the correction adds 0.0463 × 1.5 × 10 = 0.69 m back.

Why the tendency and not the station's start and end pressure: stations report hourly, rounded to 0.1 hPa. That rounding alone is up to 0.83 m of altitude. The tendency spreads the same 0.1 hPa rounding over 3 hours, which leaves about 0.02 m over 10 minutes. The derivation is in `analysis/altitude_error.md`.
