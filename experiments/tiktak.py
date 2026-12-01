import tiktoken
from pathlib import Path

enc = tiktoken.get_encoding("o200k_base")

def show(text):
    ids = enc.encode(text)
    print(f"Текст: {text}")
    print(f"Кількість токенів: {len(ids)}")
    print(f"Шматки токенів: {[enc.decode([i]) for i in ids]}")
    print()

show("Raikkonen")
show("Räikkönen")
show("Who won the 2019 Italian Grand Prix at Monza?")
show("Який пілот мав найшвидший піт-стоп у Монці у 2023?")
show("841,1,1,1,1:58.363,118363")

file_path = Path(__file__).resolve().parents[1] / "data" / "raw" / "lap_times.csv"
total_tokens = 0
row_count = 0

with open(file_path, "r", encoding="utf-8") as f:
    for line in f:
        row_count += 1
        total_tokens += len(enc.encode(line))

print(f"Rows: {row_count-1}")
print(f"Tokens: {total_tokens}")