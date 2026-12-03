
import time

last_usb_connection = None


def record_usb_connection():

    global last_usb_connection

    last_usb_connection = time.monotonic()


def recent_usb_connection():

    if last_usb_connection is None:
        return False

    elapsed_time = time.monotonic() - last_usb_connection

    return elapsed_time <= 30
