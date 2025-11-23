# Medicine Reminder + Health Info Agent

## Overview
This project provides:
- Daily medicine reminders (scheduling via APScheduler)
- Local + optional Google Custom Search based medicine information lookup
- Simple adherence logging (per user, per day)

## Setup
1. Create a virtualenv and install:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
