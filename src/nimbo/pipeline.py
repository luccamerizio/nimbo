import os
import time
from datetime import datetime, timezone

from nimbo.answer import answer, log_call
from nimbo.retrieve import retrieve, retrieve_hybrid


def run(question: str, config: str = "vector") -> dict:
    tau = float(os.getenv("NIMBO_TAU", "0.845"))
    vector_hits = retrieve(question)
    top1 = vector_hits[0][1] if vector_hits else 0.0
    hits = retrieve_hybrid(question) if config == "hybrid" else vector_hits

    if top1 < tau:
        log_call(
            model=None,
            question=question,
            retrieved=[cid for cid, _, _ in hits],
            status="unknown",
            layer="threshold",
            top1=top1,
            input_tokens=0,
            output_tokens=0,
            ms=0,
        )
        return {
            "status": "unknown",
            "answer": "",
            "citations": [],
            "layer": "threshold",
            "top1": top1,
            "hits": hits
        }

    result = answer(question, hits)
    if result["status"] == "unknown":
        result["layer"] = "prompt"
    else:
        result["layer"] = None
    result["top1"] = top1
    result["hits"] = hits
    return result