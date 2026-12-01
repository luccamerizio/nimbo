"""Lê results/runs/latest_*_judged.jsonl, calcula as métricas e escreve results/AAAA-MM-DD_HHMM.md."""
import json
from datetime import datetime
from pathlib import Path

from metrics import (
    ANSWERABLE,
    citation_valid,
    cost_usd,
    false_unknown,
    latency_ms,
    recall_at_5,
    unknown_correct,
)

CONFIGS = ("vector", "hybrid")
RUNS = Path("results/runs")


def load(config):
    path = RUNS / f"latest_{config}_judged.jsonl"
    if not path.exists():
        return None
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def num(x, casas=2):
    """0.8234 -> '0,82'"""
    return f"{x:.{casas}f}".replace(".", ",")


def inteiro(x):
    """1200 -> '1.200'"""
    return f"{round(x):,}".replace(",", ".")


def judge_correct(rows):
    """(acertos, total): respondíveis em que o judge disse correct. Sem judge (ex.: 'unknown') conta como erro."""
    rs = [r for r in rows if r["type"] in ANSWERABLE]
    return sum(bool(r.get("judge") and r["judge"]["correct"]) for r in rs), len(rs)


def column(rows):
    if rows is None:
        return ["—"] * 7
    p50, p95 = latency_ms(rows)
    j, jn = judge_correct(rows)
    uc, un = unknown_correct(rows)
    fu, fn = false_unknown(rows)
    return [
        num(recall_at_5(rows)),
        f"{j}/{jn}",
        f"{uc}/{un}",
        f"{fu}/{fn}",
        f"{round(citation_valid(rows) * 100)}%",
        num(cost_usd(rows), 4),
        f"{inteiro(p50)} / {inteiro(p95)}",
    ]


def main():
    cols = {c: column(load(c)) for c in CONFIGS}
    labels = [
        "recall@5",
        "acerto (judge)",
        '"não sei" correto',
        'falso "não sei"',
        "citação válida",
        "custo total (US$)",
        "p50 / p95 (ms)",
    ]
    linhas = ["| Métrica | vector | hybrid |", "|---|---|---|"]
    for i, label in enumerate(labels):
        linhas.append(f"| {label} | {cols['vector'][i]} | {cols['hybrid'][i]} |")

    out = Path("results") / f"{datetime.now():%Y-%m-%d_%H%M}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"escrito: {out}")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
