
import ctypes
import time
import json
import queue
import threading
import wmi
import pythoncom

from pathlib import Path

import src.logger as logger
import src.authorization_gui as authorization_gui
import src.keyboard_monitor as keyboard_monitor


PROTECTION_ENABLED = True
SCAN_INTERVAL = 0.5

TRUST_FILE = (
    Path(__file__).resolve().parent
    / "trusted_devices.json"
)

authorization_requests = queue.Queue()


def is_admin():

    return bool(
        ctypes.windll.shell32.IsUserAnAdmin()
    )


def load_trusted_devices():

    if not TRUST_FILE.exists():
        return set()

    with open(TRUST_FILE, "r", encoding="utf-8") as file:

        devices = json.load(file)

        return {
            device.upper()
            for device in devices
        }


def save_trusted_devices(trusted_devices):

    temporary_file = TRUST_FILE.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            sorted(trusted_devices),
            file,
            indent=4
        )

    temporary_file.replace(TRUST_FILE)


def get_keyboards(connection):

    keyboards = {}

    for device in connection.Win32_PnPEntity(
        PNPClass="Keyboard"
    ):

        if device.Present is False:
            continue

        device_id = device.DeviceID

        if not device_id:
            continue

        device_id = device_id.upper()

        if not device_id.startswith(
            ("HID\\VID_", "USB\\VID_")
        ):
            continue

        keyboards[device_id] = {
            "name": device.Name or "Unknown Keyboard"
        }

    return keyboards


def initialize_trusted_devices():

    if TRUST_FILE.exists():
        return True

    pythoncom.CoInitialize()

    try:

        connection = wmi.WMI()
        keyboards = get_keyboards(connection)

        print("\n[DUCKGUARD SETUP]")
        print("Disconnect all untrusted keyboards.")

        for device_id, device in keyboards.items():

            print(f"  {device['name']}")
            print(f"  {device_id}")

        confirmation = input(
            "\nType TRUST to approve these keyboards: "
        )

        if confirmation != "TRUST":
            return False

        save_trusted_devices(set(keyboards))

        print("[SETUP] Trusted keyboards saved.")

        return True

    finally:

        pythoncom.CoUninitialize()


def monitor_devices():

    if not PROTECTION_ENABLED:
        return

    pythoncom.CoInitialize()

    try:

        connection = wmi.WMI()

        trusted_devices = load_trusted_devices()

        pending_requests = {}
        denied_devices = set()

        previous_block_state = False

        print(
            "[DEVICE PROTECTION] "
            "Keyboard authorization active."
        )

        while True:

            keyboards = get_keyboards(connection)

            connected_devices = set(keyboards)

            unauthorized_devices = (
                connected_devices - trusted_devices
            )

            # Block keyboard input before showing popups.
            should_block = bool(unauthorized_devices)

            keyboard_monitor.set_authorization_block(
                should_block
            ) if should_block != previous_block_state else None

            if should_block != previous_block_state:

                if should_block:

                    logger.log_event(
                        "BLOCKED",
                        "Unauthorized keyboard connected. "
                        "Keyboard input suppressed."
                    )

                else:

                    logger.log_event(
                        "RESTORED",
                        "Authorization block released."
                    )

                previous_block_state = should_block

            # Remove disconnected devices.
            denied_devices.intersection_update(
                connected_devices
            )

            for device_id in list(pending_requests):

                request = pending_requests[device_id]

                if device_id not in connected_devices:

                    request["cancelled"].set()

                    del pending_requests[device_id]

                    continue

                if not request["finished"].is_set():
                    continue

                del pending_requests[device_id]

                if request["approved"]:

                    updated_devices = (
                        trusted_devices | {device_id}
                    )

                    save_trusted_devices(updated_devices)

                    trusted_devices = updated_devices

                    logger.log_event(
                        "TRUSTED",
                        f"Keyboard authorized: {device_id}"
                    )

                else:

                    denied_devices.add(device_id)

                    logger.log_event(
                        "DENIED",
                        f"Keyboard rejected: {device_id}"
                    )

            # Create authorization requests.
            for device_id in unauthorized_devices:

                if device_id in trusted_devices:
                    continue

                if device_id in pending_requests:
                    continue

                if device_id in denied_devices:
                    continue

                request = {
                    "name": keyboards[device_id]["name"],
                    "device_id": device_id,
                    "approved": False,
                    "finished": threading.Event(),
                    "cancelled": threading.Event()
                }

                pending_requests[device_id] = request

                authorization_requests.put(request)

            # Reevaluate after authorization decisions.
            should_block = bool(
                connected_devices - trusted_devices
            )

            if should_block != previous_block_state:

                keyboard_monitor.set_authorization_block(
                    should_block
                )

                previous_block_state = should_block

                if not should_block:

                    logger.log_event(
                        "RESTORED",
                        "Authorization block released."
                    )

            time.sleep(SCAN_INTERVAL)

    except Exception as error:

        logger.log_event(
            "ERROR",
            f"Device protection stopped: {error}"
        )

    finally:

        keyboard_monitor.set_authorization_block(False)

        pythoncom.CoUninitialize()


def process_authorization_requests():

    try:

        request = authorization_requests.get_nowait()

    except queue.Empty:

        return

    try:

        if request["cancelled"].is_set():
            return

        request["approved"] = (
            authorization_gui.ask_authorization(
                request["name"],
                request["device_id"],
                request["cancelled"]
            )
        )

    finally:

        request["finished"].set()

        authorization_requests.task_done()
