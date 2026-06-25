const express = require("express");
const cors = require("cors");
const path = require("path");

const app = express();
const PORT = 3000;

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

let latestData = {
  camera_id: "webcam01",
  source_type: "yolov8_direct_count",
  current_people: 0,
  ema_people: 0,
  timestamp: null,
};

// เก็บ history ล่าสุด 30 จุด
let history = [];

app.post("/api/count", (req, res) => {
  const { camera_id, source_type, current_people, ema_people, timestamp } = req.body;

  latestData = {
    camera_id: camera_id ?? "webcam01",
    source_type: source_type ?? "yolov8_direct_count",
    current_people: Number(current_people ?? 0),
    ema_people: Number(ema_people ?? 0),
    timestamp: timestamp ?? new Date().toISOString(),
  };

  const point = {
    time: new Date().toLocaleTimeString(),
    current_people: latestData.current_people,
    ema_people: latestData.ema_people,
  };

  history.push(point);

  if (history.length > 30) {
    history.shift();
  }

  console.log("Received count:", latestData);
  res.json({ success: true, data: latestData });
});

app.get("/api/count/latest", (req, res) => {
  res.json(latestData);
});

app.get("/api/count/history", (req, res) => {
  res.json(history);
});

app.listen(PORT, () => {
  console.log(`Dashboard server running at http://localhost:${PORT}`);
});