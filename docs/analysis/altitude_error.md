# Altitude error budget (FL-REQ-002, FL-REQ-003)

2026-12-16 · Analysis before hardware · Predicts the results of TP-01 and TP-02

Every number here comes from `python tools/error_budget.py`. Change an assumption in that script, re-run it, and update this page.

## Question
Will the BMP581, with the firmware settings in `src/main.cpp`, meet:
- **FL-REQ-002**: relative altitude within 1.0 m over a 3 to 10 m height change (TP-01, stair test), and
- **FL-REQ-003**: drift under 1.0 m over 10 minutes sitting still (TP-02)? (Since reworded: see "Decision" below.)

## Answer
| Requirement | Predicted error, typical | Predicted error, bad case | Prediction |
|---|---|---|---|
| FL-REQ-002 (TP-01) | 0.27 m | 0.62 m (root-sum-square) | **Pass**, with margin |
| FL-REQ-003 (TP-02) | 0.70 m | 2.78 m | **Pass only on a calm day** as first written. The weather, not the sensor, decided it. After the rewording: under 0.21 m, **pass** |

The sensor itself is not the problem. The biggest errors come from the air:
- **TP-01:** the altitude formula assumes 15 °C air. Indoors at 22 °C it reads about 2.4 % short, which is 0.24 m on a 10 m climb.
- **TP-02:** outdoor pressure changes with the weather. A normal change of 1.5 hPa over 3 hours looks like 0.69 m of "drift" in 10 minutes. The 1.0 m budget is used up at 2.2 hPa per 3 hours, which happens whenever a weather front passes.

## Sources
Bosch Sensortec BMP581 datasheet, document BST-BMP581-DS004-13:

| Figure | Value | Where |
|---|---|---|
| Relative pressure accuracy | ±0.4 Pa typical (900 to 1100 hPa, 25 °C, 1 kPa steps) | Table 1, p.8 |
| Offset temperature coefficient (TCO) | ±0.5 Pa/K typical | Table 1, p.9 |
| Short-term drift | ±1.5 Pa typical over 24 h at constant pressure and temperature | Table 1, p.9 |
| RMS noise at pressure oversampling ×16 | 0.21 Pa | Table 9, p.19 |
| Maximum data rate, pressure ×16 and temperature ×2 | 80 Hz (the firmware uses 50 Hz) | Table 7, p.17 |
| IIR filter, coefficient 3 | bandwidth 0.0459 × data rate = 2.3 Hz at 50 Hz | Table 10, p.21 |

## Method
1. **Sensitivity.** The firmware computes `h = 44330 × (1 − (p/p0)^(1/5.255))`. Near sea level its slope is 0.0833 m per pascal, or 12.0 Pa per metre. Every pressure error below is multiplied by this slope.
2. **Noise.** The sensor's IIR filter with coefficient 3 averages each reading with the previous ones (weight 1/4 on the newest). For random noise that cuts the RMS by a factor of 0.378: 0.21 Pa becomes 0.079 Pa, or 0.66 cm. The budget uses 4 sigma, so it covers the largest single reading in a 10-minute log.
3. **Formula assumption.** The constant 44330 m bakes in an air temperature of 288.15 K (15 °C). From the hypsometric equation, height per pascal is proportional to absolute air temperature. So warmer air makes the formula read short by (T − 288.15)/288.15 of the climb.
4. **Weather.** Weather stations report pressure tendency in hPa per 3 hours. The budget assumes 1.5 hPa per 3 h as typical and 6 hPa per 3 h as a passing front. Those are assumptions, not measurements.
5. **Combining.** The terms are independent, so they combine as root-sum-square. The straight sum, every bad case at once, is also shown as an upper bound.

## TP-01 stair test: error in a 10 m climb (limit 1.0 m)
| Term | Typical (m) | Bad case (m) | Basis |
|---|---|---|---|
| Sensor noise (one reading, 4 sigma) | 0.026 | 0.026 | Table 9 x IIR factor |
| Relative accuracy | 0.033 | 0.033 | Table 1, 1 kPa steps; climb is smaller |
| Sensor temperature change (TCO) | 0.042 | 0.167 | 0.5 Pa/K x 1 K / 4 K |
| Formula assumes 15 C air | 0.243 | 0.521 | 22 C / 30 C air, 10 m climb |
| Weather during one run | 0.069 | 0.278 | 1.5 / 6.0 hPa per 3 h over 60 s |
| Holding height | 0.050 | 0.100 | procedure |
| Tape measure | 0.020 | 0.040 | procedure |
| **Root-sum-square** | **0.27** | **0.62** | independent terms combined |
| **Straight sum** | | **1.16** | every bad case at once |

Even with every bad case at once, the error is only just over the limit. The climb is 10 m at the top of the required range; a 3 m climb scales the formula term down to 0.07 m.

## TP-02 still test: apparent drift over 10 minutes (limit 1.0 m)
| Term | Typical (m) | Bad case (m) | Basis |
|---|---|---|---|
| Sensor noise (peak, 4 sigma) | 0.026 | 0.026 | Table 9 x IIR factor |
| Sensor short-term drift | 0.001 | 0.125 | Table 1: 1.5 Pa in 24 h; bad case = all of it in 10 min |
| Sensor warming after power-on (TCO) | 0.042 | 0.167 | 1 K / 4 K |
| Weather over 10 minutes | 0.694 | 2.775 | 1.5 / 6.0 hPa per 3 h |
| **Root-sum-square** | **0.70** | **2.78** | independent terms combined |
| **Straight sum** | | **3.09** | every bad case at once |

Weather alone over 10 minutes:

| Pressure tendency (hPa per 3 h) | Pressure change in 10 min (Pa) | Apparent height change (m) |
|---|---|---|
| 0.5 | 2.8 | 0.23 |
| 1.5 | 8.3 | 0.69 |
| 3.0 | 16.7 | 1.39 |
| 6.0 | 33.3 | 2.78 |

Without the weather term, the sensor's own drift is at most 0.21 m (root-sum-square of the bad cases), well under 1.0 m.

## What this changes
**Test procedure (no decision needed, just better tests):**
1. **TP-02:** remove the weather using the nearest airport weather station's 3-hour pressure tendency (procedure in `test_plan.md`, "TP-02 weather correction").
2. **TP-02:** leave the logger powered for 5 minutes before the 10 minutes start, so it warms up before the baseline is taken.
3. **TP-01:** hold the logger at the same height above each floor, for example by resting it on the step itself. Use the average of the last 20 seconds at each level rather than a single reading. Write down the stairwell air temperature.

**Decision (2026-12-16): FL-REQ-003 reworded (option b).** As first written it mixed the sensor's drift with the weather, so whether it passed depended on the day. No barometer can tell a weather change from a climb. Aircraft handle this by setting the altimeter to the local pressure (QNH). FL-REQ-003 now reads "after removing the change in outdoor pressure", and TP-02 removes it. The other option, keeping the wording and testing only on calm days, was rejected: a test that a good device can fail on a bad day does not show the device works. The bar is not lower. The sensor's own share, at most 0.21 m, is still held to 1.0 m.

**How the weather is removed.** One hPa per 3 h is 100 Pa / 10,800 s = 0.00926 Pa/s, which at 0.0833 m/Pa is 0.0463 m per minute. So corrected altitude = logged altitude + 0.0463 × tendency × minutes, with rising pressure positive.

| Reference | Resolution | Altitude error over 10 minutes |
|---|---|---|
| Station pressure at start and end (hourly, 0.1 hPa) | ±0.05 hPa at each end | up to 0.83 m: too coarse |
| Station 3-hour tendency (0.1 hPa per 3 h) | ±0.05 hPa per 3 h | 0.05 / 18 hPa = 0.28 Pa = **0.023 m** |

The tendency assumes the pressure changes steadily over the 10 minutes. That holds on ordinary days, not when a front passes, so TP-02 is skipped at 3 hPa per 3 h or more. The station is a few miles away; the weather trend is the same over that distance, though the absolute pressure is not, which is why only the trend is used.

**Firmware (later):**
- Using the measured temperature in the altitude formula would remove most of the largest TP-01 term. The firmware already reads the temperature.
- If the vehicle is a rocket and needs 100 readings per second, pressure oversampling must drop from ×16 to ×8. Table 7 allows 140 Hz at ×8, with noise 0.30 Pa instead of 0.21 Pa, still under 1 cm.

## Limits of this analysis
- The datasheet's "typical" values are not guaranteed limits. The relative accuracy figure is for 1 kPa steps, and the stair climb is about 120 Pa. Using the 1 kPa figure is conservative only if the error does not grow for smaller steps; that is assumed, not stated.
- The temperature changes, weather tendencies and procedure errors are assumptions. TP-01 and TP-02 will show whether they were right, and this page should be updated with the measured values.
- Indoor pressure effects (doors, ventilation) are not included. They will show up in TP-02 as short jumps.
