import os
from dotenv import load_dotenv

load_dotenv()

VIDEO_SOURCE = os.getenv("VIDEO_SOURCE", "0")
YOLO_MODEL = os.getenv("YOLO_MODEL", "yolov8n.pt")
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.5"))

CAMERA_ID = os.getenv("CAMERA_ID", "webcam01")
SOURCE_TYPE = os.getenv("SOURCE_TYPE", "yolov8_direct_count")
SEND_TO_BACKEND = os.getenv("SEND_TO_BACKEND", "true").lower() == "true"
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://localhost:3000/api/count")

# EMA smoothing
EMA_ALPHA = float(os.getenv("EMA_ALPHA", "0.3"))