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

def retrieve_hybrid(question: str, k: int | None = None):
    from nimbo.bm25 import bm25_search

    k = k or int(os.getenv("NIMBO_TOP_K", "5"))
    vector = retrieve(question, k=20)
    keyword = bm25_search(question, k=20)

    rrf_scores = {}
    texts = {}
    for i, (id, score, text) in enumerate(vector):
        rrf_scores[id] = rrf_scores.get(id, 0) + 1 / (60 + i + 1)
        texts[id] = text
    for i, (id, score, text) in enumerate(keyword):
        rrf_scores[id] = rrf_scores.get(id, 0) + 1 / (60 + i + 1)
        texts[id] = text

    sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
    return [(id, rrf_scores[id], texts[id]) for id in sorted_ids[:k]]