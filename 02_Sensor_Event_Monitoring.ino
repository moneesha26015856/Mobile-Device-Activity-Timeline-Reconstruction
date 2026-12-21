unsigned long eventID = 0;

void setup() {
  Serial.begin(115200);
  delay(2000);

  Serial.println("Mobile Device Activity Timeline");
  Serial.println("Sensor Monitoring Started");
  Serial.println("==============================");
}

void loop() {
  float temperature = temperatureRead();
  eventID++;

  Serial.println("==============================");

  Serial.print("Event ID: ");
  Serial.println(eventID);

  Serial.println("Category: SENSOR");
  Serial.println("Event: TEMPERATURE READING");

  Serial.print("Timestamp (ms): ");
  Serial.println(millis());

  Serial.print("Temperature (C): ");
  Serial.println(temperature, 2);

  Serial.println("==============================");

  delay(5000);
}