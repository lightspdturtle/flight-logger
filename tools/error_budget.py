"""Altitude error budget for FL-REQ-002 (TP-01) and FL-REQ-003 (TP-02).

Prints the tables used in docs/analysis/altitude_error.md, so every number in
that document can be re-derived by running:  python tools/error_budget.py

Sensor figures are from the Bosch BMP581 datasheet, BST-BMP581-DS004-13:
  Table 1  (p.8-9): relative accuracy, TCO, noise, short-term drift
  Table 7  (p.17):  maximum ODR for each oversampling setting
  Table 9  (p.19):  RMS noise for each pressure oversampling setting
  Table 10 (p.21):  IIR filter coefficients
Everything else is a stated assumption about the test conditions; change the
ASSUMPTIONS block and re-run to see the effect.
"""

import math

# --- Firmware settings (src/main.cpp) ----------------------------------------
ODR_HZ = 50                 # BMP5_ODR_50_HZ
IIR_COEFF = 3               # BMP5_IIR_FILTER_COEFF_3
NOISE_OSR16_PA = 0.21       # Table 9: OSR_P x16, typical RMS noise at 100 kPa

# --- Datasheet limits (Table 1) ----------------------------------------------
REL_ACC_1KPA_PA = 0.4       # relative accuracy, 900-1100 hPa, 25 C, 1 kPa steps (typ)
TCO_PA_PER_K = 0.5          # temperature coefficient of offset (typ)
SHORT_TERM_DRIFT_PA = 1.5   # drift during 24 h at constant pressure and temperature (typ)

# --- Atmosphere -----------------------------------------------------------
P0_PA = 101325.0            # start pressure used for sensitivity (sea level)
T_STD_K = 288.15            # temperature built into the formula's 44330 m constant
R_DRY = 287.05              # J/(kg K)
G0 = 9.80665                # m/s^2

# --- ASSUMPTIONS about the test conditions --------------------------------
CLIMB_M = 10.0              # worst case inside FL-REQ-002's 3-10 m range
AIR_TEMP_TYPICAL_C = 22.0   # indoor stairwell
AIR_TEMP_WORST_C = 30.0
SENSOR_DT_TYPICAL_K = 1.0   # sensor temperature change during a stair run
SENSOR_DT_WORST_K = 4.0     # e.g. logger held in a warm hand
STAIR_RUN_S = 60.0          # bottom reading to top reading
STILL_TEST_S = 600.0        # TP-02 length
# Pressure tendency (weather), hPa per 3 hours, as reported by weather stations.
TENDENCY_CALM_HPA_3H = 0.5
TENDENCY_TYPICAL_HPA_3H = 1.5
TENDENCY_STORMY_HPA_3H = 6.0   # passing front; about 2 hPa per hour
HAND_HEIGHT_M = 0.05        # holding the logger at a slightly different height
TAPE_M = 0.02               # tape-measure error on the stair height


def metres_per_pa(p_pa=P0_PA):
    """Slope of the firmware's altitude formula: metres of height per pascal."""
    # h = 44330 * (1 - (p/p0)^(1/5.255)); at p = p0, dh/dp = -44330 / (5.255 * p0)
    return 44330.0 / (5.255 * p_pa)


def iir_noise_factor(coeff):
    """How much the sensor's first-order IIR filter shrinks white noise (RMS ratio)."""
    alpha = 1.0 / (coeff + 1.0)
    return math.sqrt(alpha / (2.0 - alpha))


def weather_pa(tendency_hpa_3h, seconds):
    return tendency_hpa_3h * 100.0 / (3 * 3600.0) * seconds


def model_error_m(air_c, climb_m):
    """Height error from the formula assuming 15 C air when the air is warmer.

    Height per pascal scales with absolute air temperature (hypsometric equation).
    """
    return climb_m * ((air_c + 273.15) - T_STD_K) / T_STD_K


def table(title, rows):
    print(f"\n### {title}\n")
    print("| Term | Typical (m) | Bad case (m) | Basis |")
    print("|---|---|---|---|")
    for name, typ, bad, basis in rows:
        print(f"| {name} | {typ:.3f} | {bad:.3f} | {basis} |")
    rss_typ = math.sqrt(sum(r[1] ** 2 for r in rows))
    rss_bad = math.sqrt(sum(r[2] ** 2 for r in rows))
    sum_bad = sum(r[2] for r in rows)
    print(f"| **Root-sum-square** | **{rss_typ:.2f}** | **{rss_bad:.2f}** | independent terms combined |")
    print(f"| **Straight sum** | | **{sum_bad:.2f}** | every bad case at once |")
    return rss_typ, rss_bad, sum_bad


def main():
    k = metres_per_pa()
    noise_pa = NOISE_OSR16_PA * iir_noise_factor(IIR_COEFF)
    print("## Inputs\n")
    print(f"- Sensitivity at sea level: {k:.4f} m/Pa ({1 / k:.2f} Pa per metre)")
    print(f"- Noise per reading after IIR coefficient {IIR_COEFF}: "
          f"{NOISE_OSR16_PA} Pa x {iir_noise_factor(IIR_COEFF):.3f} = {noise_pa:.3f} Pa "
          f"= {noise_pa * k * 100:.2f} cm RMS")
    print(f"- Climb pressure change for {CLIMB_M:.0f} m: {CLIMB_M / k:.0f} Pa")

    tp01 = [
        ("Sensor noise (one reading, 4 sigma)", 4 * noise_pa * k, 4 * noise_pa * k,
         "Table 9 x IIR factor"),
        ("Relative accuracy", REL_ACC_1KPA_PA * k, REL_ACC_1KPA_PA * k,
         "Table 1, 1 kPa steps; climb is smaller"),
        ("Sensor temperature change (TCO)", SENSOR_DT_TYPICAL_K * TCO_PA_PER_K * k,
         SENSOR_DT_WORST_K * TCO_PA_PER_K * k,
         f"{TCO_PA_PER_K} Pa/K x {SENSOR_DT_TYPICAL_K:.0f} K / {SENSOR_DT_WORST_K:.0f} K"),
        ("Formula assumes 15 C air", model_error_m(AIR_TEMP_TYPICAL_C, CLIMB_M),
         model_error_m(AIR_TEMP_WORST_C, CLIMB_M),
         f"{AIR_TEMP_TYPICAL_C:.0f} C / {AIR_TEMP_WORST_C:.0f} C air, {CLIMB_M:.0f} m climb"),
        ("Weather during one run", weather_pa(TENDENCY_TYPICAL_HPA_3H, STAIR_RUN_S) * k,
         weather_pa(TENDENCY_STORMY_HPA_3H, STAIR_RUN_S) * k,
         f"{TENDENCY_TYPICAL_HPA_3H} / {TENDENCY_STORMY_HPA_3H} hPa per 3 h over {STAIR_RUN_S:.0f} s"),
        ("Holding height", HAND_HEIGHT_M, 2 * HAND_HEIGHT_M, "procedure"),
        ("Tape measure", TAPE_M, 2 * TAPE_M, "procedure"),
    ]
    table(f"TP-01 stair test: error in a {CLIMB_M:.0f} m climb (limit 1.0 m)", tp01)

    tp02 = [
        ("Sensor noise (peak, 4 sigma)", 4 * noise_pa * k, 4 * noise_pa * k, "Table 9 x IIR factor"),
        ("Sensor short-term drift", SHORT_TERM_DRIFT_PA * k * STILL_TEST_S / 86400,
         SHORT_TERM_DRIFT_PA * k, "Table 1: 1.5 Pa in 24 h; bad case = all of it in 10 min"),
        ("Sensor warming after power-on (TCO)", SENSOR_DT_TYPICAL_K * TCO_PA_PER_K * k,
         SENSOR_DT_WORST_K * TCO_PA_PER_K * k,
         f"{SENSOR_DT_TYPICAL_K:.0f} K / {SENSOR_DT_WORST_K:.0f} K"),
        ("Weather over 10 minutes", weather_pa(TENDENCY_TYPICAL_HPA_3H, STILL_TEST_S) * k,
         weather_pa(TENDENCY_STORMY_HPA_3H, STILL_TEST_S) * k,
         f"{TENDENCY_TYPICAL_HPA_3H} / {TENDENCY_STORMY_HPA_3H} hPa per 3 h"),
    ]
    table("TP-02 still test: apparent drift over 10 minutes (limit 1.0 m)", tp02)

    print("\n### Weather alone over 10 minutes\n")
    print("| Pressure tendency (hPa per 3 h) | Pressure change in 10 min (Pa) | Apparent height change (m) |")
    print("|---|---|---|")
    for t in (TENDENCY_CALM_HPA_3H, TENDENCY_TYPICAL_HPA_3H, 3.0, TENDENCY_STORMY_HPA_3H):
        pa = weather_pa(t, STILL_TEST_S)
        print(f"| {t} | {pa:.1f} | {pa * k:.2f} |")
    limit_tendency = 1.0 / k / STILL_TEST_S * 3 * 3600 / 100
    print(f"\nWeather alone uses the whole 1.0 m budget at {limit_tendency:.1f} hPa per 3 hours.")


if __name__ == "__main__":
    main()
