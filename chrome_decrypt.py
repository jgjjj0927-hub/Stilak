# chrome_decrypt.py
import os, json, base64, ctypes, ctypes.wintypes, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

class ChromeDecryptor:
    """
    Chrome 127+ / 157+: ключ лежит в Local State -> os_crypt.encrypted_key
    (DPAPI). Сам ключ AES-256-GCM. v10 = AES-GCM, v20 = AES-GCM (новый).
    Старые версии — AES-CBC с key = PBKDF2('peanuts', 'saltysalt', 1, 16).
    """

    def __init__(self, local_state_path: str):
        self.local_state = local_state_path
        self.key = self._get_key()

    def _dpapi_decrypt(self, data: bytes) -> bytes:
        class DATA_BLOB(ctypes.Structure):
            _fields_ = [("cbData", ctypes.wintypes.DWORD),
                        ("pbData", ctypes.POINTER(ctypes.c_char))]
        blob_in = DATA_BLOB(len(data), ctypes.cast(data, ctypes.POINTER(ctypes.c_char)))
        blob_out = DATA_BLOB()
        if not ctypes.windll.crypt32.CryptUnprotectData(
            ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)
        ):
            return b""
        result = ctypes.string_at(blob_out.pbData, blob_out.cbData)
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)
        return result

    def _get_key(self) -> bytes:
        try:
            with open(self.local_state, "r", encoding="utf-8") as f:
                st = json.load(f)
            enc = st["os_crypt"]["encrypted_key"]
            raw = base64.b64decode(enc)
            if raw[:5] == b"DPAPI":
                raw = raw[5:]
            return self._dpapi_decrypt(raw)
        except Exception:
            return b""

    def decrypt(self, blob: bytes) -> bytes:
        try:
            if not blob:
                return b""
            if blob[:3] in (b"v10", b"v20"):
                nonce = blob[3:15]
                ct = blob[15:]
                return AESGCM(self.key).decrypt(nonce, ct, None)
            # старый CBC
            iv = b" " * 16
            key = hashlib.pbkdf2_hmac("sha1", b"peanuts", b"saltysalt", 1, 16)
            dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
            pt = dec.update(blob) + dec.finalize()
            pad = pt[-1]
            return pt[:-pad] if pad <= 16 else pt
        except Exception:
            return b""

    def decrypt_str(self, blob: bytes) -> str:
        try:
            return self.decrypt(blob).decode("utf-8", errors="ignore")
        except Exception:
            return ""
