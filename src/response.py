
import psutil
import src.logger as logger

PROTECTION_ENABLED = False
AUTO_TERMINATE_THRESHOLD = 80

PROTECTED_TARGETS = {
    "powershell.exe",
    "pwsh.exe",
    "cmd.exe"
}


def respond_to_threat(process, score):

    if score < 50:
        return

    try:

        name = process.name().lower()
        pid = process.pid

        if name not in PROTECTED_TARGETS:
            return

        if not PROTECTION_ENABLED:

            logger.log_event(
                "RESPONSE",
                f"Monitoring mode: would evaluate "
                f"{name} (PID: {pid}) for termination"
            )

            return

        if score < AUTO_TERMINATE_THRESHOLD:

            logger.log_event(
                "RESPONSE",
                f"Manual review required for "
                f"{name} (PID: {pid})"
            )

            return

        process.terminate()
        process.wait(timeout=3)

        logger.log_event(
            "BLOCKED",
            f"Terminated suspicious process: "
            f"{name} | PID: {pid} | Score: {score}"
        )

    except psutil.NoSuchProcess:

        logger.log_event(
            "INFO",
            "Suspicious process already exited"
        )

    except psutil.AccessDenied:

        logger.log_event(
            "ERROR",
            "Permission denied while terminating process"
        )

    except psutil.TimeoutExpired:

        logger.log_event(
            "ERROR",
            "Process termination could not be confirmed"
        )
