# Flight Logger: Requirements

Version 0.3 (draft, 2026-12-17). Vehicles: car drive, then a camera drone flight, then an optional rocket flight. Each requirement has an ID, a way to verify it, and a test in `test_plan.md`.

Verification methods: **T** = Test, **I** = Inspection, **A** = Analysis.

## Sensing
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-001 | Measures altitude relative to the starting point. | T | TP-01 |
| FL-REQ-002 | Relative altitude is accurate to within 1.0 m over a 3 to 10 m height change. | T, A | TP-01 |
| FL-REQ-003 | Altitude reading drifts less than 1.0 m over 10 minutes while sitting still, after removing the change in outdoor pressure. | T, A | TP-02 |
| FL-REQ-004 | Measures acceleration on 3 axes, range at least ±16 g. | T, I | TP-03 |
| FL-REQ-005 | Measures rotation rate on 3 axes. | T | TP-03 |
| FL-REQ-006 | Records GPS position and time when a signal is available. | T | TP-05, TP-07 |
| FL-REQ-007 | Records the flight's peak altitude above the takeoff point. | T | TP-08, TP-09 |

## Logging
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-010 | Logs altitude and motion data at least 100 times per second. | T | TP-04, TP-08, TP-09 |
| FL-REQ-011 | Logs 30 minutes with no gaps longer than 100 ms. | T | TP-04, TP-07 |
| FL-REQ-012 | Each record has a timestamp in milliseconds since power-on. | I | TP-04 |
| FL-REQ-013 | Keeps logging sensor data when GPS loses signal. | T | TP-05 |
| FL-REQ-014 | Logs are saved as CSV files readable on a normal computer. | I | TP-04 |
| FL-REQ-015 | Keeps logging from takeoff to landing (on a rocket, through launch and parachute deployment). | T | TP-08, TP-09 |

## Power and physical
| ID | Requirement | Verify | Test |
|---|---|---|---|
| FL-REQ-020 | Runs at least 60 minutes on battery. | T | TP-06 |
| FL-REQ-021 | Total weight under 100 g, including battery and case. | I | TP-06 |
| FL-REQ-022 | Survives a parachute landing with its log intact (rocket only). | T | TP-09 |
| FL-REQ-023 | The pressure sensor reads outside air but is shielded from direct airflow: a foam-filled case on the drone, vent holes in a rocket's payload bay. | I | TP-08, TP-09 |
| FL-REQ-024 | Mounts on the vehicle with a backup tether, and blocks none of its sensors, camera or propellers. | I | TP-08, TP-09 |

## Open questions
- Which drone model, and how much can it carry safely? Small drones under 250 g cannot carry the logger. The answer may tighten FL-REQ-021.
- Optional rocket flight (TP-09): the logger can fly in a club member's rocket rather than one of Light's own. If a rocket is used, its payload bay must hold the logger and OpenRocket must predict a peak acceleration under 14 g, leaving margin below the ±16 g sensor range (FL-REQ-004). Buying anything needs Light's yes.



## Decisions
- 2026-12-17 (later): The first flight is on a friend's camera drone, flown by its owner; the rocket becomes optional. The drone is free, can fly on any calm day and lands gently. Above all, it records its own altitude and GPS, so the logger can be compared with a second, independent measurement, which a rocket cannot give. The cost is propeller downwash over the pressure sensor (FL-REQ-023). The 100 per second rate stays, so the rocket remains possible.
- 2026-12-17: Vehicle is a model rocket, with car tests first. A rocket has real flight phases (boost, coast, peak, parachute, landing) and its peak altitude can be predicted in OpenRocket, then measured. The car drive (TP-07) checks GPS and long logs at no cost and no risk before the logger flies. The boost lasts 1 to 2 seconds, so FL-REQ-010 rises from 50 to 100 readings per second; the firmware will aim for 120 so that timing jitter cannot drop a 1-second window below 100. Drone was rejected (needs a drone; propeller wash disturbs the pressure readings); car alone was rejected (not a flight).
- 2026-12-16: FL-REQ-003 reworded to remove the change in outdoor pressure. As first written it measured the weather as well as the sensor, so a perfect sensor could fail on a stormy day. No barometer can tell weather from climb; aircraft solve this by setting the altimeter to local pressure (QNH), and TP-02 now does the same correction. See `analysis/altitude_error.md`.

## Analyses
- `analysis/altitude_error.md`: error budget for FL-REQ-002 and FL-REQ-003; predicts TP-01 and TP-02 before hardware.
