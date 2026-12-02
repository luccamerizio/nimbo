# Nimbo: a support RAG that cites its sources and says "I don't know"

Minimal retrieval-augmented support assistant in plain Python + the Claude API, built to measure one thing: how often it answers correctly, and how often it correctly refuses.

## How it works

```mermaid
flowchart LR
  Q[question] --> R[retrieve top-5<br/>vector or hybrid BM25+RRF]
  R --> T{top-1 score >= tau?}
  T -- no --> U[unknown, no LLM call]
  T -- yes --> L[Claude, structured output<br/>answer + chunk ids]
  L --> G[citation guard<br/>ids must be in retrieved set]
  G --> A[answer / unknown / citation_invalid]
```

## Run it

```bash
pip install -r requirements.txt && pip install -e .
cp .env.example .env   # add your ANTHROPIC_API_KEY
make ingest && make ask Q="Em quanto tempo recebo o estorno do reembolso?"
```

## Evaluation

- Golden set: 30 hand-written questions (12 single-doc, 6 multi-doc, 4 paraphrases, 8 unanswerable), frozen before the first eval run.
- Metrics: recall@5, answer accuracy (LLM judge), correct "I don't know", false "I don't know", citation validity, cost, p50/p95 latency.
- Judge: binary rubric, agreement with my manual labels: 8/10.

## Results

(table from results/AAAA-MM-DD.md)

## Three failures, explained

| Question | Config | Cause | Evidence |
|---|---|---|---|
| q12 | both | retrieval | The expected chunk (`politica-de-reembolso#garantia-de-14-dias`) ranks 12th in vector and 1st in BM25, but is not in the top-5 of either config. The model answered from `cancelamento-e-renovacao#planos-anuais`, which mentions the 14 days out of context. |
| q11 | hybrid | retrieval | In vector the expected chunk ranks 2nd and the answer is correct. In BM25 it is not even in the top 20. RRF fusion pushes it out of the top-5 (recall 0/1) and the model answers "I don't know". Vector alone got it right. |
| q05 | both | golden set | The question asks about excess **storage**, but the expected chunk only gives a price per excess **ticket** (R$ 0.10). The chunk is in the top-5 and the model answered "I don't know", which is defensible. Fix the question to say "tickets" and log it in the CHANGELOG. |

None of the 6 per-config errors was a generation error: with the right chunk in the top-5, the model either answered correctly or refused.

## Limitations

- **Fictional corpus, ~25 documents.** The knowledge base is small and invented, so the documents are short, clean and rarely contradict each other. Real support content is longer, messier and goes stale, so retrieval will be harder than what these numbers show.
- **Golden set of 30 questions, written by the author.** One question is worth about 3 points, and run-to-run model variation (1-2 cases) is already comparable to the gap between configs. Because I wrote the questions after reading the chunks, they probably match how I read the corpus. q05 was a bug of exactly this kind.
- **The judge is from the same model family as the model being judged.** Haiku 5.5 generates the answers and Sonnet 5.5 judges them. It is a stronger model, but both are Claude models, so they may share biases and the judge may favor phrasing that looks like its own. Accuracy may be overstated, and the verdicts were not checked against a model from another vendor.
- **Evaluated in Portuguese only.** Questions, documents and the BM25 tokenizer (accent stripping and a Portuguese stopword list) are all in Portuguese, and so is the calibration of tau. The embedding model is multilingual, so other languages may work, but I did not test them, and the retrieval and "I don't know" behavior may not carry over. Ask questions in Portuguese.
- **τ was calibrated on a very small set.** The "I don't know" threshold (0.845) was chosen from 8 questions: the lowest in-scope score was 0.869 and the highest off-topic score was 0.844, so the margin is thin. It is also sensitive in practice: q05 passed the threshold with a score of 0.846. A few more questions could move τ, and it should be re-tuned whenever the embedding model or the corpus changes.
- **No reranking.** Results come straight from vector search (or vector + BM25 fusion). When the right chunk is ranked 12th, as in q12, it never reaches the model. A reranker is the most obvious next step.
- **The citation guard does not catch a wrong claim with a correct citation.** It checks that the cited chunk id is real and was retrieved, not that the chunk supports the sentence. An answer can state a wrong value and still cite the right chunk, and the guard will accept it. Only the judge can catch that, and only on the golden set.


## What I would do next

1. **Add a reranker on top of retrieval.** q12 fails because the right chunk is 12th in vector and 1st in BM25, so a cross-encoder rerank over the top-20 of both lists should pull it into the top-5. I would also drop BM25 results with score 0 before fusion, then re-run the same golden set and compare recall@5.
2. **Grow the golden set and have someone else write it.** With 30 questions, one question is about 3 points, and the run-to-run variation (1-2 cases) already hides small differences between configs. q05 was a golden-set bug that I only caught after reading the errors, which suggests the set is biased toward how I read the corpus. I would target 100+ questions written by a person who has not seen the chunks, and run each config 3 times to report a range instead of a single number.
3. **Use a judge from a different model family.** The judge is Sonnet 5.5 and the generator is Haiku 5.5, so both come from the same family and can share blind spots. I would add a judge from another vendor and check agreement on about 20 hand-labeled answers before trusting the accuracy numbers.