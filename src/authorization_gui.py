
import tkinter as tk
import secrets

import src.authentication as authentication


BACKGROUND = "#111827"
PANEL = "#1f2937"
BLUE = "#60a5fa"
RED = "#f87171"
GREEN = "#4ade80"
YELLOW = "#fbbf24"
GRAY = "#9ca3af"


def create_mouse_button(
    parent,
    text,
    callback,
    background,
    width=18
):

    button = tk.Label(
        parent,
        text=text,
        bg=background,
        fg="white",
        font=("Arial", 11, "bold"),
        width=width,
        padx=8,
        pady=12,
        cursor="hand2"
    )

    button.bind(
        "<ButtonRelease-1>",
        lambda event: callback()
    )

    return button


def ask_authorization(
    device_name,
    device_id,
    cancelled
):

    approved = False
    entered_pin = ""

    window = tk.Tk()

    window.title("DuckGuard V3 - Authorization")
    window.geometry("560x440")
    window.resizable(False, False)
    window.configure(bg=BACKGROUND)
    window.attributes("-topmost", True)

    def deny():

        nonlocal approved

        approved = False
        window.destroy()

    def check_connection():

        if cancelled.is_set():

            deny()
            return

        window.after(200, check_connection)

    def clear_window():

        for widget in window.winfo_children():

            widget.destroy()

    def show_pin_screen():

        nonlocal entered_pin

        entered_pin = ""

        clear_window()

        window.geometry("560x680")

        tk.Label(
            window,
            text="DUCKGUARD V3",
            font=("Arial", 22, "bold"),
            fg=BLUE,
            bg=BACKGROUND
        ).pack(pady=(20, 5))

        tk.Label(
            window,
            text="Identity Verification Required",
            font=("Arial", 16, "bold"),
            fg="white",
            bg=BACKGROUND
        ).pack(pady=10)

        tk.Label(
            window,
            text=(
                "Enter your security PIN to trust this device.\n"
                "Physical keyboard input remains blocked."
            ),
            font=("Arial", 11),
            fg=GRAY,
            bg=BACKGROUND
        ).pack(pady=10)

        pin_display = tk.Label(
            window,
            text="○ ○ ○ ○ ○ ○",
            font=("Arial", 25, "bold"),
            fg="white",
            bg="#030712",
            width=18,
            pady=12
        )

        pin_display.pack(pady=10)

        status_label = tk.Label(
            window,
            text="",
            font=("Arial", 10, "bold"),
            fg=RED,
            bg=BACKGROUND,
            wraplength=480
        )

        status_label.pack(pady=5)

        def update_display():

            filled = "● " * len(entered_pin)

            empty = "○ " * (
                authentication.PIN_LENGTH
                - len(entered_pin)
            )

            pin_display.config(
                text=filled + empty
            )

        def add_digit(digit):

            nonlocal entered_pin

            if authentication.get_lockout_remaining() > 0:
                return

            if len(entered_pin) < authentication.PIN_LENGTH:

                entered_pin += digit
                update_display()

        def clear_pin():

            nonlocal entered_pin

            entered_pin = ""
            update_display()

        def delete_digit():

            nonlocal entered_pin

            entered_pin = entered_pin[:-1]
            update_display()

        def verify():

            nonlocal approved
            nonlocal entered_pin

            if cancelled.is_set():

                deny()
                return

            if authentication.get_lockout_remaining() > 0:
                return

            if len(entered_pin) != authentication.PIN_LENGTH:

                status_label.config(
                    text="Enter all six digits."
                )

                return

            success, message = authentication.verify_pin(
                entered_pin
            )

            entered_pin = ""
            update_display()

            if success and not cancelled.is_set():

                approved = True
                window.destroy()

            else:

                status_label.config(
                    text=message,
                    fg=RED
                )

        def update_lockout():

            remaining = (
                authentication.get_lockout_remaining()
            )

            if remaining > 0:

                status_label.config(
                    text=(
                        f"Verification locked. "
                        f"Try again in {remaining}s."
                    ),
                    fg=YELLOW
                )

            elif status_label.cget("text").startswith(
                "Verification locked."
            ):

                status_label.config(
                    text="You may try again.",
                    fg=GREEN
                )

            window.after(250, update_lockout)

        digits = list("0123456789")

        secrets.SystemRandom().shuffle(digits)

        keypad = tk.Frame(
            window,
            bg=BACKGROUND
        )

        keypad.pack(pady=10)

        for index, digit in enumerate(digits[:9]):

            button = create_mouse_button(
                keypad,
                digit,
                lambda value=digit: add_digit(value),
                PANEL,
                width=8
            )

            button.grid(
                row=index // 3,
                column=index % 3,
                padx=5,
                pady=5
            )

        create_mouse_button(
            keypad,
            "Clear",
            clear_pin,
            "#374151",
            width=8
        ).grid(
            row=3,
            column=0,
            padx=5,
            pady=5
        )

        create_mouse_button(
            keypad,
            digits[9],
            lambda: add_digit(digits[9]),
            PANEL,
            width=8
        ).grid(
            row=3,
            column=1,
            padx=5,
            pady=5
        )

        create_mouse_button(
            keypad,
            "Delete",
            delete_digit,
            "#374151",
            width=8
        ).grid(
            row=3,
            column=2,
            padx=5,
            pady=5
        )

        create_mouse_button(
            window,
            "VERIFY AND AUTHORIZE",
            verify,
            "#166534",
            width=30
        ).pack(pady=8)

        create_mouse_button(
            window,
            "DENY DEVICE",
            deny,
            "#991b1b",
            width=30
        ).pack(pady=5)

        update_lockout()

    tk.Label(
        window,
        text="DUCKGUARD V3",
        font=("Arial", 22, "bold"),
        fg=BLUE,
        bg=BACKGROUND
    ).pack(pady=(20, 5))

    tk.Label(
        window,
        text="Unrecognized Keyboard Detected",
        font=("Arial", 15, "bold"),
        fg=RED,
        bg=BACKGROUND
    ).pack(pady=10)

    tk.Label(
        window,
        text=device_name,
        font=("Arial", 12),
        fg="white",
        bg=BACKGROUND
    ).pack(pady=5)

    tk.Label(
        window,
        text=device_id,
        font=("Arial", 9),
        fg=GRAY,
        bg=BACKGROUND,
        wraplength=500
    ).pack(pady=5)

    tk.Label(
        window,
        text="KEYBOARD INPUT BLOCK REQUESTED",
        font=("Arial", 13, "bold"),
        fg=YELLOW,
        bg=BACKGROUND
    ).pack(pady=15)

    tk.Label(
        window,
        text=(
            "Device authorization requires identity verification.\n"
            "Use your mouse to make a selection."
        ),
        font=("Arial", 11),
        fg="white",
        bg=BACKGROUND
    ).pack(pady=5)

    tk.Label(
        window,
        text="Would you like to trust this device?",
        font=("Arial", 13),
        fg="white",
        bg=BACKGROUND
    ).pack(pady=15)

    button_frame = tk.Frame(
        window,
        bg=BACKGROUND
    )

    button_frame.pack(pady=10)

    create_mouse_button(
        button_frame,
        "NO - Keep Blocked",
        deny,
        "#991b1b"
    ).pack(side="left", padx=10)

    create_mouse_button(
        button_frame,
        "YES - Verify Identity",
        show_pin_screen,
        "#166534"
    ).pack(side="left", padx=10)

    tk.Label(
        window,
        text="Unplug an unauthorized keyboard to restore access.",
        font=("Arial", 9),
        fg=GRAY,
        bg=BACKGROUND
    ).pack(pady=10)

    window.bind(
        "<KeyPress>",
        lambda event: "break"
    )

    window.protocol(
        "WM_DELETE_WINDOW",
        deny
    )

    window.after(200, check_connection)

    window.mainloop()

    return approved
