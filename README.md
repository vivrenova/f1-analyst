# f1-analyst

Ask questions about Formula 1 history in plain language — the app writes SQL, runs it on an F1 database and answers.

**Status:** F1 data loads into PostgreSQL and `evals/gold.jsonl` contains gold v0 (10 question → SQL → answer pairs); the LLM layer is not implemented yet.

## Data

Source: [Formula 1 World Championship](https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020) dataset on Kaggle (compiled from the Ergast API), covering seasons 1950–2024.

1. Download the dataset (needs a free Kaggle account).
2. Unzip all 14 CSV files into `data/raw/`.

`data/` is not tracked in git.

## Setup

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create a PostgreSQL database named `f1`.
3. Create a `.env` file with `DATABASE_URL`:
   ```env
   DATABASE_URL=postgresql+psycopg://postgres:<password>@localhost:5432/f1
   ```
4. Load the dataset into PostgreSQL:
   ```bash
   python scripts/load_data.py
   ```

## Evals

To recompute the expected answers in `evals/gold.jsonl` against the database:

```bash
python scripts/fill_gold.py
```