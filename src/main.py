
import threading
import time

import usb_monitor
import src.detector as detector
import src.hid_monitor as hid_monitor
import src.file_monitor as file_monitor
import src.keyboard_monitor as keyboard_monitor
import src.device_protection as device_protection
import src.authentication as authentication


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
