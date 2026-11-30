import sqlite3

SQLITE_PATH = r"C:\sqlite\quanlydatsan.db"
def connect_sqlite():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn
