# screenshot.py
import io
from PIL import ImageGrab

def grab() -> bytes:
    try:
        img = ImageGrab.grab()
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return b""
