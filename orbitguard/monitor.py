"""Deterministic training events. No connection to live infrastructure."""
from collections import Counter, deque
from datetime import datetime, timedelta, timezone

def generate():
    start = datetime(2025, 1, 2, tzinfo=timezone.utc)
    events = []
    for i in range(1000):
        burst = i % 200 < 5
        action = "login_failed" if burst or i % 37 == 0 else "login_ok"
        if i % 187 == 70:
            action = "privilege_change"
        events.append({"id": i+1, "time": (start+timedelta(seconds=i*15)).isoformat(),
                       "actor": "demo-operator" if burst else f"user-{i%31:02}", "action": action})
    return events

def classify(events):
    failures = {}
    results = []
    for event in sorted(events, key=lambda e:e["time"]):
        alerts = []
        if event["action"] == "login_failed":
            now = datetime.fromisoformat(event["time"])
            window = failures.setdefault(event["actor"], deque())
            while window and now-window[0] > timedelta(minutes=5):
                window.popleft()
            window.append(now)
            if len(window) >= 4:
                alerts.append("Repeated login failures")
        if event["action"] == "privilege_change":
            alerts.append("Privilege change for review")
        results.append(dict(event, alerts=alerts))
    return results
