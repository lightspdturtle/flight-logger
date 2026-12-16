// Unit tests for relativeAltitudeM (lib/altitude/altitude.h).
// Run on the computer, no board needed: pio test -e native
#include <unity.h>
#include <altitude.h>

void setUp() {}
void tearDown() {}

// At the starting point the logger must read zero height.
void test_same_pressure_is_zero() {
  TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, relativeAltitudeM(101325.0f, 101325.0f));
}

// A bad sensor reading (zero or negative) must give NaN, never a fake height.
void test_bad_reading_is_nan() {
  TEST_ASSERT_TRUE(isnan(relativeAltitudeM(0.0f, 101325.0f)));
  TEST_ASSERT_TRUE(isnan(relativeAltitudeM(101325.0f, -1.0f)));
}

// FL-REQ-002: a 3 to 10 m climb must read within 1.0 m.
// Expected pressures come from the standard atmosphere, worked out separately.
// Tolerance is 0.05 m, much tighter than the 1.0 m requirement: the formula is
// exact math, so the 1.0 m budget is left for the real sensor in TP-01.
void test_climb_matches_known_height() {
  // 5 m climb starting at sea level: 101325 Pa -> 101265 Pa.
  TEST_ASSERT_FLOAT_WITHIN(0.05f, 5.0f, relativeAltitudeM(101265.0f, 101325.0f));
  // Same 5 m climb starting about 2 km up, where air is thinner: 80000 Pa -> 79952.6 Pa.
  TEST_ASSERT_FLOAT_WITHIN(0.05f, 5.0f, relativeAltitudeM(79952.6f, 80000.0f));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_same_pressure_is_zero);
  RUN_TEST(test_bad_reading_is_nan);
  RUN_TEST(test_climb_matches_known_height);
  return UNITY_END();
}
