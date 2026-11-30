from functools import lru_cache

MODEL_NAME = "intfloat/multilingual-e5-small"


@lru_cache(maxsize=1)  # carrega o modelo uma vez só (singleton)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def embed_passages(texts):
    return _model().encode([f"passage: {t}" for t in texts], normalize_embeddings=True)


def embed_query(question):
    return _model().encode(f"query: {question}", normalize_embeddings=True)