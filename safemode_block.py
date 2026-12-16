# safemode_block.py
import os
import sys
import ctypes
import subprocess
import tkinter as tk
from tkinter import messagebox


def is_safe_mode() -> bool:
    try:
        return ctypes.windll.user32.GetSystemMetrics(67) != 0
    except Exception:
        return False


def show_error():
    try:
        root = tk.Tk()
        root.attributes("-fullscreen", True)
        root.attributes("-topmost", True)
        root.configure(bg="black")
        root.overrideredirect(True)
        lbl = tk.Label(
            root, text="error: нельзя сюда",
            fg="red", bg="black",
            font=("Consolas", 48, "bold"),
            justify="center"
        )
        lbl.pack(expand=True, fill="both")
        root.after(10000, root.destroy)
        root.mainloop()
    except Exception:
        try:
            ctypes.windll.user32.MessageBoxW(0, "error: нельзя сюда", "error", 0x10)
        except Exception:
            pass


def block_recovery():
    """блокирует вход в Recovery через bcdedit"""
    try:
        subprocess.run(
            "bcdedit /set {default} recoveryenabled No",
            shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        subprocess.run(
            "bcdedit /set {default} bootstatuspolicy ignoreallfailures",
            shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except Exception:
        pass


def check_and_block():
    """вызывать при старте: если safe mode / recovery — показать error и выйти"""
    if is_safe_mode():
        show_error()
        os._exit(0)
