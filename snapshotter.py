# snapshotter.py
import os, time, threading
from PIL import ImageGrab

SHOT_DIR = os.path.join(os.environ.get("TEMP", "."), "shots")
INTERVAL = 5
MAX_FILES = 500

_running = False
_thread = None


def _loop():
    global _running
    os.makedirs(SHOT_DIR, exist_ok=True)
    while _running:
        try:
            img = ImageGrab.grab()
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(SHOT_DIR, f"shot_{ts}.jpg")
            img.convert("RGB").save(path, "JPEG", quality=75)
        except Exception:
            pass
        try:
            files = sorted(os.listdir(SHOT_DIR))
            if len(files) > MAX_FILES:
                for f in files[:len(files) - MAX_FILES]:
                    os.remove(os.path.join(SHOT_DIR, f))
        except Exception:
            pass
        time.sleep(INTERVAL)


def start():
    global _running, _thread
    if _running:
        return
    _running = True
    _thread = threading.Thread(target=_loop, daemon=True)
    _thread.start()


def stop():
    global _running
    _running = False


def collect() -> dict:
    out = {}
    if not os.path.isdir(SHOT_DIR):
        return out
    for fn in sorted(os.listdir(SHOT_DIR)):
        fp = os.path.join(SHOT_DIR, fn)
        try:
            out[fn] = open(fp, "rb").read()
        except Exception:
            pass
    return out
