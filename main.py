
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

    # 🔥 Use FFMPEG backend (fix MJPEG errors)
    cap = cv2.VideoCapture(CAMERA_SOURCE, cv2.CAP_FFMPEG)

    if not cap.isOpened():
        print("Camera connection failed")
        return

    # 🔥 reduce buffering (important for IP cam)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)

    frame_count = 0
    saved_vehicles = set()

    last_frame = None

    while True:

        ret, frame = cap.read()

        # 🔥 Handle broken MJPEG frames
        if not ret or frame is None:
            print("Frame dropped... recovering")
            time.sleep(0.05)

            # reuse last good frame (stabilizes stream)
            if last_frame is not None:
                frame = last_frame.copy()
            else:
                continue
        else:
            last_frame = frame.copy()

        # resize
        frame = cv2.resize(frame, (640, 480))

        frame_count += 1

        # 🔥 Run detection every 5 frames
        run_detection = (frame_count % 5 == 0)

        frame, detections = vision.process_frame(frame, run_detection)

        sensor_data = sensors.read_sensors()
        speed = sensor_data["speed"]
        emission = sensor_data["emission"]

        for vehicle_id, plate in detections:

            # 🔥 avoid duplicate processing
            key = f"{vehicle_id}_{plate}"

            if key in saved_vehicles:
                continue

            saved_vehicles.add(key)

            print("\nVehicle ID:", vehicle_id)
            print("Plate:", plate)
            print("Speed:", speed)
            print("Emission:", emission)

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

        # display
        cv2.imshow("Vehicle Compliance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        # 🔥 pacing (VERY IMPORTANT for IP cam)
        time.sleep(0.06)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
