
import keyboard
import time
import threading

from collections import deque

import src.logger as logger


PROTECTION_ENABLED = True

KEYSTROKE_THRESHOLD = 40
TIME_WINDOW = 1.0
BLOCK_DURATION = 3.0

keystroke_times = deque()

blocked_until = 0.0
authorization_block = False
alert_pending = False

state_lock = threading.Lock()


def set_authorization_block(enabled):

    global authorization_block

    with state_lock:

        authorization_block = enabled
        keystroke_times.clear()


def handle_keyboard_event(event):

    global blocked_until
    global alert_pending

    now = time.monotonic()

    with state_lock:

        # V2: Unauthorized device protection
        if authorization_block:
            return False

        # V1: Existing temporary block
        if now < blocked_until:
            return False

        if event.event_type != keyboard.KEY_DOWN:
            return True

        keystroke_times.append(now)

        while keystroke_times:

            if now - keystroke_times[0] <= TIME_WINDOW:
                break

            keystroke_times.popleft()

        # V1: Rapid keystroke detection
        if len(keystroke_times) >= KEYSTROKE_THRESHOLD:

            keystroke_times.clear()
            alert_pending = True

            if PROTECTION_ENABLED:

                blocked_until = now + BLOCK_DURATION

                return False

        return True


def monitor_keyboard():

    global alert_pending

    print("[KEYBOARD MONITOR] Keyboard protection active.")

    hook = keyboard.hook(
        handle_keyboard_event,
        suppress=True
    )

    try:

        while True:

            with state_lock:

                detected = alert_pending
                alert_pending = False

            if detected:

                logger.log_event(
                    "CRITICAL",
                    "Abnormally rapid keyboard input detected"
                )

                if PROTECTION_ENABLED:

                    logger.log_event(
                        "BLOCKED",
                        f"Keyboard input blocked for "
                        f"{BLOCK_DURATION} seconds"
                    )

            time.sleep(0.05)

    finally:

        keyboard.unhook(hook)
