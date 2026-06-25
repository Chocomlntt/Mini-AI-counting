const currentPeopleEl = document.getElementById("currentPeople");
const lastUpdateEl = document.getElementById("lastUpdate");
const statusEl = document.getElementById("status");

const ctx = document.getElementById("peopleChart").getContext("2d");

const peopleChart = new Chart(ctx, {
  type: "line",
  data: {
    labels: [],
    datasets: [
      {
        label: "Raw People Count",
        data: [],
        borderColor: "#ffffff",
        backgroundColor: "rgba(255,255,255,0.1)",
        tension: 0.3,
      },
    ],
  },
  options: {
    responsive: true,
    plugins: {
      legend: {
        labels: {
          color: "white",
        },
      },
    },
    scales: {
      x: {
        ticks: {
          color: "white",
        },
        grid: {
          color: "rgba(255,255,255,0.1)",
        },
      },
      y: {
        beginAtZero: true,
        ticks: {
          color: "white",
          precision: 0,
        },
        grid: {
          color: "rgba(255,255,255,0.1)",
        },
      },
    },
  },
});

async function fetchLatestCount() {
  try {
    const res = await fetch("/api/count/latest");
    const data = await res.json();

    // ใช้ค่า EMA มาแสดงแทน Current People
    currentPeopleEl.textContent = Math.round(data.ema_people ?? 0);

    lastUpdateEl.textContent = data.timestamp ?? "-";
    statusEl.textContent = "Connected";
    statusEl.style.color = "#22c55e";
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Cannot connect to backend";
    statusEl.style.color = "#ef4444";
  }
}

async function fetchHistory() {
  try {
    const res = await fetch("/api/count/history");
    const history = await res.json();

    peopleChart.data.labels = history.map(item => item.time);

    // กราฟโชว์เฉพาะ raw count
    peopleChart.data.datasets[0].data = history.map(item => item.current_people);

    peopleChart.update();
  } catch (err) {
    console.error("History fetch error:", err);
  }
}

async function refreshDashboard() {
  await fetchLatestCount();
  await fetchHistory();
}

refreshDashboard();
setInterval(refreshDashboard, 3000);