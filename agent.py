# agent.py
from typing import List, Dict, Optional
from tools.data_store import load_meds, save_meds, log_adherence
from tools.medicine_info import get_medicine_info
from tools.reminder_scheduler import ReminderScheduler

class MedicineAgent:
    def __init__(self, data_path: str = "data/meds.json"):
        self.data_path = data_path
        self.meds = load_meds(self.data_path)
        self.scheduler = ReminderScheduler(self._on_reminder_due)
        # register existing reminders
        for user_id, meds in self.meds.items():
            for m in meds:
                self.scheduler.schedule_reminder(user_id, m["name"], m["time"], m.get("dosage"))

    def add_medicine(self, user_id: str, name: str, time: str, dosage: Optional[str] = None) -> str:
        user = self.meds.setdefault(user_id, [])
        entry = {"name": name, "time": time, "dosage": dosage, "id": f"{name}-{time}"}
        user.append(entry)
        save_meds(self.data_path, self.meds)
        self.scheduler.schedule_reminder(user_id, name, time, dosage)
        return f"Added {name} at {time} for user {user_id}."

    def remove_medicine(self, user_id: str, name: str, time: str) -> str:
        if user_id not in self.meds:
            return "No medicines for that user."
        before = len(self.meds[user_id])
        self.meds[user_id] = [m for m in self.meds[user_id] if not (m["name"] == name and m["time"] == time)]
        save_meds(self.data_path, self.meds)
        self.scheduler.remove_reminder(user_id, name, time)
        return f"Removed {name} at {time} for user {user_id}. ({before} -> {len(self.meds[user_id])})"

    def get_schedule(self, user_id: str) -> List[Dict]:
        return self.meds.get(user_id, [])

    def get_medicine_details(self, name: str) -> str:
        # This tries external search/summarization if configured, else uses local fallback
        return get_medicine_info(name)

    def _on_reminder_due(self, user_id: str, name: str, time: str, dosage: Optional[str]):
        # This is the place where the agent "sends" a reminder.
        # For this basic version we print to console; you can extend to send emails, push, etc.
        msg = f"[REMINDER] user={user_id} : Take {name}"
        if dosage:
            msg += f" ({dosage})"
        msg += f" — scheduled at {time}"
        print(msg)

        # For daily adherence flow, we can log a missed flag (user input in demo)
        # The scheduler/agent will call log_adherence when user confirms in the demo flow.

    def confirm_taken(self, user_id: str, name: str, time: str, taken: bool):
        # Log adherence into daily log (data store)
        log_adherence(self.data_path, user_id, name, time, taken)
        return f"Logged taken={taken} for {name} at {time} for user {user_id}."

    def shutdown(self):
        self.scheduler.shutdown()
