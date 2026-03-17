
import cv2
import time

from config import CAMERA_SOURCE
from vision import VisionSystem
from sensors import SensorSystem
from violation_engine import ViolationEngine
from blockchain import BlockchainSystem
from database import initialize_database


def main():

    print("Starting Automated Vehicle Compliance System")

    initialize_database()

    vision = VisionSystem()
    sensors = SensorSystem()
    violation_engine = ViolationEngine()
    blockchain = BlockchainSystem()

    cap = cv2.VideoCapture(CAMERA_SOURCE)

    if not cap.isOpened():
        print("Camera connection failed")
        return

    frame_count = 0
    saved_vehicles = set()

    while True:

        ret, frame = cap.read()

        if not ret:
            time.sleep(0.05)
            continue

        frame = cv2.resize(frame, (640, 480))

        frame_count += 1

        # RUN DETECTION ONLY EVERY 5 FRAMES
        run_detection = False
        if frame_count % 5 == 0:
            run_detection = True

        frame, detections = vision.process_frame(frame, run_detection)

        sensor_data = sensors.read_sensors()
        speed = sensor_data["speed"]
        emission = sensor_data["emission"]

        for vehicle_id, plate in detections:

            if vehicle_id in saved_vehicles:
                continue

            saved_vehicles.add(vehicle_id)

            print("\nVehicle ID:", vehicle_id)
            print("Plate:", plate)

            violations = violation_engine.evaluate(
                plate_number=plate,
                speed=speed,
                emission=emission,
                helmet_detected=True,
                rider_count=1
            )

            if violations:

                print("Violations:", violations)

                status = blockchain.process_violations(plate, violations)

                print("License Status:", status)

        cv2.imshow("Vehicle Compliance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        time.sleep(0.05)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
