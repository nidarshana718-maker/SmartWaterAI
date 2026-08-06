// ---------------------------------------------------------------
// Smart Water Guardian AI — frontend logic
// Talks to the Flask backend running at API below.
// ---------------------------------------------------------------
const API = "http://127.0.0.1:5000/api";

async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Request failed: ${url}`);
  return res.json();
}

// ---------- Live metrics ----------
async function updateCurrent() {
  const data = await fetchJSON(`${API}/current`);

  document.getElementById("flow").textContent = `${data.flow_rate_lpm} L/min`;
  document.getElementById("expectedFlow").textContent = `${data.expected_flow_lpm} L/min`;
  document.getElementById("pressure").textContent = `${data.pressure_psi} psi`;
  document.getElementById("tds").textContent = `${data.tds_ppm} ppm`;
  document.getElementById("tank").textContent = `${data.tank_level_percent}%`;

  updateTankVisual(data.tank_level_percent);

  const statusEl = document.getElementById("status");
  if (data.is_anomaly) {
    statusEl.textContent = "⚠ Anomaly detected";
    statusEl.className = "status danger";
  } else {
    statusEl.textContent = "✓ System normal";
    statusEl.className = "status ok";
  }
}

// Animate the SVG tank fill to match the current level
function updateTankVisual(percent) {
  const tankHeight = 180;   // matches the rect height in the SVG
  const tankTop = 10;       // matches the rect y in the SVG
  const fillHeight = (percent / 100) * tankHeight;
  const fillY = tankTop + (tankHeight - fillHeight);

  const waterFill = document.getElementById("waterFill");
  const wave = document.getElementById("wave");
  waterFill.setAttribute("y", fillY);
  waterFill.setAttribute("height", fillHeight);
  wave.setAttribute("d", `M10,${fillY} Q 30,${fillY - 5} 50,${fillY} T 90,${fillY} T 110,${fillY} V 190 H 10 Z`);
}

// ---------- Alerts ----------
async function updateAlerts() {
  const alerts = await fetchJSON(`${API}/alerts`);
  const list = document.getElementById("alertList");
  list.innerHTML = "";

  if (alerts.length === 0) {
    list.innerHTML = `<li class="no-alert">No alerts right now — everything looks healthy.</li>`;
    return;
  }

  alerts.forEach((a) => {
    const li = document.createElement("li");
    li.className = a.severity.toLowerCase();
    const time = new Date(a.timestamp).toLocaleTimeString();
    li.innerHTML = `<strong>${a.type.replaceAll("_", " ")} · ${time}</strong>${a.message}`;
    list.appendChild(li);
  });
}

// ---------- Summary ----------
async function updateSummary() {
  const s = await fetchJSON(`${API}/summary`);
  document.getElementById("todayUsage").textContent = `${s.today_liters} L`;
  document.getElementById("avgUsage").textContent = `${s.avg_daily_liters} L`;
}

// ---------- History chart ----------
let usageChart;
async function loadChart() {
  const history = await fetchJSON(`${API}/history?hours=48`);
  const labels = history.map((h) => h.timestamp.slice(11, 16));
  const values = history.map((h) => h.usage_liters);

  const ctx = document.getElementById("usageChart").getContext("2d");
  if (usageChart) usageChart.destroy();
  usageChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Usage (L)",
        data: values,
        borderColor: "#4FD1C5",
        backgroundColor: "rgba(79,209,197,0.12)",
        borderWidth: 2,
        pointRadius: 0,
        tension: 0.35,
        fill: true,
      }],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#8FAAB0", maxTicksLimit: 8 }, grid: { color: "rgba(143,170,176,0.08)" } },
        y: { ticks: { color: "#8FAAB0" }, grid: { color: "rgba(143,170,176,0.08)" } },
      },
    },
  });
}

// ---------- Predictor slider ----------
async function updatePrediction(hour) {
  const result = await fetchJSON(`${API}/predict?hour=${hour}`);
  document.getElementById("predictedValue").textContent = `${result.predicted_usage_liters} L`;
}

function initPredictor() {
  const slider = document.getElementById("hourSlider");
  const label = document.getElementById("hourLabel");

  const render = () => {
    const hour = parseInt(slider.value, 10);
    label.textContent = `${String(hour).padStart(2, "0")}:00`;
    updatePrediction(hour);
  };

  slider.addEventListener("input", render);
  render();
}

// ---------- Boot ----------
async function refreshLiveData() {
  try {
    await Promise.all([updateCurrent(), updateAlerts(), updateSummary()]);
  } catch (err) {
    document.getElementById("status").textContent = "⚠ Backend not reachable";
    document.getElementById("status").className = "status danger";
    console.error(err);
  }
}

refreshLiveData();
loadChart();
initPredictor();

setInterval(refreshLiveData, 5000);
setInterval(loadChart, 30000);