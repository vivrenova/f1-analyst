import os
import re
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

def get_engine():
    load_dotenv()
    database_url = os.environ["DATABASE_URL"]
    return create_engine(database_url)

# column name to snake_case, for example: fastestLapTime → fastest_lap_time
def to_snake_case(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()

# .csv reading and data normalization
def load_csv_files(raw_dir: Path) -> dict[str, pd.DataFrame]:
    datasets: dict[str, pd.DataFrame] = {}

    for csv_path in sorted(raw_dir.glob("*.csv")):
        table_name = csv_path.stem                      # file names without .csv
        df = pd.read_csv(csv_path, na_values=["\\N"])   # read file to make \N become a NaN/NULL
        df.columns = [to_snake_case(col) for col in df.columns]
        datasets[table_name] = df
    return datasets


# loading in a single transaction and row reconciliation
def upload_and_verify(engine, datasets: dict[str, pd.DataFrame]) -> list[tuple]:
    report: list[tuple] = []

    with engine.begin() as conn:
        for table_name, df in datasets.items():
            csv_rows = len(df)
            df.to_sql(table_name, con=conn, if_exists="replace", index=False)
            # for each table, we open it so that when it is restarted, the table is overwritten with a clean copy without any data loss.
            db_rows = conn.execute(text(f'SELECT count(*) FROM "{table_name}"')).scalar_one()
            status = "OK" if csv_rows == db_rows else "ERROR"
            report.append((table_name, csv_rows, db_rows, status))
            # as part of this same transaction, we run a SELECT count(*) query for each table, compare the results with len(df), and generate a report

    return report

# entry point and formatting of the reconciliation table
def print_report(report: list[tuple]) -> None:
    header = f"{'table':<24} | {'rows in CSV':>12} | {'SELECT count(*) in DB':>20} | {'OK'}"
    print(header)
    print("-" * len(header))
    for table_name, csv_rows, db_rows, status in report:
        print(f"{table_name:<24} | {csv_rows:>12} | {db_rows:>20} | {status}")

def main() -> None:
    raw_dir = Path(__file__).resolve().parent.parent / "data" / "raw"
    engine = get_engine()
    datasets = load_csv_files(raw_dir)
    report = upload_and_verify(engine, datasets)
    print_report(report)


if __name__ == "__main__":
    main()