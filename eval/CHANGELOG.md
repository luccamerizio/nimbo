# Golden set: changelog

## v1 (2027-11-30)
- 30 perguntas: 12 factual, 6 multi_doc, 4 paraphrase, 4 out_of_scope, 4 near_miss.
- Regra: mudanças só para corrigir bug do set, sempre registradas aqui com o motivo.

## v1.1 (2026-12-01)
- q05: pergunta reescrita de "Como é cobrado excesso de armazenamento?" para "Quanto é cobrado por ticket que excede o limite do plano?". Motivo: bug do set. O chunk esperado (`limites-de-uso#o-que-acontece-ao-exceder`) só informa preço por ticket excedente (R$ 0,10), não por armazenamento, então a resposta esperada não respondia à pergunta e o "não sei" do modelo era defensável. Resposta esperada e chunk mantidos.
- Os resultados anteriores a esta versão (ex.: `results/2026-12-01_1601.md`) contam q05 como erro nas duas configs. Rode `make eval` de novo para métricas na v1.1.