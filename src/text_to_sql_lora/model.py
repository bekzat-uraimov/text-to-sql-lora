"""The fine-tuned model: question + database in, SQL + rows out."""
import re
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from .database import describe_db, run

MODEL_ID = "Qwen/Qwen2.5-Coder-0.5B-Instruct"
ADAPTER = Path(__file__).parent / "adapter"
SYSTEM = "You are a SQLite expert. Write one SQL query that answers the question. Reply with the SQL only."
MAX_PROMPT_TOKENS = 1536
MAX_SQL_TOKENS = 160


@dataclass
class Answer:
    sql: str
    columns: list
    rows: list
    error: str | None = None
    retried: bool = False   # True if the first SQL crashed and the second one ran


def clean_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)(?:```|$)", text, re.S | re.I)
    if m:
        text = m.group(1)
    return " ".join(text.split(";")[0].split())


class TextToSQL:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(MODEL_ID)
        base = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32)
        self.model = PeftModel.from_pretrained(base, str(ADAPTER)).to(self.device).eval()

    def _user_prompt(self, con, question):
        # Use fewer example rows if the prompt is too long, never cut the schema
        for n_rows in (3, 2, 1, 0):
            prompt = f"{describe_db(con, n_rows)}\n\n-- Question: {question}\n-- SQL:"
            if len(self.tok(prompt)["input_ids"]) <= MAX_PROMPT_TOKENS:
                break
        return prompt

    @torch.no_grad()
    def _generate(self, messages):
        text = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        enc = self.tok(text, return_tensors="pt", add_special_tokens=False).to(self.device)
        out = self.model.generate(**enc, max_new_tokens=MAX_SQL_TOKENS, do_sample=False,
                                  temperature=None, top_p=None, top_k=None)
        return clean_sql(self.tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True))

    def ask(self, con, question, fine_tuned=True):
        """Answer one question. fine_tuned=False turns the adapter off and uses the original model."""
        with nullcontext() if fine_tuned else self.model.disable_adapter():
            messages = [{"role": "system", "content": SYSTEM},
                        {"role": "user", "content": self._user_prompt(con, question)}]
            sql = self._generate(messages)
            columns, rows, error = run(con, sql)
            if error is None:
                return Answer(sql, columns, rows)

            # The SQL crashed: show the model the error and let it try once more
            messages += [{"role": "assistant", "content": sql},
                         {"role": "user", "content": f"That query failed with this SQLite error: {error}\n"
                                                     "Write a corrected query. Reply with the SQL only."}]
            second = self._generate(messages)
            columns, rows, second_error = run(con, second)
            if second_error is None:
                return Answer(second, columns, rows, retried=True)
            return Answer(sql, [], [], error)
