#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_ADXL345_U.h>
#include <math.h>

Adafruit_ADXL345_Unified accelerometer(12345);

void setup() {
  Serial.begin(115200);
  Wire.begin(D2, D1);

  if (!accelerometer.begin()) {
    Serial.println("ADXL345 initialization failed.");
    while (true) {
      delay(1000);
    }
  }

  accelerometer.setRange(ADXL345_RANGE_2_G);
  accelerometer.setDataRate(ADXL345_DATARATE_100_HZ);
  Serial.print("Device ID: 0x");
Serial.println(accelerometer.readRegister(0x00), HEX);

Serial.print("Data format: 0x");
Serial.println(accelerometer.readRegister(0x31), HEX);

Serial.print("Power control: 0x");
Serial.println(accelerometer.readRegister(0x2D), HEX);

Serial.print("Data rate: 0x");
Serial.println(accelerometer.readRegister(0x2C), HEX);

Serial.print("X offset register: 0x");
Serial.println(accelerometer.readRegister(0x1E), HEX);

Serial.print("Y offset register: 0x");
Serial.println(accelerometer.readRegister(0x1F), HEX);

Serial.print("Z offset register: 0x");
Serial.println(accelerometer.readRegister(0x20), HEX);
  Serial.println("ADXL345 ready!");
}

void loop() {
  sensors_event_t reading;
  accelerometer.getEvent(&reading);

  // Provisional calibration.
  float ax = (reading.acceleration.x - 0.11f) * 0.955f;
  float ay = (reading.acceleration.y - 0.08f) * 0.960f;
  float az = (reading.acceleration.z + 2.00f) * 0.981f;

  // Estimate tilt from the gravity direction.
  float pitch = atan2(-ax, sqrt(ay * ay + az * az))
                * 180.0f / PI;

  float roll = atan2(ay, az) * 180.0f / PI;

  // Send pitch,roll to Python.
  Serial.print(pitch, 1);
  Serial.print(",");
  Serial.println(roll, 1);

  delay(20);
}
