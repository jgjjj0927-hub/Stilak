# encryption.py
import os, hashlib, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from config import HWID_SALT

def _key() -> bytes:
    return hashlib.sha256(HWID_SALT.encode()).digest()

def encrypt(data: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(_key()).encrypt(nonce, data, None)

def decrypt(blob: bytes) -> bytes:
    if len(blob) < 12:
        return b""
    try:
        return AESGCM(_key()).decrypt(blob[:12], blob[12:], None)
    except Exception:
        return b""
