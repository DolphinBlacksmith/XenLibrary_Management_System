import os
import re
import sys
import time
import pymssql

DB_SERVER = os.getenv("DB_SERVER", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "1433"))
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "YunusMssql123!")

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")


def wait_for_mssql(max_retries: int = 60, delay_seconds: int = 2):
    """MSSQL Server bağlantıya hazır olana kadar bekler."""
    for attempt in range(1, max_retries + 1):
        try:
            conn = pymssql.connect(
                server=DB_SERVER,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database="master",
                charset="UTF-8",
                autocommit=True,
                login_timeout=5,
            )
            print(f"[init_db] MSSQL bağlantısı başarılı ({DB_SERVER}:{DB_PORT}).", flush=True)
            return conn
        except Exception as exc:
            print(
                f"[init_db] MSSQL bekleniyor ({attempt}/{max_retries}): {exc}",
                flush=True,
            )
            time.sleep(delay_seconds)
    print("[init_db] MSSQL sunucusuna bağlanılamadı, çıkılıyor.", file=sys.stderr, flush=True)
    sys.exit(1)


def apply_schema(conn):
    """schema.sql dosyasını GO bloklarına bölerek idempotent şekilde uygular."""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        sql_text = f.read()

    batches = [b.strip() for b in re.split(r"(?im)^\s*GO\s*$", sql_text) if b.strip()]
    cursor = conn.cursor()
    for idx, batch in enumerate(batches, start=1):
        cursor.execute(batch)
        print(f"[init_db] SQL bloğu uygulandı ({idx}/{len(batches)}).", flush=True)
    cursor.close()


def main():
    conn = wait_for_mssql()
    try:
        apply_schema(conn)
        print("[init_db] XenLibrary veritabanı ve başlangıç verileri hazır.", flush=True)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
