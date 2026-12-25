"""Read a SQLite database safely: describe its tables and run generated SQL."""
import sqlite3
import time
from pathlib import Path

DEMO_DB = Path(__file__).parent / "demo" / "shop.db"
MAX_ROWS = 1000

# Generated SQL may only read. Everything else (writes, ATTACH, PRAGMA) is refused by SQLite.
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def connect(path):
    con = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
    con.text_factory = lambda b: b.decode(errors="ignore")
    con.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    return con


def table_names(con):
    rows = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    return [name for (name,) in rows]


def describe_db(con, n_rows):
    """Every CREATE TABLE statement plus a few real rows, in the same format as in training."""
    parts = []
    for name in table_names(con):
        (sql,) = con.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
        parts.append(sql.strip())
        if n_rows > 0:
            quoted = name.replace('"', '""')
            cur = con.execute(f'SELECT * FROM "{quoted}" LIMIT {n_rows}')
            header = "\t".join(c[0] for c in cur.description)
            rows = "\n".join("\t".join(map(str, r)) for r in cur.fetchall())
            parts.append(f"/* {n_rows} example rows from {name}:\n{header}\n{rows}\n*/")
    return "\n".join(parts)


def run(con, sql, timeout=5.0):
    """Returns (columns, rows, error). Stops slow queries and reads at most MAX_ROWS rows."""
    start = time.time()
    con.set_progress_handler(lambda: int(time.time() - start > timeout), 10000)
    try:
        cur = con.execute(sql)
        return [c[0] for c in cur.description or []], cur.fetchmany(MAX_ROWS), None
    except (sqlite3.Error, sqlite3.Warning) as e:
        return [], [], str(e)
    finally:
        con.set_progress_handler(None, 0)
