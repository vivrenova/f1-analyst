import json
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


def main() -> None:
    load_dotenv()
    project_root = Path(__file__).resolve().parent.parent
    gold_path = project_root / "evals" / "gold.jsonl"
    engine = create_engine(os.environ["DATABASE_URL"])

    updated_lines: list[str] = []

    with engine.connect() as conn, gold_path.open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            record = json.loads(stripped)
            rows = conn.execute(text(record["sql"])).all()
            record["answer"] = [list(row) for row in rows]
            print(f"{record['id']}: {record['answer']}")
            updated_lines.append(json.dumps(record, ensure_ascii=False, default=float))

    gold_path.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")
    print(f"Updated {len(updated_lines)} records in {gold_path}")


if __name__ == "__main__":
    main()