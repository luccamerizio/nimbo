import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

SYSTEM = "Você avalia respostas de um assistente de suporte contra uma resposta esperada. Seja estrito e literal."

RUBRIC = """<pergunta>{question}</pergunta>
<resposta_esperada>{expected}</resposta_esperada>
<resposta_do_assistente>{answer}</resposta_do_assistente>

correct = true somente se a resposta do assistente contém o fato da resposta esperada (pode ser com outras palavras) e não afirma nada que o contradiga.
Resposta que omite o fato, ou que acrescenta um valor diferente, é false.
reason: uma frase dizendo o porquê."""


class Verdict(BaseModel):
    correct: bool
    reason: str


def judge(client, model, row) -> dict:
    rubric = RUBRIC.format(
        question=row["question"],
        expected=row["expected_answer"],
        answer=row["answer"] or "",
    )
    response = client.messages.parse(
        model=model,
        max_tokens=300,
        system=SYSTEM,
        messages=[{"role": "user", "content": rubric}],
        output_format=Verdict,
    )
    v = response.parsed_output
    return {"correct": v.correct, "reason": v.reason}


def main():
    client = Anthropic()
    model = os.getenv("NIMBO_JUDGE_MODEL", os.getenv("NIMBO_MODEL"))
    for config in ("vector", "hybrid"):
        path = Path(f"results/runs/latest_{config}.jsonl")
        if not path.exists():
            print(f"pulando {config}: {path} não existe")
            continue
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            answerable = row["type"] in ("factual", "multi_doc", "paraphrase")
            if answerable and row["status"] == "answered":
                row["judge"] = judge(client, model, row)
            else:
                row["judge"] = None
        out = path.with_name(f"latest_{config}_judged.jsonl")
        out.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")


if __name__ == "__main__":
    main()