# tools/reminder_scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, time as dtime
from typing import Callable, Optional
import threading

# We'll schedule jobs by local time using cron-like triggers (hour/minute).
# For simple demo we assume times are "HH:MM" in 24-hour format.

class ReminderScheduler:
    def __init__(self, reminder_callback: Callable[[str, str, str, Optional[str]], None]):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        self.lock = threading.Lock()
        self.reminder_callback = reminder_callback
        self.job_map = {}  # key -> job

    def _job_key(self, user_id: str, name: str, time_str: str) -> str:
        return f"{user_id}::{name}::{time_str}"

    def schedule_reminder(self, user_id: str, name: str, time_str: str, dosage: Optional[str] = None):
        """Schedule a daily reminder at HH:MM local time."""
        hour, minute = map(int, time_str.split(":"))
        key = self._job_key(user_id, name, time_str)
        with self.lock:
            if key in self.job_map:
                return  # already scheduled
            trigger = CronTrigger(hour=hour, minute=minute)
            job = self.scheduler.add_job(self.reminder_callback, trigger, args=[user_id, name, time_str, dosage], id=key)
            self.job_map[key] = job

    def remove_reminder(self, user_id: str, name: str, time_str: str):
        key = self._job_key(user_id, name, time_str)
        with self.lock:
            job = self.job_map.pop(key, None)
            if job:
                try:
                    job.remove()
                except Exception:
                    pass

    def shutdown(self):
        self.scheduler.shutdown(wait=False)
