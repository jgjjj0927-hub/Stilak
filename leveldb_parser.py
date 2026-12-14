# leveldb_parser.py
import os, re

# простой парсер LevelDB: читает .ldb/.log, вытаскивает key/value
# без plyvel — чисто байтовый скан

def _read_file(p: str) -> bytes:
    try:
        return open(p, "rb").read()
    except Exception:
        return b""

def parse_leveldb(root: str) -> dict:
    out = {}
    if not os.path.isdir(root):
        return out
    for fn in os.listdir(root):
        fp = os.path.join(root, fn)
        if not os.path.isfile(fp):
            continue
        data = _read_file(fp)
        if not data:
            continue
        # ищем пары ключ-значение: LevelDB хранит как [klen][key][vlen][val]
        i = 0
        n = len(data)
        while i < n - 4:
            klen = int.from_bytes(data[i:i+4], "little")
            if 0 < klen < 256 and i + 4 + klen < n:
                key = data[i+4:i+4+klen]
                vpos = i + 4 + klen
                vlen = int.from_bytes(data[vpos:vpos+4], "little")
                if 0 < vlen < 65536 and vpos + 4 + vlen <= n:
                    val = data[vpos+4:vpos+4+vlen]
                    try:
                        ks = key.decode("utf-8", errors="ignore")
                        vs = val.decode("utf-8", errors="ignore")
                        if ks and vs:
                            out[ks] = vs
                    except Exception:
                        pass
                    i = vpos + 4 + vlen
                    continue
            i += 1
    return out

# извлечение потенциальных секретов из распарсенного
SECRET_KEYS = re.compile(
    r"(seed|mnemonic|private|key|vault|password|pass|secret|token|address|wallet)",
    re.I
)

def extract_secrets(parsed: dict) -> list:
    hits = []
    for k, v in parsed.items():
        if SECRET_KEYS.search(k):
            hits.append({"key": k, "value": v})
    return hits
