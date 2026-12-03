
from datetime import datetime
from pathlib import Path
import threading

log_folder = Path(__file__).resolve().parent / "logs"
log_folder.mkdir(exist_ok=True)

log_file = log_folder / "alerts.txt"
log_lock = threading.Lock()


def log_event(severity, message):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = f"[{timestamp}] [{severity}] {message}"

    with log_lock:

        with open(log_file, "a", encoding="utf-8") as file:

            file.write(entry + "\n")

        print(entry)
