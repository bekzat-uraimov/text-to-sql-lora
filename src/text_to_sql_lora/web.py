"""Web demo: the same question to the original model and the fine-tuned one, side by side."""
import sqlite3

import gradio as gr

from .database import DEMO_DB, connect, run, table_names
from .model import TextToSQL

EXAMPLES = [
    "Which customers never placed an order?",
    "Which customer placed the most orders?",
    "What is the total revenue from coffee products?",
    "What is the average price for each category?",
]


def show(answer):
    if answer.error:
        note = f"**The SQL crashed:** {answer.error}"
    elif not answer.rows:
        note = "The SQL ran, but returned **no rows**."
    else:
        n = len(answer.rows)
        note = f"Returned {n} row{'s' if n > 1 else ''}."
    if answer.retried:
        note += " (The first SQL crashed, this is the second try.)"
    table = gr.Dataframe(value=[list(r) for r in answer.rows[:50]], headers=answer.columns or [""],
                         visible=bool(answer.rows))
    return answer.sql, note, table


def build(model):
    def answer(question, db_file):
        if not question.strip():
            raise gr.Error("Write a question first.")
        con = connect(db_file or DEMO_DB)
        try:
            table_names(con)
        except sqlite3.DatabaseError:
            raise gr.Error("This file is not a SQLite database.")
        working = ("", "Writing SQL...", gr.Dataframe(visible=False))
        yield *working, *working
        base = show(model.ask(con, question, fine_tuned=False))
        yield *base, *working
        yield *base, *show(model.ask(con, question))

    with gr.Blocks(title="Ask your database") as app:
        gr.Markdown("# Ask your database\nA 0.5B model turns your question into SQL and runs it. "
                    "Compare the original model with the one I fine-tuned.")
        with gr.Row():
            question = gr.Textbox(label="Question", value=EXAMPLES[0], scale=5, elem_id="question")
            button = gr.Button("Ask", variant="primary", scale=1, elem_id="ask")
        gr.Examples(EXAMPLES, inputs=question)
        outputs = []
        with gr.Row(equal_height=False):
            for title in ("Original model", "Fine-tuned"):
                with gr.Column():
                    gr.Markdown(f"### {title}")
                    outputs += [gr.Code(label="SQL", language="sql", wrap_lines=True, lines=3, max_lines=8), gr.Markdown(),
                                gr.Dataframe(visible=False, show_label=False, interactive=False)]
        with gr.Accordion("The demo database", open=False):
            con = connect(DEMO_DB)
            for name in table_names(con):
                columns, rows, _ = run(con, f'SELECT * FROM "{name}"')
                gr.Dataframe([list(r) for r in rows], headers=columns, label=name, interactive=False)
        with gr.Accordion("Use your own SQLite file", open=False):
            db_file = gr.File(label="SQLite file", file_types=[".db", ".sqlite", ".sqlite3"], type="filepath")
        # One question at a time: both columns share one model
        gr.on([button.click, question.submit], answer, [question, db_file], outputs, concurrency_limit=1)
    return app


def launch(**kwargs):
    build(TextToSQL()).launch(theme=gr.themes.Soft(), **kwargs)
