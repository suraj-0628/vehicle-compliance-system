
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

        # vehicle model
        self.vehicle_model = YOLO("yolov8n.pt")
        self.vehicle_model.to(self.device)

        # plate model
        self.plate_model = YOLO("plate_detector.pt")
        self.plate_model.to(self.device)

        self.reader = easyocr.Reader(['en'], gpu=True)

        self.tracker = TrackerSystem()

        self.last_detections = None
        self.plate_memory = {}

    # -------------------------------
    # 🔥 Indian Plate Validation (Car + Bike)
    # -------------------------------
    def validate_indian_plate(self, text):

        if not text:
            return None

        text = text.upper()
        text = ''.join(c for c in text if c.isalnum())

        if len(text) < 8:
            return None

        # OCR corrections
        text = text.replace("O", "0")
        text = text.replace("I", "1")
        text = text.replace("B", "8")

        state_codes = [
            "MH","TN","KL","KA","AP","TS","DL","GJ","RJ","UP","HR",
            "PB","WB","MP","BR","OR","JH","AS","UK","HP","CG","GA",
            "CH","SK","TR","ML","MN","NL","AR"
        ]

        # -------------------------------
        # CASE 1: Normal car plate
        # -------------------------------
        if len(text) >= 10:

            for i in range(len(text) - 9):

                candidate = text[i:i+10]

                if (
                    candidate[:2] in state_codes and
                    candidate[2:4].isdigit() and
                    candidate[4:6].isalpha() and
                    candidate[6:].isdigit()
                ):
                    return candidate

        # -------------------------------
        # CASE 2: Bike plate (2-line)
        # -------------------------------
        if len(text) >= 8:

            for i in range(4, 7):

                part1 = text[:i]
                part2 = text[i:]

                if len(part2) < 6:
                    continue

                if (
                    part1[:2] in state_codes and
                    part1[2:].isdigit() and
                    part2[:2].isalpha() and
                    part2[2:].isdigit()
                ):
                    return part1[:4] + part2[:6]

        return None

    # -------------------------------
    # Preprocessing
    # -------------------------------
    def preprocess_plate(self, plate_img):

        gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)

        gray = cv2.bilateralFilter(gray, 11, 17, 17)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        gray = clahe.apply(gray)

        plate_img = cv2.resize(
            gray,
            None,
            fx=2,
            fy=2,
            interpolation=cv2.INTER_CUBIC
        )

        return plate_img

    # -------------------------------
    # Main Processing
    # -------------------------------
    def process_frame(self, frame, run_detection=True):

        h, w, _ = frame.shape

        # ---------------- VEHICLE DETECTION ----------------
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

        # ---------------- TRACK LOOP ----------------
        for track in tracks:

            x1,y1,x2,y2,track_id = track.astype(int)

            x1 = max(0,x1)
            y1 = max(0,y1)
            x2 = min(w,x2)
            y2 = min(h,y2)

            if x2 <= x1 or y2 <= y1:
                continue

            # vehicle box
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

            if vehicle_crop.size == 0:
                continue

            # ---------------- PLATE DETECTION ----------------
            plate_results = self.plate_model(
                vehicle_crop,
                device=self.device,
                verbose=False
            )[0]

            for plate_box in plate_results.boxes.data.tolist():

                px1,py1,px2,py2,pscore,pclass = plate_box

                px1,py1,px2,py2 = int(px1),int(py1),int(px2),int(py2)

                px1 = max(0,px1)
                py1 = max(0,py1)
                px2 = min(vehicle_crop.shape[1],px2)
                py2 = min(vehicle_crop.shape[0],py2)

                if px2 <= px1 or py2 <= py1:
                    continue

                plate_img = vehicle_crop[py1:py2, px1:px2]

                if plate_img.size == 0:
                    continue

                # preprocess
                plate_img = self.preprocess_plate(plate_img)

                # OCR (multi-line merge)
                results = self.reader.readtext(
                    plate_img,
                    allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                )

                if not results:
                    continue

                raw_text = ""
                for r in results:
                    raw_text += r[1] + " "

                # validate
                valid_plate = self.validate_indian_plate(raw_text)

                if valid_plate is None:
                    continue

                self.plate_memory[track_id] = valid_plate

                # draw plate box
                cv2.rectangle(
                    frame,
                    (x1+px1,y1+py1),
                    (x1+px2,y1+py2),
                    (255,0,0),
                    2
                )

                # draw text
                cv2.putText(
                    frame,
                    valid_plate,
                    (x1+px1,y1+py1-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255,0,0),
                    2
                )

                vehicles_detected.append((track_id, valid_plate))

        return frame, vehicles_detected
