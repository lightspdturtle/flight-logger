// Flight Logger, week 1: altitude from the BMP390 air-pressure sensor.
// Prints altitude relative to the starting point, 10 times per second.
// Covers FL-REQ-001 to 003 (see docs/requirements.md). Verified by TP-01 and TP-02.

#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_BMP3XX.h>
#include <math.h>

// I2C: the sensor plugs into the Feather's STEMMA QT port. The board
// definition supplies its pins (SDA and SCL), so Wire.begin() needs no pin numbers.

constexpr int BASELINE_SAMPLES = 100;    // readings averaged at startup
constexpr uint32_t PRINT_INTERVAL_MS = 100;

Adafruit_BMP3XX bmp;
float groundPressurePa = 0;  // average pressure at the starting point

// Returns altitude in meters relative to the starting point,
// given the current pressure and the pressure measured at the start (both in pascals).
float relativeAltitudeM(float pressurePa, float referencePa) {
  // Standard atmosphere formula. Using the starting pressure as the reference
  // (instead of sea-level pressure) gives height above the start, and cancels
  // out the daily weather change in sea-level pressure.
  if (pressurePa <= 0 || referencePa <= 0) return NAN;  // bad reading
  return 44330.0f * (1.0f - powf(pressurePa / referencePa, 1.0f / 5.255f));
}

void setup() {
  Serial.begin(115200);
  delay(1000);
#ifdef PIN_I2C_POWER
  // The Feather can switch power to the STEMMA QT port; make sure it is on.
  pinMode(PIN_I2C_POWER, OUTPUT);
  digitalWrite(PIN_I2C_POWER, HIGH);
  delay(10);
#endif
  Wire.begin();

  if (!bmp.begin_I2C()) {
    Serial.println("ERROR: BMP390 not found. Check wiring and I2C pins.");
    while (true) delay(1000);
  }

  // Precision settings: more oversampling and filtering means less noise but slower response.
  bmp.setTemperatureOversampling(BMP3_OVERSAMPLING_2X);
  bmp.setPressureOversampling(BMP3_OVERSAMPLING_8X);
  bmp.setIIRFilterCoeff(BMP3_IIR_FILTER_COEFF_3);
  bmp.setOutputDataRate(BMP3_ODR_50_HZ);

  // Throw away the first few readings while the sensor settles.
  for (int i = 0; i < 10; i++) { bmp.performReading(); delay(20); }

  // Average many readings to get a steady starting pressure.
  double sum = 0;
  int good = 0;
  for (int i = 0; i < BASELINE_SAMPLES; i++) {
    if (bmp.performReading()) { sum += bmp.pressure; good++; }
    delay(20);
  }
  if (good == 0) {
    Serial.println("ERROR: no readings during startup.");
    while (true) delay(1000);
  }
  groundPressurePa = sum / good;

  Serial.printf("Starting pressure: %.1f Pa from %d readings\n", groundPressurePa, good);
  Serial.println("time_ms,pressure_pa,temp_c,rel_alt_m");  // CSV header
}

void loop() {
  static uint32_t lastPrint = 0;
  uint32_t now = millis();
  if (now - lastPrint < PRINT_INTERVAL_MS) return;
  lastPrint = now;

  if (!bmp.performReading()) {
    Serial.printf("%lu,ERROR,,\n", (unsigned long)now);
    return;
  }
  float alt = relativeAltitudeM(bmp.pressure, groundPressurePa);
  Serial.printf("%lu,%.1f,%.2f,%.2f\n", (unsigned long)now, bmp.pressure, bmp.temperature, alt);
}
