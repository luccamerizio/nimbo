import argparse

from dotenv import load_dotenv

from nimbo.pipeline import run

def main():
    load_dotenv()  # lê o .env para o ambiente
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    args = parser.parse_args()


    result = run(args.question)
    print(result["hits"])
    print(f"[{result['status']}] camada={result.get('layer')}")
    print(f"\n[{result['status']}] {result['answer']}")
    print("Fontes:", ", ".join(result["citations"]) or "nenhuma")


if __name__ == "__main__":
    main()