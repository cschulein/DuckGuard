
import os
import time
import usb_monitor
import src.logger as logger


def scan_files(device):

    files = {}

    for root, directories, filenames in os.walk(device):

        for filename in filenames:

            path = os.path.join(root, filename)

            try:

                stats = os.stat(path)

                files[path] = (
                    stats.st_size,
                    stats.st_mtime_ns
                )

            except OSError:
                continue

    return files


def monitor_files():

    print("[FILE MONITOR] Monitoring USB file activity...")

    previous_snapshots = {}

    while True:

        devices = usb_monitor.get_usb_devices()

        for device in devices:

            current_files = scan_files(device)

            if device in previous_snapshots:

                previous_files = previous_snapshots[device]

                for path in current_files:

                    if path not in previous_files:

                        logger.log_event(
                            "WARNING",
                            f"New USB file created: {path}"
                        )

                    elif current_files[path] != previous_files[path]:

                        logger.log_event(
                            "WARNING",
                            f"USB file modified: {path}"
                        )

                for path in previous_files:

                    if path not in current_files:

                        logger.log_event(
                            "INFO",
                            f"USB file removed: {path}"
                        )

            previous_snapshots[device] = current_files

        for device in list(previous_snapshots):

            if device not in devices:

                del previous_snapshots[device]

        time.sleep(1)
