import re
import unicodedata
from functools import lru_cache

from rank_bm25 import BM25Okapi

from nimbo.retrieve import load_index

STOPWORDS = set("""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela
para com sem e ou que se ao aos é ser foi como mais menos meu minha seu sua isso este esta
esse essa qual quais quanto quantos quando onde há tem ter não sim já eu você vocês nós""".split())


def tokenize(text: str) -> list[str]:
    text = text.lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    words = re.findall(r"[a-z0-9]+", text)
    return [w for w in words if w not in STOPWORDS]
    ...


@lru_cache(maxsize=1)
def _index():
    chunks, _ = load_index()
    return chunks, BM25Okapi([tokenize(c["text"]) for c in chunks])


def bm25_search(question: str, k: int = 20):
    chunks, bm25 = _index()
    scores = bm25.get_scores(tokenize(question))
    top = scores.argsort()[::-1][:k]
    return [(chunks[i]["id"], float(scores[i]), chunks[i]["text"]) for i in top]