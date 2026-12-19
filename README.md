# f1-analyst

Ask questions about Formula 1 history in plain language — the app writes SQL, runs it on an F1 database and answers.

**Status:** gold evals updated (Q2, Q7, Q8), ready for eval run.

## Data

Source: Formula 1 World Championship dataset on Kaggle (compiled from the Ergast API); verify exact season range in `races` (1950–2020 in current metadata; check your DB before locking).

1. Download the dataset (needs a free Kaggle account).
2. Unzip all 14 CSV files into `data/raw/`.

`data/` is not tracked in git.

## Setup

1. Create `.env` with `DATABASE_URL`.
2. Run `python scripts/load_data.py`.
3. Run `python scripts/fill_gold.py`.