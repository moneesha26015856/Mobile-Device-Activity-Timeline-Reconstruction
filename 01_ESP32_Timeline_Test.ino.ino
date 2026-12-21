void setup() {
  Serial.begin(115200);
  delay(2000);
  Serial.println("Mobile Device Activity Timeline");
  Serial.println("ESP32-S3 Started Successfully");
}

void loop() {
  Serial.print("System Active | Timestamp (ms): ");
  Serial.println(millis());
  delay(1000);
}