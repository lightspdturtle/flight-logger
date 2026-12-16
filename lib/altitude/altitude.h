// Altitude math, kept free of Arduino code so it can be unit-tested on a PC
// (pio test -e native). Covers FL-REQ-001.
#pragma once
#include <math.h>

// Returns altitude in meters relative to the starting point,
// given the current pressure and the pressure measured at the start (both in pascals).
inline float relativeAltitudeM(float pressurePa, float referencePa) {
  // Standard atmosphere formula. Using the starting pressure as the reference
  // (instead of sea-level pressure) gives height above the start, and cancels
  // out the daily weather change in sea-level pressure.
  if (pressurePa <= 0 || referencePa <= 0) return NAN;  // bad reading
  return 44330.0f * (1.0f - powf(pressurePa / referencePa, 1.0f / 5.255f));
}
