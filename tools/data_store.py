# tools/data_store.py
import json
import os
from datetime import datetime
from typing import Dict, Any

def load_meds(path: str) -> Dict[str, Any]:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_meds(path: str, data: Dict[str, Any]):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def log_adherence(path: str, user_id: str, name: str, time_str: str, taken: bool):
    # store adherence in the same folder as a separate file
    log_folder = os.path.join(os.path.dirname(path), "logs")
    os.makedirs(log_folder, exist_ok=True)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    log_path = os.path.join(log_folder, f"{user_id}-{today}.json")
    entry = {"timestamp": datetime.utcnow().isoformat(), "name": name, "time": time_str, "taken": taken}
    logs = []
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = []
    logs.append(entry)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)
