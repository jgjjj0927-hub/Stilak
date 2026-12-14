# db_reader.py
import os, shutil, tempfile, sqlite3, time
from config import DB_COPY_RETRIES, DB_COPY_DELAY

def _copy_db(src: str):
    for _ in range(DB_COPY_RETRIES):
        try:
            fd, tmp = tempfile.mkstemp(suffix=".sqlite")
            os.close(fd)
            shutil.copy2(src, tmp)
            for ext in ("-wal", "-shm"):
                side = src + ext
                if os.path.exists(side):
                    try:
                        shutil.copy2(side, tmp + ext)
                    except Exception:
                        pass
            return tmp
        except Exception:
            time.sleep(DB_COPY_DELAY)
    return None

def read_table(db_path: str, query: str):
    tmp = _copy_db(db_path)
    if not tmp:
        return []
    rows = []
    try:
        con = sqlite3.connect(f"file:{tmp}?mode=ro", uri=True)
        cur = con.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        con.close()
    except Exception:
        pass
    finally:
        for f in (tmp, tmp + "-wal", tmp + "-shm"):
            try:
                if os.path.exists(f):
                    os.remove(f)
            except Exception:
                pass
    return rows

def db_exists(path: str) -> bool:
    return os.path.exists(path) and os.path.isfile(path)
