"""Build docs/answers.js for the demo page from saved test predictions.

Needs the notebook's outputs: predictions/ (from text2sql_results.zip) and spider_data/.
    python scripts/build_demo_data.py predictions spider_data
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

PICKED = [337, 547, 1391, 1995, 33, 249, 829, 1743]   # row numbers in the test set
OUT = Path(__file__).parent.parent / "docs" / "answers.js"
predictions, spider = map(Path, sys.argv[1:3])


def read(name):
    with open(predictions / name, newline="") as f:
        return list(csv.DictReader(f))


def execute(db_id, sql):
    con = sqlite3.connect(spider / "test_database" / db_id / f"{db_id}.sqlite")
    con.text_factory = lambda b: b.decode(errors="ignore")
    try:
        cur = con.execute(sql)
        rows = [list(r) for r in cur.fetchall()]
        return {"columns": [c[0] for c in cur.description], "rows": rows[:6], "total": len(rows)}
    except sqlite3.Error as e:
        return {"error": str(e)}


base, tuned = read("test_base_B.csv"), read("test_final.csv")
answers = []
for i in PICKED:
    b, t = base[i], tuned[i]
    assert b["question"] == t["question"]
    answers.append({"question": t["question"].strip(), "db": t["db_id"], "gold": execute(t["db_id"], t["query"]),
                    "base": {"sql": b["pred"], "correct": b["correct"] == "True", **execute(b["db_id"], b["pred"])},
                    "tuned": {"sql": t["pred"], "correct": t["correct"] == "True", **execute(t["db_id"], t["pred"])}})

both = [(b["correct"] == "True", t["correct"] == "True") for b, t in zip(base, tuned)]
totals = {"questions": len(both), "both": both.count((True, True)), "onlyTuned": both.count((False, True)),
          "onlyBase": both.count((True, False)), "neither": both.count((False, False))}
OUT.write_text(f"const TOTALS = {json.dumps(totals)};\nconst ANSWERS = {json.dumps(answers, indent=1, ensure_ascii=False)};\n")
print(totals)
