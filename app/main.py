import cv2
import time

from app.config import (
    VIDEO_SOURCE,
    YOLO_MODEL,
    CONF_THRESHOLD,
    CAMERA_ID,
    SOURCE_TYPE,
    SEND_TO_BACKEND,
    BACKEND_API_URL,
    EMA_ALPHA
)
from app.camera import CameraReader
from app.tracker import PersonTracker
from app.api_client import BackendClient


def draw_ui(frame, tracked_people, current_people, ema_people):
    for person in tracked_people:
        x1, y1, x2, y2 = person["bbox"]
        cx, cy = person["center"]
        person_id = person["id"]
        conf = person["confidence"]

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

        cv2.putText(
            frame,
            f"ID {person_id} {conf:.2f}",
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            2
        )

    cv2.putText(
        frame,
        f"Raw People: {current_people}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"EMA People: {ema_people:.2f}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 255),
        2
    )


def main():
    print("[INFO] Starting direct people counting with EMA...")

    camera = CameraReader(VIDEO_SOURCE)
    tracker = PersonTracker(YOLO_MODEL, CONF_THRESHOLD)
    backend_client = BackendClient(BACKEND_API_URL)

    ema_people = None
    last_send_time = 0
    SEND_INTERVAL_SEC = 3.0  # ส่งทุก 3 วินาที

    try:
        while True:
            ret, frame = camera.read()
            if not ret:
                print("[WARN] Cannot read frame")
                break

            tracked_people = tracker.track_people(frame)
            current_people = len(tracked_people)

            # EMA
            if ema_people is None:
                ema_people = float(current_people)
            else:
                ema_people = EMA_ALPHA * current_people + (1 - EMA_ALPHA) * ema_people

            draw_ui(frame, tracked_people, current_people, ema_people)

            # ส่ง backend ทุก 3 วินาที
            if SEND_TO_BACKEND:
                now = time.time()
                if (now - last_send_time) >= SEND_INTERVAL_SEC:
                    payload = {
                        "camera_id": CAMERA_ID,
                        "source_type": SOURCE_TYPE,
                        "current_people": current_people,
                        "ema_people": round(ema_people, 2)
                    }

                    print("[SEND]", payload)

                    try:
                        backend_client.send_people_count(payload)
                        last_send_time = now
                    except Exception as e:
                        print("[ERROR] send backend failed:", e)

            cv2.imshow("YOLOv8 Direct People Count + EMA", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("[INFO] Program stopped")


if __name__ == "__main__":
    main()