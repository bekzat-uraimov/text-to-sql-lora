import argparse
import sqlite3
from pathlib import Path

from .database import DEMO_DB, connect, table_names

MAX_ROWS_SHOWN = 20


def main():
    p = argparse.ArgumentParser(prog="ask-db", description="Ask a SQLite database a question in plain English.")
    p.add_argument("question", nargs="?", help='for example "Which customers never placed an order?"')
    p.add_argument("--db", default=str(DEMO_DB), help="path to a SQLite file (default: a small demo shop)")
    p.add_argument("--web", action="store_true", help="open the web demo instead")
    args = p.parse_args()

    if args.web:
        try:
            from .web import launch
        except ImportError:
            p.error('the web demo needs gradio: pip install "text-to-sql-lora[web] @ '
                    'git+https://github.com/bekzat-uraimov/text-to-sql-lora"')
        return launch(inbrowser=True)
    if not args.question:
        p.error("write a question, or use --web")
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
