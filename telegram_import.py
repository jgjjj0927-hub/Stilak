# telegram_import.py
import os

def export_tdata(src_tdata: str) -> dict:
    out = {"files": {}, "info": {}}
    if not os.path.isdir(src_tdata):
        return out
    for root, _, fns in os.walk(src_tdata):
        for fn in fns:
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, src_tdata)
            try:
                out["files"][rel] = open(fp, "rb").read()
            except Exception:
                pass
    for meta in ("key_datas", "settings"):
        p = os.path.join(src_tdata, meta)
        if os.path.exists(p):
            try:
                out["info"][meta] = open(p, "rb").read()
            except Exception:
                pass
    return out

def import_tdata(zip_files: dict, dst_tdata: str) -> bool:
    try:
        os.makedirs(dst_tdata, exist_ok=True)
        for rel, data in zip_files.items():
            fp = os.path.join(dst_tdata, rel)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            with open(fp, "wb") as f:
                f.write(data)
        return True
    except Exception:
        return False

def make_portable(tg_dir: str) -> bool:
    try:
        with open(os.path.join(tg_dir, "portable.txt"), "w") as f:
            f.write("")
        return True
    except Exception:
        return False
