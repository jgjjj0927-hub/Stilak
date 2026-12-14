# recorder.py
import os, time, threading, wave
import pyaudio

REC_DIR = os.path.join(os.environ.get("TEMP", "."), "rec")
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
MAX_SIZE = 1024 * 1024  # 1 MB на файл
MAX_FILES = 50

_running = False
_thread = None
_pa = None
_stream = None
_frames = []


def _open():
    global _pa, _stream
    _pa = pyaudio.PyAudio()
    _stream = _pa.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                       input=True, frames_per_buffer=CHUNK)


def _close():
    global _pa, _stream
    try:
        if _stream:
            _stream.stop_stream()
            _stream.close()
    except Exception:
        pass
    try:
        if _pa:
            _pa.terminate()
    except Exception:
        pass
    _stream = None
    _pa = None


def _flush():
    global _frames
    if not _frames:
        return
    ts = time.strftime("%Y%m%d_%H%M%S")
    path = os.path.join(REC_DIR, f"rec_{ts}.wav")
    try:
        with wave.open(path, "wb") as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(2)
            wf.setframerate(RATE)
            wf.writeframes(b"".join(_frames))
    except Exception:
        pass
    _frames = []
    try:
        files = sorted(os.listdir(REC_DIR))
        if len(files) > MAX_FILES:
            for f in files[:len(files) - MAX_FILES]:
                os.remove(os.path.join(REC_DIR, f))
    except Exception:
        pass


def _loop():
    global _frames
    os.makedirs(REC_DIR, exist_ok=True)
    try:
        _open()
    except Exception:
        return
    while _running:
        try:
            data = _stream.read(CHUNK, exception_on_overflow=False)
            _frames.append(data)
            # размер wav ≈ len(frames)*CHUNK*2 (16 bit) + 44 байт заголовок
            if len(_frames) * CHUNK * 2 + 44 >= MAX_SIZE:
                _flush()
        except Exception:
            time.sleep(0.5)
    _flush()
    _close()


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
    if not os.path.isdir(REC_DIR):
        return out
    for fn in sorted(os.listdir(REC_DIR)):
        fp = os.path.join(REC_DIR, fn)
        try:
            data = open(fp, "rb").read()
            if len(data) <= MAX_SIZE:
                out[fn] = data
        except Exception:
            pass
    return out
