import json
from pydoc import text
import re
import unicodedata
from pathlib import Path

CORPUS_DIR = Path("corpus")
DATA_DIR = Path("data")
MAX_WORDS = 300  # ~400 tokens em português


def slugify(text: str) -> str:

    text = text.lower()
    text = unicodedata.normalize("NFKD", text)
    print(text)

    text = text.encode("ascii", "ignore").decode("utf-8")
    print(text)

    text = re.sub(r"[^a-z0-9]+", "-", text)
    print(text)

    return text.strip("-")


def split_long(text: str) -> list[str]:
    if len(text.split()) <= MAX_WORDS:
        return [text]

    parts = []      # lotes fechados
    current = []    # parágrafos do lote em montagem

    for paragraph in text.split("\n\n"):
        if not paragraph.strip():
            continue  # pula parágrafo vazio (duas linhas em branco seguidas)

        candidate = "\n\n".join(current + [paragraph])
        if current and len(candidate.split()) > MAX_WORDS:
            parts.append("\n\n".join(current))  # fecha o lote
            current = []                        # começa outro

        current.append(paragraph)

    if current:
        parts.append("\n\n".join(current))  # fecha o último lote

    return parts


def chunk_document(path: Path) -> list[dict]:
    doc = path.stem  # nome do arquivo sem .md
    chunks = []
    section, lines = "intro", []

    def flush():
        text = "\n".join(lines).strip()
        if not text:
            return
        for i, piece in enumerate(split_long(text)):
            suffix = f"-{i + 1}" if i > 0 else ""
            chunks.append({
                "id": f"{doc}#{slugify(section)}{suffix}",
                "doc": doc,
                "section": section,
                "text": piece,
            })

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            continue
        elif line.startswith("## "):
            flush()
            section = line[3:].strip()
            lines = []
        else:
            lines.append(line)
    flush()
    return chunks

def main():
    import numpy as np
    from nimbo.embed import embed_passages

    chunks = []
    for path in sorted(CORPUS_DIR.glob("*.md")):
        chunks.extend(chunk_document(path))

    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids)), "ids duplicados!"

    DATA_DIR.mkdir(exist_ok=True)
    (DATA_DIR / "chunks.json").write_text(
        json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    vectors = embed_passages([c["text"] for c in chunks])
    np.save(DATA_DIR / "embeddings.npy", vectors)
    print(f"{len(chunks)} chunks, matriz {vectors.shape}")


if __name__ == "__main__":
    main()