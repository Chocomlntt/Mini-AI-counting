class VerticalGateCounter:
    def __init__(self, left_x: int, right_x: int, offset: int = 10):
        if left_x >= right_x:
            raise ValueError("left_x must be less than right_x")

        self.left_x = left_x
        self.right_x = right_x
        self.offset = offset

        # จำโซนล่าสุดของแต่ละ track id
        self.last_zone_by_id = {}

        # จำ sequence การผ่านโซนของแต่ละคน
        # เช่น [LEFT, MIDDLE] หรือ [RIGHT, MIDDLE, LEFT]
        self.zone_history_by_id = {}

        # กันนับซ้ำ sequence เดิม
        self.completed_ids = set()

        self.in_count = 0
        self.out_count = 0

    def _get_zone(self, cx: int):
        """
        แบ่งภาพเป็น 3 โซน:
        LEFT   : cx < left_x - offset
        MIDDLE : อยู่ระหว่างสองเส้น
        RIGHT  : cx > right_x + offset
        """
        if cx < self.left_x - self.offset:
            return "LEFT"
        elif cx > self.right_x + self.offset:
            return "RIGHT"
        else:
            return "MIDDLE"

    def update(self, tracked_people):
        """
        tracked_people = [
            {
                "id": 1,
                "bbox": [...],
                "center": (cx, cy),
                "confidence": 0.87
            },
            ...
        ]
        """
        for person in tracked_people:
            person_id = person["id"]
            cx, cy = person["center"]

            current_zone = self._get_zone(cx)

            # คนใหม่
            if person_id not in self.last_zone_by_id:
                self.last_zone_by_id[person_id] = current_zone
                self.zone_history_by_id[person_id] = [current_zone]
                continue

            previous_zone = self.last_zone_by_id[person_id]

            # ถ้ายังอยู่โซนเดิม ไม่ต้องเพิ่ม history
            if previous_zone == current_zone:
                continue

            # อัปเดตโซนล่าสุด
            self.last_zone_by_id[person_id] = current_zone

            # เพิ่ม history ถ้าโซนใหม่ไม่ซ้ำตัวท้าย
            history = self.zone_history_by_id.get(person_id, [])
            if not history or history[-1] != current_zone:
                history.append(current_zone)
            self.zone_history_by_id[person_id] = history

            # เอาเฉพาะ 3 ตัวท้ายมาดู pattern
            if len(history) >= 3:
                last_three = history[-3:]

                # LEFT -> MIDDLE -> RIGHT  = IN
                if last_three == ["LEFT", "MIDDLE", "RIGHT"]:
                    self.in_count += 1
                    self.zone_history_by_id[person_id] = ["RIGHT"]

                # RIGHT -> MIDDLE -> LEFT = OUT
                elif last_three == ["RIGHT", "MIDDLE", "LEFT"]:
                    self.out_count += 1
                    self.zone_history_by_id[person_id] = ["LEFT"]

        return {
            "in_count": self.in_count,
            "out_count": self.out_count
        }