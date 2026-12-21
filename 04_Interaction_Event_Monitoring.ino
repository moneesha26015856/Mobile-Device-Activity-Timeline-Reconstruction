#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

class InteractionCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *pCharacteristic) {
    auto value = pCharacteristic->getValue();

    if (value.length() > 0) {
      Serial.println("==========================");
      Serial.println("Category: INTERACTION");
      Serial.println("Event: MOBILE USER INPUT");

      Serial.print("Timestamp (ms): ");
      Serial.println(millis());

      Serial.print("Input: ");
      Serial.println(value.c_str());

      Serial.println("==========================");
    }
  }
};

void setup() {
  Serial.begin(115200);
  delay(2000);

  BLEDevice::init("Timeline_Interaction");

  BLEServer *pServer = BLEDevice::createServer();

  BLEService *pService = pServer->createService(
    "12345678-1234-1234-1234-123456789abc"
  );

  BLECharacteristic *pCharacteristic =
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

  BLEDevice::startAdvertising();

  Serial.println("Interaction Monitoring Started");
  Serial.println("Waiting for Mobile Input...");
}

void loop() {
  delay(100);
}