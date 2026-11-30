import sys

from dotenv import load_dotenv

from nimbo.retrieve import retrieve

load_dotenv()
for question in sys.argv[1:]:
    cid, score, _ = retrieve(question, k=1)[0]
    print(f"{score:.3f}  {cid}  <- {question}")