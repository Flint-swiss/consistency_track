import time
import json
import threading
from datetime import datetime, timedelta
from plyer import notification
import tkinter as tk
from tkinter import messagebox
import psutil

try:
    import winsound
    def beep():
        winsound.Beep(1000, 400)
except:
    def beep():
        pass

STRICT_MODE = True
LOG_FILE = "progress_log.json"

messages = [
    "Stay consistent. Greatness is built daily.",
    "You said you wanted to grow. This is the moment.",
    "No excuses. Just results.",
    "Discipline over motivation. Keep going.",
    "If you skip today, you feel it tomorrow.",
    "You either suffer discipline or regret. Choose wisely."
]

TEST_MODE = False

if TEST_MODE:
    now = datetime.now() + timedelta(minutes=1)
    test_time = now.strftime("%H:%M")
    schedule = {test_time: "TEST NOTIFICATION"}
else:
    schedule = {
        "21:30": "Start Work Session",
        "23:30": "Take a Break",
        "00:00": "Prayer Time",
        "01:00": "Resume Work",
        "02:00": "Sleep & Recover"
    }

def load_logs():
    try:
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_log(entry):
    logs = load_logs()
    today = datetime.now().strftime("%Y-%m-%d")

    if today not in logs:
        logs[today] = []

    logs[today].append(entry)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)

def send_notification(title, message):
    beep()
    try:
        notification.notify(
            title=title,
            message=message,
            timeout=10
        )
    except:
        pass

def track_activity():
    while True:
        try:
            apps = []
            for proc in psutil.process_iter(['name']):
                try:
                    apps.append(proc.info['name'])
                except:
                    pass

            apps_str = str(apps)

            if "Photoshop.exe" in apps_str:
                save_log("Designing detected")

            elif "Code.exe" in apps_str or "python.exe" in apps_str:
                save_log("Coding detected")

        except:
            pass

        time.sleep(120)

def check_time():
    triggered = set()

    while True:
        now = datetime.now().strftime("%H:%M")

        if now in schedule and now not in triggered:
            msg = schedule[now]
            motivation = messages[int(time.time()) % len(messages)]

            send_notification(
                "Discipline Reminder",
                f"{msg}\n{motivation}"
            )

            save_log(f"{msg} at {now}")
            triggered.add(now)

        time.sleep(20)

class TrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Discipline System")
        self.root.geometry("420x520")
        self.root.configure(bg="#0f0f0f")

        self.label = tk.Label(
            root,
            text="DISCIPLINE SYSTEM",
            fg="#00ffcc",
            bg="#0f0f0f",
            font=("Arial", 16, "bold")
        )
        self.label.pack(pady=15)

        self.time_label = tk.Label(
            root,
            text="",
            fg="white",
            bg="#0f0f0f",
            font=("Arial", 12)
        )
        self.time_label.pack(pady=5)

        self.update_clock()

        tk.Button(root, text="Mark Done",
                  command=self.mark_done,
                  bg="#00aa00", fg="white", width=20).pack(pady=10)

        tk.Button(root, text="Skipped",
                  command=self.mark_skipped,
                  bg="#aa0000", fg="white", width=20).pack(pady=10)

        tk.Button(root, text="View Logs",
                  command=self.show_logs,
                  width=20).pack(pady=10)

        tk.Button(root, text="Exit",
                  command=root.quit,
                  width=20).pack(pady=20)

    def update_clock(self):
        now = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=f"Time: {now}")
        self.root.after(1000, self.update_clock)

    def mark_done(self):
        save_log("Session Completed")
        messagebox.showinfo("Progress", "Good. Stay disciplined.")

    def mark_skipped(self):
        save_log("Session Skipped")

        if STRICT_MODE:
            messagebox.showwarning(
                "Warning",
                "You skipped. Stay consistent."
            )
        else:
            messagebox.showinfo("Note", "Try again next time.")

    def show_logs(self):
        logs = load_logs()
        text = "\n\n".join(
            [f"{day}:\n" + "\n".join(entries)
             for day, entries in logs.items()]
        )

        messagebox.showinfo("Logs", text if text else "No logs yet.")

if __name__ == "__main__":
    threading.Thread(target=check_time, daemon=True).start()
    threading.Thread(target=track_activity, daemon=True).start()

    root = tk.Tk()
    app = TrackerApp(root)
    root.mainloop()