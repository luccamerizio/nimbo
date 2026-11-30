import json
import os
from pathlib import Path

import numpy as np

from nimbo.embed import embed_query

DATA_DIR = Path("data")


def load_index():
    chunks = json.loads((DATA_DIR / "chunks.json").read_text(encoding="utf-8"))
    matrix = np.load(DATA_DIR / "embeddings.npy")
    return chunks, matrix


def retrieve(question: str, k: int | None = None):
    k = k or int(os.getenv("NIMBO_TOP_K", "5"))
    chunks, matrix = load_index()
    q = embed_query(question)
    scores = matrix @ q
    top = np.argsort(scores)[::-1][:k]
    return [(chunks[i]["id"], float(scores[i]), chunks[i]["text"]) for i in top]