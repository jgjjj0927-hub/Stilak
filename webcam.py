# webcam.py
import cv2

def grab() -> bytes:
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return b""
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return b""
        ok, buf = cv2.imencode(".jpg", frame)
        return buf.tobytes() if ok else b""
    except Exception:
        return b""
