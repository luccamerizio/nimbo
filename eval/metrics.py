"""Métricas determinísticas do eval: sem LLM, só contas sobre as linhas do run.

Cada linha é um dict lido de results/runs/*.jsonl, com campos como
type, status, expected_chunk_ids, retrieved, input_tokens, output_tokens, ms.
"""
import os

import numpy as np
from dotenv import load_dotenv

load_dotenv()

ANSWERABLE = {"factual", "multi_doc", "paraphrase"}
UNANSWERABLE = {"out_of_scope", "near_miss"}


def _answerable(rows):
    return [r for r in rows if r["type"] in ANSWERABLE]


def _unanswerable(rows):
    return [r for r in rows if r["type"] in UNANSWERABLE]


def recall_at_5(rows):
    """Média, sobre as respondíveis, da fração dos chunks esperados que aparece no top-5."""
    rs = _answerable(rows)
    if not rs:
        return 0.0
    vals = [
        len(set(r["expected_chunk_ids"]) & set(r["retrieved"][:5])) / len(r["expected_chunk_ids"])
        for r in rs
    ]
    return sum(vals) / len(vals)


def unknown_correct(rows):
    """(acertos, total): quantas sem resposta tiveram status == 'unknown'."""
    rs = _unanswerable(rows)
    return sum(r["status"] == "unknown" for r in rs), len(rs)


def false_unknown(rows):
    """(erros, total): quantas respondíveis tiveram status == 'unknown'."""
    rs = _answerable(rows)
    return sum(r["status"] == "unknown" for r in rs), len(rs)


def citation_valid(rows):
    """Fração, entre as linhas que não são 'unknown', que não é 'citation_invalid'."""
    rs = [r for r in rows if r["status"] != "unknown"]
    if not rs:
        return 0.0
    return sum(r["status"] != "citation_invalid" for r in rs) / len(rs)


def cost_usd(rows, price_in=None, price_out=None):
    """Custo total em US$. Preços são US$ por milhão de tokens (vêm do .env)."""
    price_in = float(os.environ["NIMBO_PRICE_IN"]) if price_in is None else price_in
    price_out = float(os.environ["NIMBO_PRICE_OUT"]) if price_out is None else price_out
    tin = sum(r["input_tokens"] for r in rows)
    tout = sum(r["output_tokens"] for r in rows)
    return (tin * price_in + tout * price_out) / 1_000_000


def latency_ms(rows):
    """(p50, p95) das linhas com ms > 0 (as que não chamaram o LLM têm ms = 0)."""
    ms = [r["ms"] for r in rows if r["ms"] > 0]
    if not ms:
        return 0.0, 0.0
    return float(np.percentile(ms, 50)), float(np.percentile(ms, 95))


if __name__ == "__main__":
    # 2 linhas inventadas, conta feita de cabeça:
    #   A espera [x, y], recuperou x no top-5      -> 1/2 = 0.5
    #   B espera [z],    recuperou z no top-5      -> 1/1 = 1.0
    #   média = (0.5 + 1.0) / 2 = 0.75
    fake = [
        {"type": "multi_doc", "expected_chunk_ids": ["x", "y"], "retrieved": ["x", "a", "b", "c", "d"]},
        {"type": "factual", "expected_chunk_ids": ["z"], "retrieved": ["a", "z", "b", "c", "d"]},
    ]
    assert recall_at_5(fake) == 0.75, recall_at_5(fake)
    print("ok: recall_at_5 =", recall_at_5(fake))
