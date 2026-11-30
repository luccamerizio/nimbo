import sys

from dotenv import load_dotenv

from nimbo.pipeline import run

load_dotenv()
for line in open(sys.argv[1], encoding="utf-8"):
    question = line.strip()
    if not question:
        continue
    r = run(question)
    print(f"{r['status']:<17} camada={str(r.get('layer')):<9} top1={r['top1']:.3f}  {question}")