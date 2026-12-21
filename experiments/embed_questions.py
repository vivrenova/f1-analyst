from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
GOLD_PATH = Path("evals/gold.jsonl")
TOP_K_QUESTIONS = 10


def load_questions(path: Path, limit: int = TOP_K_QUESTIONS) -> list[dict]:
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
            if len(records) == limit:
                break
    if len(records) != limit:
        raise ValueError(f"Expected {limit} records, got {len(records)} from {path}")
    return records

def cos_similarity_numpy(embeddings: np.ndarray) -> np.ndarray:
    emb = embeddings.astype(np.float64, copy=False)
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    norms = np.where(norms == 0.0, 1.0, norms)
    normalized = emb / norms
    return normalized @ normalized.T

def main() -> None:
    records = load_questions(GOLD_PATH, TOP_K_QUESTIONS)
    questions = [r["question"] for r in records]
    ids = [r["id"] for r in records]

    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(
        questions,
        convert_to_numpy=True,
        normalize_embeddings=False,
        show_progress_bar=False,
    )

    assert embeddings.shape == (10, 384), f"Unexpected shape: {embeddings.shape}"

    sim_numpy = cos_similarity_numpy(embeddings)
    sim_model = model.similarity(embeddings, embeddings).cpu().numpy().astype(np.float64)

    max_diff = float(np.max(np.abs(sim_numpy - sim_model)))
    assert max_diff < 1e-5, f"Similarity diff too large: {max_diff}"
    print(f"Shape OK: {embeddings.shape} | max |sim_np - sim_model| = {max_diff:.2e}\n")

    sim_masked = sim_numpy.copy()
    np.fill_diagonal(sim_masked, -np.inf)

    nearest_idx = np.argmax(sim_masked, axis=1)
    for i, j in enumerate(nearest_idx):
        score = float(sim_masked[i, j])
        print(
            f"Q{ids[i]} -> closest Q{ids[j]} (cos={score:.3f}) | "
            f"{questions[i][:70]}  <-->  {questions[j][:70]}"
        )


if __name__ == "__main__":
    main()