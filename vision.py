
import cv2
import torch
import numpy as np
from ultralytics import YOLO
import easyocr

from sort_tracker import TrackerSystem


class VisionSystem:

    def __init__(self):

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print("Using device:", self.device)

        self.vehicle_model = YOLO("yolov8n.pt")
        self.vehicle_model.to(self.device)

        self.plate_cascade = cv2.CascadeClassifier(
            "models/haarcascade_russian_plate_number.xml"
        )

        self.reader = easyocr.Reader(['en'], gpu=True)

        self.tracker = TrackerSystem()

        self.plate_memory = {}

        self.last_detections = None


    def process_frame(self, frame, run_detection=True):

        h, w, _ = frame.shape

        if run_detection:

            results = self.vehicle_model(
                frame,
                device=self.device,
                verbose=False
            )[0]

            detections = []

            for box in results.boxes.data.tolist():

                x1,y1,x2,y2,score,class_id = box
                class_id = int(class_id)

                if class_id in [2,3,5,7]:

                    detections.append([x1,y1,x2,y2,score])

            if len(detections) > 0:
                self.last_detections = np.array(detections)

        if self.last_detections is None:
            return frame, []

        tracks = self.tracker.update(self.last_detections)

        vehicles_detected = []

        for track in tracks:

            x1,y1,x2,y2,track_id = track.astype(int)

            x1 = max(0,x1)
            y1 = max(0,y1)
            x2 = min(w,x2)
            y2 = min(h,y2)

            if x2 <= x1 or y2 <= y1:
                continue

            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)

            cv2.putText(
                frame,
                f"Vehicle {track_id}",
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,0),
                2
            )

            vehicle_crop = frame[y1:y2, x1:x2]

            # PREVENT EMPTY IMAGE CRASH
            if vehicle_crop is None or vehicle_crop.size == 0:
                continue

            gray = cv2.cvtColor(vehicle_crop, cv2.COLOR_BGR2GRAY)

            plates = self.plate_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=4,
                minSize=(30,10)
            )

            for (px,py,pw,ph) in plates:

                plate_img = vehicle_crop[py:py+ph, px:px+pw]

                if plate_img.size == 0:
                    continue

                results = self.reader.readtext(plate_img)

                if not results:
                    continue

                plate_text = results[0][1]

                self.plate_memory[track_id] = plate_text

                cv2.rectangle(
                    frame,
                    (x1+px,y1+py),
                    (x1+px+pw,y1+py+ph),
                    (255,0,0),
                    2
                )

                cv2.putText(
                    frame,
                    plate_text,
                    (x1+px,y1+py-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255,0,0),
                    2
                )

                vehicles_detected.append((track_id, plate_text))

        return frame, vehicles_detected
