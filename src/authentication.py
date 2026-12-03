
import hashlib
import hmac
import secrets
import json
import time
import getpass
import threading

from pathlib import Path


CONFIG_FILE = (
    Path(__file__).resolve().parent
    / "security_config.json"
)

PIN_LENGTH = 6
HASH_ITERATIONS = 600000

MAX_ATTEMPTS = 3
LOCKOUT_DURATION = 60

failed_attempts = 0
locked_until = 0.0

auth_lock = threading.Lock()


def hash_pin(pin, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode("utf-8"),
        salt,
        HASH_ITERATIONS
    ).hex()


def initialize_security():

    if CONFIG_FILE.exists():

        try:
            load_security_config()
            return True

        except (ValueError, KeyError, OSError):

            print("[SECURITY] Invalid security configuration.")
            return False

    print("\n[DUCKGUARD V3 SECURITY SETUP]")
    print("Create a six-digit security PIN.")

    while True:

        pin = getpass.getpass("Enter new PIN: ")

        if (
            len(pin) != PIN_LENGTH
            or not pin.isascii()
            or not pin.isdigit()
        ):

            print("PIN must contain exactly six digits.")
            continue

        confirmation = getpass.getpass("Confirm PIN: ")

        if pin != confirmation:

            print("PINs do not match.")
            continue

        break

    salt = secrets.token_bytes(32)

    configuration = {
        "salt": salt.hex(),
        "pin_hash": hash_pin(pin, salt)
    }

    temporary_file = CONFIG_FILE.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            configuration,
            file,
            indent=4
        )

    temporary_file.replace(CONFIG_FILE)

    print("[SECURITY] Security PIN configured.")

    return True


def load_security_config():

    with open(
        CONFIG_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        configuration = json.load(file)

    salt = bytes.fromhex(configuration["salt"])
    pin_hash = configuration["pin_hash"]

    if len(salt) != 32 or len(pin_hash) != 64:
        raise ValueError("Invalid security configuration")

    return configuration


def get_lockout_remaining():

    with auth_lock:

        remaining = locked_until - time.monotonic()

        return max(0, int(remaining + 0.999))


def verify_pin(pin):

    global failed_attempts
    global locked_until

    with auth_lock:

        now = time.monotonic()

        if now < locked_until:

            return False, "Verification temporarily locked."

        try:

            configuration = load_security_config()

            salt = bytes.fromhex(
                configuration["salt"]
            )

            stored_hash = configuration["pin_hash"]

            entered_hash = hash_pin(pin, salt)

        except (ValueError, KeyError, OSError):

            return False, "Security configuration error."

        if hmac.compare_digest(
            entered_hash,
            stored_hash
        ):

            failed_attempts = 0
            locked_until = 0.0

            return True, "Identity verified."

        failed_attempts += 1

        remaining = MAX_ATTEMPTS - failed_attempts

        if failed_attempts >= MAX_ATTEMPTS:

            locked_until = (
                time.monotonic() + LOCKOUT_DURATION
            )

            failed_attempts = 0

            return False, (
                "Too many incorrect attempts. "
                "Verification locked for 60 seconds."
            )

        return False, (
            f"Incorrect PIN. "
            f"{remaining} attempts remaining."
        )
