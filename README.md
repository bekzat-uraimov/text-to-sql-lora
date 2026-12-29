# text-to-sql-lora

Ask a database a question in plain English and get the answer. I fine-tuned a small open model (0.5B parameters) to write SQL. On 40 databases it had never seen, correct answers went from **50.0% to 60.3%**, with about 46 minutes of training on a free GPU.

[![The original and the fine-tuned model answer the same questions](docs/demo.gif)](https://bekzat-uraimov.github.io/text-to-sql-lora/)

**[Try the demo in your browser](https://bekzat-uraimov.github.io/text-to-sql-lora/)**, no install needed. It replays real answers from the test set, including the ones my model got wrong.

## What I learned

**A wrong answer that looks right is worse than a crash.** Asked for the number of orders per client, the original model returned a clean table, but it had counted clients. Nobody would notice. In the final test, 348 answers crashed, but 505 ran fine and did not match the correct result. A real product needs a way to catch the second kind.

**Fine-tuning taught the model to connect tables.** On questions that need one JOIN, it went from 31.2% to 50.0%. On questions with no JOIN the gain was smaller, 66.5% to 74.2%.

**Showing real data is a cheap win.** Adding 3 example rows per table to the prompt gave +5.6 points on the dev set with no training. The model sees that the database says `usa` and not `United States`.

**Letting the model fix its own errors barely helped.** I expected more from this. Of 378 queries that crashed on the first try, the retry made 30 run and only 8 correct. When the model picks a wrong column, the error message is not enough.

**What I would do next:** first pick the right tables and columns, then write the SQL. About 80% of the remaining crashes are "no such column".

## Results

2,147 test questions from the Spider benchmark. An answer is correct only if its SQL returns the same rows as the human-written SQL.

| Setup | Correct | SQL that crashes |
|---|---|---|
| Original model, table structure only | 46.0% | 28.3% |
| Original model, plus 3 example rows per table | 50.0% | 24.8% |
| Fine-tuned, plus example rows and one retry | **60.3%** | **16.2%** |

Without the retry, the fine-tuned model gets 59.9%, so almost all of the gain comes from the training.

## Run it yourself

```bash
pip install git+https://github.com/bekzat-uraimov/text-to-sql-lora
ask-db "Which customers never placed an order?"
```

```text
SQL: SELECT customer_id FROM customers EXCEPT SELECT customer_id FROM orders

customer_id
4
```

This uses a small demo shop. For your own SQLite file, add `--db my.db`. The model can only read the database, never change it. The first run downloads the original model (about 1 GB), and no GPU is needed.

For a web page where you type questions and compare both models:

```bash
pip install "text-to-sql-lora[web] @ git+https://github.com/bekzat-uraimov/text-to-sql-lora"
ask-db --web
```

From Python:

```python
from text_to_sql_lora import DEMO_DB, TextToSQL, connect

answer = TextToSQL().ask(connect(DEMO_DB), "Which customers never placed an order?")
print(answer.sql, answer.rows)
```

## How I built it

- **Model:** Qwen2.5-Coder-0.5B-Instruct with LoRA (rank 8). It trains about 4.4M extra parameters on top of the original 494M, so the adapter is only 18 MB.
- **Data:** 8,651 questions on 146 databases. The training, dev and test databases are all different.
- **Fair test:** I made every choice on the dev set and ran the test set at the end.

The full code and experiments are in [the notebook](notebooks/text_to_sql_lora.ipynb), and all scores are in [results.json](results/results.json).

## Limitations

- It is still wrong on about 4 of 10 questions, so check the SQL before you trust the answer.
- Questions with two or more JOINs are hard: 22.3% correct with two.
- I trained once, with one random seed, and used my own checker instead of the official Spider one. The numbers are only roughly comparable with published results.
- An earlier course version of this project used the same test set, so it was not completely new to me.
- About 3 points of the "wrong" answers have the right data with columns in a different order.

## Credits

[Spider](https://yale-lily.github.io/spider) dataset (Yu et al., 2018, CC BY-SA 4.0). [Qwen2.5-Coder](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct) (Apache 2.0).
