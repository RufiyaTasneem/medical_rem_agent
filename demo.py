# demo.py
import time
from agent import MedicineAgent

def interactive_demo():
    agent = MedicineAgent(data_path="data/meds.json")
    user = "user_1"

    print("Simple Medicine-Agent demo. Commands: add, remove, list, info, confirm, quit")
    try:
        while True:
            cmd = input("cmd> ").strip().lower()
            if cmd == "quit":
                break
            elif cmd.startswith("add"):
                # format: add name HH:MM [dosage]
                parts = cmd.split()
                if len(parts) < 3:
                    print("Usage: add NAME HH:MM [DOSAGE]")
                    continue
                name = parts[1]
                time_str = parts[2]
                dosage = " ".join(parts[3:]) if len(parts) > 3 else None
                print(agent.add_medicine(user, name, time_str, dosage))
            elif cmd.startswith("remove"):
                parts = cmd.split()
                if len(parts) < 3:
                    print("Usage: remove NAME HH:MM")
                    continue
                name = parts[1]; t = parts[2]
                print(agent.remove_medicine(user, name, t))
            elif cmd == "list":
                print(agent.get_schedule(user))
            elif cmd.startswith("info"):
                parts = cmd.split(maxsplit=1)
                if len(parts) < 2:
                    print("Usage: info NAME")
                    continue
                print(agent.get_medicine_details(parts[1]))
            elif cmd.startswith("confirm"):
                # confirm NAME HH:MM yes/no
                parts = cmd.split()
                if len(parts) < 4:
                    print("Usage: confirm NAME HH:MM yes/no")
                    continue
                name = parts[1]; t = parts[2]; yesno = parts[3].lower()
                taken = yesno in ("yes", "y", "true", "1")
                print(agent.confirm_taken(user, name, t, taken))
            else:
                print("Unknown command.")
    finally:
        agent.shutdown()
        print("Agent shutdown. Bye.")

if __name__ == "__main__":
    interactive_demo()
