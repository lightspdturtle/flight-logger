// Flight Logger, week 1: altitude from the BMP581 air-pressure sensor.
// Prints altitude relative to the starting point, 10 times per second.
// Covers FL-REQ-001 to 003 (see docs/requirements.md). Verified by TP-01 and TP-02.

#include <Arduino.h>
#include <Wire.h>
#include <SparkFun_BMP581_Arduino_Library.h>
#include <math.h>
#include <altitude.h>

// I2C: the sensor plugs into the Feather's STEMMA QT port. The board
// definition supplies its pins (SDA and SCL), so Wire.begin() needs no pin numbers.
// The SparkFun BMP581 board answers at address 0x47 unless its ADR jumper is changed.

constexpr int BASELINE_SAMPLES = 100;    // readings averaged at startup
constexpr uint32_t PRINT_INTERVAL_MS = 100;

BMP581 bmp;
float groundPressurePa = 0;  // average pressure at the starting point

void halt(const char* message) {
  Serial.println(message);
  while (true) delay(1000);
}

// Reads pressure (Pa) and temperature (C). Returns false on a failed read.
bool readSensor(float& pressurePa, float& tempC) {
  bmp5_sensor_data data = {0, 0};
  if (bmp.getSensorData(&data) != BMP5_OK) return false;
  pressurePa = data.pressure;
  tempC = data.temperature;
  return true;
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

  if (bmp.beginI2C(BMP581_I2C_ADDRESS_DEFAULT) != BMP5_OK) {
    halt("ERROR: BMP581 not found. Check the cable and the I2C address (0x47).");
  }

  // Precision settings: more oversampling and filtering means less noise but slower response.
  bmp5_osr_odr_press_config osr = {};
  osr.osr_t = BMP5_OVERSAMPLING_2X;
  osr.osr_p = BMP5_OVERSAMPLING_16X;
  osr.press_en = BMP5_ENABLE;
  if (bmp.setOSRMultipliers(&osr) != BMP5_OK) halt("ERROR: could not set oversampling.");
  if (bmp.setODRFrequency(BMP5_ODR_50_HZ) != BMP5_OK) halt("ERROR: could not set data rate.");

  bmp5_iir_config iir = {};
  iir.set_iir_t = BMP5_IIR_FILTER_COEFF_3;
  iir.set_iir_p = BMP5_IIR_FILTER_COEFF_3;
  iir.shdw_set_iir_t = BMP5_ENABLE;  // put filtered values in the data registers
  iir.shdw_set_iir_p = BMP5_ENABLE;
  if (bmp.setFilterConfig(&iir) != BMP5_OK) halt("ERROR: could not set filter.");

  // The sensor checks the oversampling fits the data rate; warn if it does not.
  bmp5_osr_odr_eff eff;
  if (bmp.getOSREffective(&eff) == BMP5_OK && eff.odr_is_valid != BMP5_ENABLE) {
    Serial.println("WARNING: oversampling too high for 50 Hz; the sensor will run slower.");
  }

  // Throw away the first few readings while the sensor settles.
  float p, t;
  for (int i = 0; i < 10; i++) { readSensor(p, t); delay(20); }

  // Average many readings to get a steady starting pressure.
  double sum = 0;
  int good = 0;
  for (int i = 0; i < BASELINE_SAMPLES; i++) {
    if (readSensor(p, t)) { sum += p; good++; }
    delay(20);
  }
  if (good == 0) halt("ERROR: no readings during startup.");
  groundPressurePa = sum / good;

  Serial.printf("Starting pressure: %.1f Pa from %d readings\n", groundPressurePa, good);
  Serial.println("time_ms,pressure_pa,temp_c,rel_alt_m");  // CSV header
}

void loop() {
  static uint32_t lastPrint = 0;
  uint32_t now = millis();
  if (now - lastPrint < PRINT_INTERVAL_MS) return;
  lastPrint = now;

  float pressurePa, tempC;
  if (!readSensor(pressurePa, tempC)) {
    Serial.printf("%lu,ERROR,,\n", (unsigned long)now);
    return;
  }
  float alt = relativeAltitudeM(pressurePa, groundPressurePa);
  Serial.printf("%lu,%.1f,%.2f,%.2f\n", (unsigned long)now, pressurePa, tempC, alt);
}
