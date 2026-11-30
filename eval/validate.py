import json
import sys
from collections import Counter
from pathlib import Path

GOLDEN = Path("eval/golden_v1.jsonl")
TARGET = {"factual": 12, "multi_doc": 6, "paraphrase": 4, "out_of_scope": 4, "near_miss": 4}
UNANSWERABLE = {"out_of_scope", "near_miss"}
FIELDS = ("id", "question", "type", "expected_answer", "expected_chunk_ids")

valid_ids = {c["id"] for c in json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))}
errors, seen, count = [], set(), Counter()

for n, line in enumerate(GOLDEN.read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    try:
        q = json.loads(line)
    except json.JSONDecodeError as e:
        errors.append(f"linha {n}: JSON inválido ({e})")
        continue
    for field in FIELDS:
        if field not in q:
            errors.append(f"linha {n}: falta o campo {field}")
    if q.get("id") in seen:
        errors.append(f"linha {n}: id repetido {q.get('id')}")
    seen.add(q.get("id"))
    count[q.get("type")] += 1
    ids = q.get("expected_chunk_ids", [])
    if q.get("type") in UNANSWERABLE and ids:
        errors.append(f"{q.get('id')}: sem resposta não pode ter chunk esperado")
    if q.get("type") not in UNANSWERABLE and not ids:
        errors.append(f"{q.get('id')}: respondível sem chunk esperado")
    for cid in ids:
        if cid not in valid_ids:
            errors.append(f"{q.get('id')}: chunk inexistente {cid}")

for t, expected in TARGET.items():
    if count[t] != expected:
        errors.append(f"tipo {t}: {count[t]} (esperado {expected})")

print("\n".join(errors) if errors else f"ok: {sum(count.values())} perguntas, {dict(count)}")
sys.exit(1 if errors else 0)