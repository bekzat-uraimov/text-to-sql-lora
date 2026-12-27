# text-to-sql-lora

Fine-tuning a small open model (Qwen2.5-Coder, 0.5B) to turn plain English questions into SQL.

On 40 databases it had never seen, correct answers went from 50.0% with prompting only to 60.3% (2,147 test questions from the Spider benchmark). An answer is correct only if its SQL returns the same rows as the human-written SQL.

| Setup | Correct | SQL that crashes |
|---|---|---|
| Original model, table structure only | 46.0% | 28.3% |
| Original model, plus 3 example rows per table | 50.0% | 24.8% |
| Fine-tuned, plus example rows and one retry | **60.3%** | **16.2%** |

![Test accuracy by SQL difficulty](results/accuracy_by_difficulty.png)

The training code and all experiments are in [the notebook](notebooks/text_to_sql_lora.ipynb). It runs on a free Colab T4 GPU in about 3 hours. All scores are in [results.json](results/results.json).

## Use

```bash
pip install git+https://github.com/bekzat-uraimov/text-to-sql-lora
ask-db "Which customers never placed an order?"
```

```text
SQL: SELECT customer_id FROM customers EXCEPT SELECT customer_id FROM orders

customer_id
4
```

This uses a small demo shop. For your own SQLite file, add `--db my.db`. The database is opened read-only, so the model can never change it. The first run downloads the original model (about 1 GB), and no GPU is needed.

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

## Credits

[Spider](https://yale-lily.github.io/spider) dataset (Yu et al., 2018, CC BY-SA 4.0). [Qwen2.5-Coder](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct) (Apache 2.0).
