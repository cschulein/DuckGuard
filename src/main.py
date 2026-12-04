
import threading
import time

import usb_monitor
import detector
import hid_monitor
import file_monitor
import keyboard_monitor
import device_protection
import authentication


def main():

    print("================================")
    print("          DUCKGUARD V3")
    print("     USB THREAT PROTECTION")
    print("================================")

    if not device_protection.is_admin():

        print(
            "[ERROR] Run DuckGuard as administrator."
        )

        return

    if not authentication.initialize_security():

        print("[SYSTEM] Security setup failed.")

        return

    if not device_protection.initialize_trusted_devices():

        print("[SYSTEM] Device setup cancelled.")

        return

    monitors = [
        usb_monitor.monitor_usb,
        detector.monitor_processes,
        hid_monitor.monitor_hid,
        file_monitor.monitor_files,
        keyboard_monitor.monitor_keyboard,
        device_protection.monitor_devices
    ]

    for monitor in monitors:

        thread = threading.Thread(
            target=monitor,
            daemon=True
        )

        thread.start()

    print("[SYSTEM] All monitors starting.")

    try:

        while True:

            device_protection.process_authorization_requests()

            time.sleep(0.1)

    except KeyboardInterrupt:

        print(
            "\n[SYSTEM] DuckGuard shutting down."
        )


if __name__ == "__main__":

    main()
