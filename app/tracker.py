from ultralytics import YOLO

class PersonTracker:
    def __init__(self, model_path: str, conf_threshold: float = 0.5):
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold

    def track_people(self, frame):
        tracked_people = []

        results = self.model.track(
            frame,
            persist=True,
            verbose=False
        )

        for result in results:
            if result.boxes is None:
                continue

            boxes = result.boxes

            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i].item())
                conf = float(boxes.conf[i].item())

                if cls_id != 0 or conf < self.conf_threshold:
                    continue

                if boxes.id is None:
                    continue

                track_id = int(boxes.id[i].item())
                x1, y1, x2, y2 = map(int, boxes.xyxy[i].tolist())
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2

                tracked_people.append({
                    "id": track_id,
                    "bbox": [x1, y1, x2, y2],
                    "center": (cx, cy),
                    "confidence": conf
                })

        return tracked_people