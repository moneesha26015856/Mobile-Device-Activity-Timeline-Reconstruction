
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

unsigned long eventID = 0;
unsigned long lastSensorTime = 0;
SemaphoreHandle_t logMutex;

void logEvent(const char* category,
              const char* event,
              String details) {

  xSemaphoreTake(logMutex, portMAX_DELAY);

  eventID++;

  details.replace(",", ";");
  details.replace("\n", " ");
  details.replace("\r", " ");

  Serial.print(eventID);
  Serial.print(",");
  Serial.print(millis());
  Serial.print(",");
  Serial.print(category);
  Serial.print(",");
  Serial.print(event);
  Serial.print(",");
  Serial.println(details);

  xSemaphoreGive(logMutex);
}

class ConnectionCallbacks : public BLEServerCallbacks {

  void onConnect(BLEServer* pServer) {
    logEvent("CONNECTION",
             "BLE_CONNECTED",
             "Mobile BLE connection established");
  }

  void onDisconnect(BLEServer* pServer) {
    logEvent("CONNECTION",
             "BLE_DISCONNECTED",
             "Mobile BLE connection terminated");

    BLEDevice::startAdvertising();
  }
};

class InteractionCallbacks : public BLECharacteristicCallbacks {

  void onWrite(BLECharacteristic* pCharacteristic) {

    auto value = pCharacteristic->getValue();

    if (value.length() > 0) {
      logEvent("INTERACTION",
               "MOBILE_USER_INPUT",
               String(value.c_str()));
    }
  }
};

void setup() {

  Serial.begin(115200);
  delay(2000);

  logMutex = xSemaphoreCreateMutex();

  Serial.println("Event_ID,Timestamp_ms,Category,Event,Details");

  logEvent("SYSTEM",
           "SYSTEM_STARTED",
           "Timeline monitoring initialized");

  BLEDevice::init("Mobile_Timeline");

  BLEServer* pServer = BLEDevice::createServer();

  pServer->setCallbacks(new ConnectionCallbacks());

  BLEService* pService = pServer->createService(
    "12345678-1234-1234-1234-123456789abc"
  );

  BLECharacteristic* pCharacteristic =
    pService->createCharacteristic(
      "87654321-4321-4321-4321-cba987654321",
      BLECharacteristic::PROPERTY_READ |
      BLECharacteristic::PROPERTY_WRITE
    );

  pCharacteristic->setCallbacks(
    new InteractionCallbacks()
  );

  pCharacteristic->setValue("Ready");

  pService->start();

  BLEDevice::getAdvertising()->addServiceUUID(
    "12345678-1234-1234-1234-123456789abc"
  );

  BLEDevice::getAdvertising()->setScanResponse(true);

  BLEDevice::startAdvertising();

  logEvent("SYSTEM",
           "BLE_READY",
           "Waiting for mobile connection");
}

void loop() {

  if (millis() - lastSensorTime >= 5000) {

    lastSensorTime = millis();

    float temperature = temperatureRead();

    logEvent("SENSOR",
             "TEMPERATURE_READING",
             String(temperature, 2) + " C");
  }

  delay(50);
}
