# snapshotter.py
import os, io, time, threading
from PIL import ImageGrab

SHOT_DIR = os.path.join(os.environ.get("TEMP", "."), "shots")
INTERVAL = 5
MAX_FILES = 500
MAX_SIZE = 1024 * 1024  # 1 MB

_running = False
_thread = None


def _save_jpg(img, path):
    """сохраняет jpg, жмёт качество пока не влезет в 1 МБ"""
    for q in (75, 65, 55, 45, 35, 25):
        buf = io.BytesIO()
        img.convert("RGB").save(buf, "JPEG", quality=q)
        data = buf.getvalue()
        if len(data) <= MAX_SIZE:
            with open(path, "wb") as f:
                f.write(data)
            return len(data)
    # если даже q=25 больше 1 МБ — ресайз
    w, h = img.size
    scale = 0.7
    while scale > 0.1:
        small = img.resize((int(w * scale), int(h * scale)))
        buf = io.BytesIO()
        small.convert("RGB").save(buf, "JPEG", quality=50)
        data = buf.getvalue()
        if len(data) <= MAX_SIZE:
            with open(path, "wb") as f:
                f.write(data)
            return len(data)
        scale -= 0.1
    return 0


def _loop():
    global _running
    os.makedirs(SHOT_DIR, exist_ok=True)
    while _running:
        try:
            img = ImageGrab.grab()
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(SHOT_DIR, f"shot_{ts}.jpg")
            _save_jpg(img, path)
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
            data = open(fp, "rb").read()
            if len(data) <= MAX_SIZE:
                out[fn] = data
        except Exception:
            pass
    return out
