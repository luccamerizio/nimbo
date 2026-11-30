import argparse

from dotenv import load_dotenv

from nimbo.answer import answer
from nimbo.retrieve import retrieve


def main():
    load_dotenv()  # lê o .env para o ambiente
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    args = parser.parse_args()

    hits = retrieve(args.question)
    for cid, score, _ in hits:
        print(f"  {score:.3f}  {cid}")
    result = answer(args.question, hits)
    print(f"\n[{result['status']}] {result['answer']}")
    print("Fontes:", ", ".join(result["citations"]) or "nenhuma")


if __name__ == "__main__":
    main()