import argparse
import sqlite3
from pathlib import Path

from .database import DEMO_DB, connect, table_names

MAX_ROWS_SHOWN = 20


def main():
    p = argparse.ArgumentParser(prog="ask-db", description="Ask a SQLite database a question in plain English.")
    p.add_argument("question", help='for example "Which customers never placed an order?"')
    p.add_argument("--db", default=str(DEMO_DB), help="path to a SQLite file (default: a small demo shop)")
    args = p.parse_args()

    if not Path(args.db).is_file():
        p.error(f"no such file: {args.db}")
    con = connect(args.db)
    try:
        table_names(con)
    except sqlite3.DatabaseError:
        p.error(f"not a SQLite database: {args.db}")

    from .model import TextToSQL   # slow import, so only after the arguments are checked
    a = TextToSQL().ask(con, args.question)
    print(f"\nSQL: {a.sql}\n")
    if a.error:
        raise SystemExit(f"The query failed: {a.error}")
    print(" | ".join(a.columns))
    for row in a.rows[:MAX_ROWS_SHOWN]:
        print(" | ".join(map(str, row)))
    if len(a.rows) > MAX_ROWS_SHOWN:
        print("... more rows not shown")
