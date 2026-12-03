
import psutil
import time
import src.event_tracker as event_tracker
import src.logger as logger


def get_usb_devices():

    usb_devices = []

    partitions = psutil.disk_partitions()

    for partition in partitions:

        if "removable" in partition.opts.lower():
            usb_devices.append(partition.device)

    return usb_devices


def monitor_usb():

    print("[USB MONITOR] Watching for USB storage devices...")

    previous_devices = get_usb_devices()

    while True:

        current_devices = get_usb_devices()

        for device in current_devices:

            if device not in previous_devices:

                event_tracker.record_usb_connection()

                logger.log_event(
                    "ALERT",
                    f"New USB storage device detected: {device}"
                )

        for device in previous_devices:

            if device not in current_devices:

                logger.log_event(
                    "INFO",
                    f"USB storage device disconnected: {device}"
                )

        previous_devices = current_devices

        time.sleep(2)
