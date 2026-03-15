import json
import os
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_FILE = os.path.join(DATA_DIR, "history.json")

def load_history():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_history(history):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(DATA_FILE, 'w') as f:
        json.dump(history, f, indent=4)

def log_event(task_name: str, event_type: str, details: str = ""):
    """
    Logs a specific timestamped event for a task.
    event_type can be: "Start", "Pause", "Resume", "Finish", "Skip"
    """
    history = load_history()
    now = datetime.now()
    # Format: 2026-03-10 (Tuesday)
    today_str = now.strftime("%Y-%m-%d (%A)")
    time_str = now.strftime("%H:%M:%S")

    if today_str not in history:
        history[today_str] = []

    day_record = history[today_str]
    # Handle old format where day_record was a dictionary of {task_name: seconds}
    if isinstance(day_record, dict):
        history[today_str] = []
        day_record = history[today_str]

    event = {
        "time": time_str,
        "task": task_name,
        "event": event_type,
        "details": details
    }

    day_record.append(event)
    save_history(history)
