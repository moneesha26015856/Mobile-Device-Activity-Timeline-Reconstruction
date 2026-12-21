#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

BLEServer *pServer = NULL;

class MyServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* pServer) {
    Serial.println("==========================");
    Serial.println("Category: CONNECTION");
    Serial.println("Event: MOBILE BLE CONNECTED");
    Serial.print("Timestamp (ms): ");
    Serial.println(millis());
    Serial.println("==========================");
  }

  void onDisconnect(BLEServer* pServer) {
    Serial.println("==========================");
    Serial.println("Category: CONNECTION");
    Serial.println("Event: MOBILE BLE DISCONNECTED");
    Serial.print("Timestamp (ms): ");
    Serial.println(millis());
    Serial.println("==========================");

    BLEDevice::startAdvertising();
  }
};

void setup() {
  Serial.begin(115200);
  delay(2000);

  BLEDevice::init("Forensic_Timeline");

  pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks());

  BLEService *pService = pServer->createService(
    "12345678-1234-1234-1234-123456789abc"
  );

  pService->start();

  BLEAdvertising *pAdvertising =
    BLEDevice::getAdvertising();

  pAdvertising->addServiceUUID(
    "12345678-1234-1234-1234-123456789abc"
  );

  BLEDevice::startAdvertising();

  Serial.println("Bluetooth Monitoring Started");
  Serial.println("Waiting for Mobile Connection...");
}

void loop() {
  delay(1000);
}