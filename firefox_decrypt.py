

# firefox_decrypt.py
import os, hashlib, base64, sqlite3
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

class FirefoxDecryptor:
    def __init__(self, profile_dir: str, master_pw: str = ""):
        self.profile = profile_dir
        self.master_pw = master_pw
        self.key = None
        self._init_key()

    def _read_meta(self):
        k4 = os.path.join(self.profile, "key4.db")
        if not os.path.exists(k4):
            return None
        try:
            con = sqlite3.connect(k4)
            cur = con.cursor()
            cur.execute("SELECT item1, item2 FROM meta WHERE id='password-check'")
            row = cur.fetchone()
            con.close()
            return row
        except Exception:
            return None

    def _init_key(self):
        meta = self._read_meta()
        if not meta:
            self.key = hashlib.pbkdf2_hmac("sha1", b"", b"saltysalt", 1, 32)
            return
        try:
            salt = meta[0]
            if isinstance(salt, str):
                salt = salt.encode()
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=10000,
            )
            self.key = kdf.derive(self.master_pw.encode())
        except Exception:
            self.key = hashlib.pbkdf2_hmac("sha1", b"", b"saltysalt", 1, 32)

    def decrypt(self, b64: bytes) -> str:
        try:
            if isinstance(b64, str):
                b64 = b64.encode()
            raw = base64.b64decode(b64)
            iv = raw[:16]
            ct = raw[16:]
            dec = Cipher(algorithms.AES(self.key), modes.CBC(iv)).decryptor()
            pt = dec.update(ct) + dec.finalize()
            pad = pt[-1]
            return pt[:-pad].decode("utf-8", errors="ignore")
        except Exception:
            return ""
