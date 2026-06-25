import cv2
from app.utils import parse_video_source

class CameraReader:
    def __init__(self, source):
        self.source = parse_video_source(source)

        if isinstance(self.source, int):
            self.cap = cv2.VideoCapture(self.source, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(self.source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open video source: {self.source}")

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()