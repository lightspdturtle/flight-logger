# Flight Logger: Requirements

Version 0.1 (draft). Each requirement has an ID, a way to verify it, and a test in `test_plan.md`.

Verification methods: **T** = Test, **I** = Inspection, **A** = Analysis.

## Sensing
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-001 | Measures altitude relative to the starting point. | T | TP-01 |
| FL-REQ-002 | Relative altitude is accurate to within 1.0 m over a 3 to 10 m height change. | T, A | TP-01 |
| FL-REQ-003 | Altitude reading drifts less than 1.0 m over 10 minutes while sitting still, after removing the change in outdoor pressure. | T, A | TP-02 |
| FL-REQ-004 | Measures acceleration on 3 axes, range at least ±16 g. | T, I | TP-03 |
| FL-REQ-005 | Measures rotation rate on 3 axes. | T | TP-03 |
| FL-REQ-006 | Records GPS position and time when a signal is available. | T | TP-05 |

## Logging
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-010 | Logs altitude and motion data at least 50 times per second. | T | TP-04 |
| FL-REQ-011 | Logs 30 minutes with no gaps longer than 100 ms. | T | TP-04 |
| FL-REQ-012 | Each record has a timestamp in milliseconds since power-on. | I | TP-04 |
| FL-REQ-013 | Keeps logging sensor data when GPS loses signal. | T | TP-05 |
| FL-REQ-014 | Logs are saved as CSV files readable on a normal computer. | I | TP-04 |

## Power and physical
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-020 | Runs at least 60 minutes on battery. | T | TP-06 |
| FL-REQ-021 | Total weight under 100 g, including battery and case. | I | TP-06 |

## Open questions
- Which vehicle (rocket, drone or car) sets the final g-range and weight limits? Decide by week 4.
- Whether 50 per second is fast enough for a rocket launch. Rockets may need 100 or more.



## Decisions
- 2026-12-16: FL-REQ-003 reworded to remove the change in outdoor pressure. As first written it measured the weather as well as the sensor, so a perfect sensor could fail on a stormy day. No barometer can tell weather from climb; aircraft solve this by setting the altimeter to local pressure (QNH), and TP-02 now does the same correction. See `analysis/altitude_error.md`.

## Analyses
- `analysis/altitude_error.md`: error budget for FL-REQ-002 and FL-REQ-003; predicts TP-01 and TP-02 before hardware.
