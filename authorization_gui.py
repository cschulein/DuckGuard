
import tkinter as tk


def ask_authorization(device_name, device_id, cancelled):

    approved = False

    window = tk.Tk()

    window.title("DuckGuard - Device Authorization")
    window.geometry("560x440")
    window.resizable(False, False)
    window.configure(bg="#111827")
    window.attributes("-topmost", True)

    def approve(event=None):

        nonlocal approved

        if cancelled.is_set():
            approved = False
        else:
            approved = True

        window.destroy()

    def deny(event=None):

        nonlocal approved

        approved = False

        window.destroy()

    def check_connection():

        if cancelled.is_set():

            deny()

            return

        window.after(200, check_connection)

    tk.Label(
        window,
        text="DUCKGUARD V2",
        font=("Arial", 22, "bold"),
        fg="#60a5fa",
        bg="#111827"
    ).pack(pady=(20, 5))

    tk.Label(
        window,
        text="Unrecognized Keyboard Detected",
        font=("Arial", 15, "bold"),
        fg="#f87171",
        bg="#111827"
    ).pack(pady=10)

    tk.Label(
        window,
        text=device_name,
        font=("Arial", 12),
        fg="white",
        bg="#111827"
    ).pack(pady=5)

    tk.Label(
        window,
        text=device_id,
        font=("Arial", 9),
        fg="#9ca3af",
        bg="#111827",
        wraplength=500
    ).pack(pady=5)

    tk.Label(
        window,
        text="KEYBOARD INPUT BLOCK REQUESTED",
        font=("Arial", 13, "bold"),
        fg="#fbbf24",
        bg="#111827"
    ).pack(pady=15)

    tk.Label(
        window,
        text=(
            "Keyboard input is suppressed during authorization.\n"
            "Use your mouse to make a selection."
        ),
        font=("Arial", 11),
        fg="white",
        bg="#111827"
    ).pack(pady=5)

    tk.Label(
        window,
        text="Would you like to trust this device?",
        font=("Arial", 13),
        fg="white",
        bg="#111827"
    ).pack(pady=15)

    button_frame = tk.Frame(
        window,
        bg="#111827"
    )

    button_frame.pack(pady=10)

    deny_button = tk.Label(
        button_frame,
        text="NO - Keep Blocked",
        bg="#991b1b",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=15,
        pady=12,
        cursor="hand2"
    )

    deny_button.pack(side="left", padx=10)

    deny_button.bind("<ButtonRelease-1>", deny)

    approve_button = tk.Label(
        button_frame,
        text="YES - Trust Device",
        bg="#166534",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=15,
        pady=12,
        cursor="hand2"
    )

    approve_button.pack(side="left", padx=10)

    approve_button.bind("<ButtonRelease-1>", approve)

    tk.Label(
        window,
        text="Unplug an unauthorized keyboard to restore access.",
        font=("Arial", 9),
        fg="#9ca3af",
        bg="#111827"
    ).pack(pady=10)

    window.bind(
        "<KeyPress>",
        lambda event: "break"
    )

    window.protocol("WM_DELETE_WINDOW", deny)

    window.after(200, check_connection)

    window.mainloop()

    return approved
