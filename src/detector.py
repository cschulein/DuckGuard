
import psutil
import time
import src.event_tracker as event_tracker
import src.logger as logger
import src.response as response


def analyze_process(process):

    name = process.name().lower()

    if name not in ["powershell.exe", "pwsh.exe", "cmd.exe"]:
        return

    command = " ".join(process.cmdline()).lower()

    score = 10
    reasons = ["New command shell launched"]

    if event_tracker.recent_usb_connection():
        score += 30
        reasons.append(
            "Shell launched shortly after USB connection"
        )

    if "-windowstyle hidden" in command:
        score += 20
        reasons.append("Hidden execution")

    if "-executionpolicy bypass" in command:
        score += 20
        reasons.append("Execution policy bypass")

    if "-encodedcommand" in command:
        score += 30
        reasons.append("Encoded command detected")

    if score >= 80:
        severity = "CRITICAL"

    elif score >= 50:
        severity = "HIGH"

    elif score >= 25:
        severity = "MEDIUM"

    else:
        severity = "LOW"

    message = (
        f"Process: {name} | "
        f"PID: {process.pid} | "
        f"Threat Score: {score} | "
        f"Reasons: {', '.join(reasons)}"
    )

    logger.log_event(severity, message)

    response.respond_to_threat(process, score)


def monitor_processes():

    print("[PROCESS MONITOR] Monitoring processes...")

    previous_processes = set(psutil.pids())

    while True:

        current_processes = set(psutil.pids())

        new_processes = current_processes - previous_processes

        for pid in new_processes:

            try:

                process = psutil.Process(pid)
                analyze_process(process)

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        previous_processes = current_processes

        time.sleep(0.5)
