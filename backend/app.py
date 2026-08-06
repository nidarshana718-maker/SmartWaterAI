"""
Smart Water Guardian AI - Backend
-----------------------------------
A Flask REST API that:
1. Simulates smart water-meter sensor readings (flow, pressure, quality, tank level)
2. Trains a small ML model (scikit-learn) to predict expected water usage per hour
3. Runs rule-based + statistical anomaly detection to flag possible leaks / wastage
4. Exposes endpoints the frontend dashboard polls for live data

Run with:  python app.py
Server starts at http://127.0.0.1:5000
"""

import random
import datetime
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
CORS(app)  # allow the frontend (opened as a plain HTML file) to call this API

# ---------------------------------------------------------------------------
# 1. SIMULATED HISTORICAL DATA  (stands in for "real" smart-meter history)
# ---------------------------------------------------------------------------

def generate_history(days=7):
    """Creates hourly usage history for the last `days` days with a realistic
    daily pattern (low at night, peaks morning & evening)."""
    history = []
    now = datetime.datetime.now()
    for i in range(days * 24):
        ts = now - datetime.timedelta(hours=(days * 24 - i))
        hour = ts.hour
        # Two daily peaks (morning ~7am, evening ~8pm) using sine waves
        pattern = 6 + 5 * np.sin((hour - 7) / 24 * 2 * np.pi) + \
                  3 * np.sin((hour - 20) / 12 * 2 * np.pi)
        usage = max(pattern + random.uniform(-1.2, 1.2), 0.5)
        history.append({
            "timestamp": ts.isoformat(),
            "hour": hour,
            "usage_liters": round(usage, 2),
        })
    return history


HISTORY = generate_history()

# ---------------------------------------------------------------------------
# 2. TRAIN A SIMPLE ML MODEL TO PREDICT "EXPECTED" USAGE FOR ANY HOUR
#    (This is the "AI" brain: it learns the household's normal pattern so it
#     can later tell the difference between normal usage and a leak/anomaly)
# ---------------------------------------------------------------------------

def train_model():
    hours = np.array([h["hour"] for h in HISTORY]).reshape(-1, 1)
    # Give the model sin/cos of the hour so it can learn the daily cycle
    features = np.hstack([
        hours,
        np.sin(hours / 24 * 2 * np.pi),
        np.cos(hours / 24 * 2 * np.pi),
    ])
    target = np.array([h["usage_liters"] for h in HISTORY])
    model = LinearRegression()
    model.fit(features, target)
    return model


MODEL = train_model()


def predict_usage(hour: int) -> float:
    features = np.array([[hour, np.sin(hour / 24 * 2 * np.pi), np.cos(hour / 24 * 2 * np.pi)]])
    prediction = MODEL.predict(features)[0]
    return round(max(prediction, 0), 2)


# ---------------------------------------------------------------------------
# 3. LIVE SENSOR SIMULATION + ANOMALY / LEAK DETECTION
# ---------------------------------------------------------------------------

TANK_LEVEL = 78.0   # percent, mutated over time
ALERTS = []         # most recent alerts, newest first


def simulate_current_reading():
    global TANK_LEVEL
    now = datetime.datetime.now()
    expected = predict_usage(now.hour)

    # ~15% of the time, simulate an anomaly (leak / burst pipe) for demo purposes
    is_anomaly = random.random() < 0.15
    if is_anomaly:
        flow = expected * random.uniform(2.5, 4.0)
        pressure = 40 - random.uniform(8, 15)
    else:
        flow = max(expected + random.uniform(-1, 1), 0)
        pressure = 40 + random.uniform(-2, 2)

    tds = 150 + random.uniform(-15, 15)  # water quality (Total Dissolved Solids, ppm)

    # Tank drains with usage, refills a little randomly (simulated supply line)
    TANK_LEVEL = max(0, min(100, TANK_LEVEL - flow * 0.05 + random.uniform(-0.1, 0.4)))

    reading = {
        "timestamp": now.isoformat(),
        "flow_rate_lpm": round(flow, 2),
        "expected_flow_lpm": expected,
        "pressure_psi": round(pressure, 2),
        "tds_ppm": round(tds, 2),
        "tank_level_percent": round(TANK_LEVEL, 1),
        "is_anomaly": is_anomaly,
    }
    check_for_alerts(reading)
    return reading


def check_for_alerts(reading):
    """Rule-based + statistical checks on top of the ML baseline. This is what
    turns 'raw numbers' into 'actionable warnings' for the user."""
    flow = reading["flow_rate_lpm"]
    expected = reading["expected_flow_lpm"]
    pressure = reading["pressure_psi"]
    tank = reading["tank_level_percent"]

    alert = None
    if flow > expected * 2 and pressure < 35:
        alert = {
            "type": "LEAK_DETECTED",
            "severity": "HIGH",
            "message": f"Flow is {flow} L/min (expected ~{expected}) with a pressure drop to "
                       f"{pressure} psi. This pattern strongly suggests a pipe leak or burst.",
        }
    elif flow > expected * 1.8:
        alert = {
            "type": "HIGH_USAGE",
            "severity": "MEDIUM",
            "message": f"Usage of {flow} L/min is much higher than the expected {expected} L/min "
                       f"for this hour. Check for an open tap or running appliance.",
        }
    elif tank < 15:
        alert = {
            "type": "LOW_TANK",
            "severity": "MEDIUM",
            "message": f"Tank level is low ({tank}%). Consider checking the supply / refill schedule.",
        }

    if alert:
        alert["timestamp"] = reading["timestamp"]
        ALERTS.insert(0, alert)
        del ALERTS[20:]  # keep only the most recent 20


# ---------------------------------------------------------------------------
# 4. API ROUTES
# ---------------------------------------------------------------------------

@app.route("/api/current")
def api_current():
    return jsonify(simulate_current_reading())


@app.route("/api/history")
def api_history():
    hours = int(request.args.get("hours", 48))
    return jsonify(HISTORY[-hours:])


@app.route("/api/predict")
def api_predict():
    hour = int(request.args.get("hour", datetime.datetime.now().hour))
    return jsonify({"hour": hour, "predicted_usage_liters": predict_usage(hour)})


@app.route("/api/alerts")
def api_alerts():
    return jsonify(ALERTS)


@app.route("/api/summary")
def api_summary():
    today = sum(h["usage_liters"] for h in HISTORY[-24:])
    week = sum(h["usage_liters"] for h in HISTORY)
    return jsonify({
        "today_liters": round(today, 1),
        "week_liters": round(week, 1),
        "avg_daily_liters": round(week / 7, 1),
        "tank_level_percent": round(TANK_LEVEL, 1),
        "active_alerts": len(ALERTS),
    })


@app.route("/")
def home():
    return jsonify({
        "message": "Smart Water Guardian AI backend is running.",
        "endpoints": ["/api/current", "/api/history", "/api/predict", "/api/alerts", "/api/summary"],
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)