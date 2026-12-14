# utils.py
import os, sys, hashlib, subprocess, ctypes, uuid, zipfile, io, time, json
from config import HWID_SALT

def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

def hwid() -> str:
    try:
        raw = (
            str(uuid.getnode())
            + os.environ.get("COMPUTERNAME", "")
            + os.environ.get("USERNAME", "")
            + HWID_SALT
        )
        return hashlib.sha256(raw.encode()).hexdigest()[:32]
    except Exception:
        return "unknown"

def hide_console():
    try:
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 0)
    except Exception:
        pass

def run_hidden(cmd, timeout=15):
    try:
        return subprocess.check_output(
            cmd, shell=True, timeout=timeout,
            creationflags=0x08000000, stderr=subprocess.DEVNULL
        )
    except Exception:
        return b""

def make_zip(files: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, data in files.items():
            if data:
                z.writestr(arc, data)
    return buf.getvalue()

def safe_name(s: str) -> str:
    bad = '<>:"/\\|?*'
    return "".join("_" if c in bad else c for c in s)[:80]

def now_ts() -> str:
    return time.strftime("%Y-%m-%d_%H-%M-%S")
