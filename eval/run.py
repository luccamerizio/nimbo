import argparse
import json
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from nimbo.pipeline import run

load_dotenv()
parser = argparse.ArgumentParser()
parser.add_argument("--config", choices=["vector", "hybrid"], required=True)
args = parser.parse_args()

golden = [json.loads(l) for l in Path("eval/golden_v1.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
rows = []
for q in golden:
    r = run(q["question"], config=args.config)
    rows.append({
        "id": q["id"], "type": q["type"], "question": q["question"],
        "expected_answer": q["expected_answer"], "expected_chunk_ids": q["expected_chunk_ids"],
        "retrieved": [cid for cid, _, _ in r["hits"]], "top1": r["top1"],
        "status": r["status"], "layer": r.get("layer"), "answer": r["answer"], "citations": r["citations"],
        "input_tokens": r.get("input_tokens", 0), "output_tokens": r.get("output_tokens", 0), "ms": r.get("ms", 0),
    })
    print(f"{q['id']} {r['status']}")

out = Path("results/runs")
out.mkdir(parents=True, exist_ok=True)
text = "\n".join(json.dumps(x, ensure_ascii=False) for x in rows)
(out / f"latest_{args.config}.jsonl").write_text(text, encoding="utf-8")
(out / f"{date.today()}_{args.config}.jsonl").write_text(text, encoding="utf-8")