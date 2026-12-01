import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from anthropic import Anthropic
from pydantic import BaseModel

SYSTEM_PROMPT = """Você é o assistente de suporte da Nimbo.
Regras:
1. Responda SOMENTE com base nos documentos dentro de <documents>.
2. Toda afirmação da resposta cita o id do documento entre colchetes, ex.: [planos-e-precos#plano-pro].
3. Se os documentos não respondem à pergunta, use status "unknown", answer vazio e citations vazia. Não complete lacunas com conhecimento próprio.

Exemplo de pergunta sem resposta nos documentos: se perguntarem o preço de um plano que não aparece em <documents>, a resposta é status "unknown". Não deduza a partir de outros planos, não estime e não use conhecimento próprio. Documento parecido não é documento que responde."""

CITATION_INVALID = "citation_invalid"

class NimboAnswer(BaseModel):
    status: Literal["answered", "unknown"]
    answer: str
    citations: list[str]


def format_documents(hits) -> str:
    docs = "\n".join(f'<document id="{cid}">\n{text}\n</document>' for cid, _, text in hits)
    return f"<documents>\n{docs}\n</documents>"

def answer(question: str, hits) -> dict:
    client = Anthropic()  # lê ANTHROPIC_API_KEY do ambiente
    model = os.getenv("NIMBO_MODEL", "claude-haiku-5-5")
    start = time.perf_counter()
    response = client.messages.parse(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"{format_documents(hits)}\n\nPergunta: {question}"}],
        output_format=NimboAnswer,
    )
    ms = round((time.perf_counter() - start) * 1000)
    result = response.parsed_output  # já é um NimboAnswer
    status = check_citations(result, hits)  # passo 8
    log_call(
        model=model,
        question=question,
        retrieved=[cid for cid, _, _ in hits],
        status=status,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        ms=ms,
    )
    return {"status": status, "answer": result.answer, "citations": result.citations, "input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens, "ms": ms}

def log_call(**entry):
    entry = {"ts": datetime.now(timezone.utc).isoformat(), **entry}
    Path("logs").mkdir(exist_ok=True)
    with open("logs/calls.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def check_citations(result: NimboAnswer, hits) -> str:
    if result.status == "unknown":
        return "unknown"
    if result.status == "answered" and not result.citations:
        return CITATION_INVALID
    valid_ids = {cid for cid, _, _ in hits}
    for cid in result.citations:
        if cid not in valid_ids:
            return CITATION_INVALID
    return "answered"