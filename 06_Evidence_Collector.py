
import serial
import csv
import hashlib
from datetime import datetime
from pathlib import Path

PORT = "COM4"
BAUD_RATE = 115200

folder = Path(__file__).resolve().parent
session = datetime.now().strftime("%Y%m%d_%H%M%S")

evidence_file = folder / f"Timeline_Evidence_{session}.csv"
hash_file = folder / f"Evidence_SHA256_{session}.txt"
raw_file = folder / f"Raw_Serial_{session}.log"

print("=" * 60)
print("MOBILE DEVICE ACTIVITY TIMELINE RECONSTRUCTION")
print("FORENSIC EVIDENCE COLLECTOR")
print("=" * 60)

count = 0
connection = None

try:
    connection = serial.Serial(PORT, BAUD_RATE, timeout=1)

    print("ESP32-S3 Connected Successfully")
    print("Collecting Live Evidence...")
    print("Press CTRL+C to stop and save evidence.")
    print("=" * 60)

    with open(evidence_file, "w", newline="", encoding="utf-8") as file, \
         open(raw_file, "wb") as raw:

        writer = csv.writer(file)

        writer.writerow([
            "Received_Date_Time",
            "Event_ID",
            "Timestamp_ms",
            "Category",
            "Event",
            "Details"
        ])

        while True:
            data = connection.readline()

            if not data:
                continue

            received = datetime.now().astimezone().isoformat(
                timespec="milliseconds"
            )

            raw.write(data)
            raw.flush()

            line = data.decode("utf-8", errors="replace").strip()
            parts = line.split(",", 4)

            if len(parts) != 5:
                continue

            if not parts[0].isdigit() or not parts[1].isdigit():
                continue

            writer.writerow([received] + parts)
            file.flush()

            count += 1

            print(f"[{received}]")
            print(f"Event ID : {parts[0]}")
            print(f"Timestamp: {parts[1]} ms")
            print(f"Category : {parts[2]}")
            print(f"Event    : {parts[3]}")
            print(f"Details  : {parts[4]}")
            print("-" * 60)

except KeyboardInterrupt:
    print("\nEvidence Collection Stopped")

except serial.SerialException as error:
    print("Serial Connection Error:", error)

finally:
    if connection is not None:
        connection.close()

    if evidence_file.exists() and raw_file.exists():
        with open(hash_file, "w", encoding="utf-8") as file:
            for path in [evidence_file, raw_file]:
                sha256 = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()

                file.write(f"{sha256}  {path.name}\n")

                print(f"\nFile: {path.name}")
                print(f"SHA-256: {sha256}")

        print("=" * 60)
        print("Total Records:", count)
        print("Evidence Saved Successfully")
        print("SHA-256 Hashes Generated")
        print("Evidence Folder:", folder)
        print("=" * 60)
