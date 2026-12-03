
import wmi
import pythoncom
import time
import src.event_tracker as event_tracker
import src.logger as logger


def get_hid_devices(connection):

    devices = {}

    for device in connection.Win32_PnPEntity():

        if device.PNPClass in ["Keyboard", "HIDClass"]:

            devices[device.DeviceID] = device.Name

    return devices


def monitor_hid():

    pythoncom.CoInitialize()

    try:

        connection = wmi.WMI()

        print("[HID MONITOR] Monitoring HID devices...")

        previous_devices = get_hid_devices(connection)

        while True:

            current_devices = get_hid_devices(connection)

            for device_id in current_devices:

                if device_id not in previous_devices:

                    event_tracker.record_usb_connection()

                    logger.log_event(
                        "ALERT",
                        f"New HID device: "
                        f"{current_devices[device_id]} | "
                        f"Device ID: {device_id}"
                    )

            for device_id in previous_devices:

                if device_id not in current_devices:

                    logger.log_event(
                        "INFO",
                        f"HID disconnected: "
                        f"{previous_devices[device_id]}"
                    )

            previous_devices = current_devices

            time.sleep(0.5)

    finally:

        pythoncom.CoUninitialize()
