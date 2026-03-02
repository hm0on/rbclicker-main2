import os
import sys
import tkinter as tk
from typing import Optional, Tuple
from tkinter import messagebox
from tkinter import ttk


APP_NAME = "RBClicker"
AUTOSTART_FLAG = "--autostart"


def show_info_box(title: str, text: str) -> None:
    dialog_root = tk.Tk()
    dialog_root.withdraw()
    messagebox.showinfo(title, text, parent=dialog_root)
    dialog_root.destroy()


def get_autostart_command() -> str:
    executable_path = os.path.abspath(sys.executable)
    script_path = os.path.abspath(__file__)

    if os.name == "nt" and executable_path.lower().endswith("python.exe"):
        pythonw_path = executable_path[:-10] + "pythonw.exe"
        if os.path.exists(pythonw_path):
            executable_path = pythonw_path

    return f'"{executable_path}" "{script_path}" {AUTOSTART_FLAG}'


def ensure_autostart_enabled() -> Tuple[bool, Optional[str]]:
    if os.name != "nt":
        return False, "Автозапуск через реестр доступен только на Windows."

    try:
        import winreg

        run_key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        command = get_autostart_command()

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            run_key_path,
            0,
            winreg.KEY_READ | winreg.KEY_WRITE,
        ) as run_key:
            current_value = ""
            try:
                current_value, _ = winreg.QueryValueEx(run_key, APP_NAME)
            except FileNotFoundError:
                pass

            if current_value != command:
                winreg.SetValueEx(run_key, APP_NAME, 0, winreg.REG_SZ, command)
                return True, None

            return False, None
    except OSError as exc:
        return False, str(exc)


def create_main_window() -> tk.Tk:
    root = tk.Tk()
    root.title("RBClicker")
    root.geometry("280x140")
    root.resizable(False, False)

    frame = ttk.Frame(root, padding=16)
    frame.pack(fill="both", expand=True)

    label = ttk.Label(frame, text="привет", font=("Segoe UI", 14))
    label.pack(pady=(0, 12))

    button = ttk.Button(frame, text="старт / стоп", command=lambda: None)
    button.pack()

    return root


def main() -> int:
    if AUTOSTART_FLAG in sys.argv:
        show_info_box("RBClicker", "Программа запущена через автозапуск.")
        return 0

    autostart_enabled_now, autostart_error = ensure_autostart_enabled()

    app = create_main_window()
    if autostart_error:
        messagebox.showwarning("RBClicker", f"Автозапуск не включен: {autostart_error}", parent=app)
    elif autostart_enabled_now:
        messagebox.showinfo("RBClicker", "Автозапуск включен.", parent=app)
    else:
        messagebox.showinfo("RBClicker", "Программа запущена", parent=app)

    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
