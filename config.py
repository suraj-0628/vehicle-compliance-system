"""
System Configuration
"""

# =============================
# CAMERA SOURCE
# =============================

# Replace with your phone IP
CAMERA_SOURCE = "http://192.168.1.216:8080/video"


# =============================
# SPEED LIMIT
# =============================

SPEED_LIMIT = 60


# =============================
# EMISSION LIMIT
# =============================

EMISSION_THRESHOLD = 400


# =============================
# VIOLATION LIMIT
# =============================

VIOLATION_THRESHOLD = 3


# =============================
# DATABASE
# =============================

DATABASE_PATH = "data/vehicles.db"


# =============================
# MODELS
# =============================

VEHICLE_MODEL = "yolov8n.pt"
PLATE_MODEL = "models/plate_detector.pt"