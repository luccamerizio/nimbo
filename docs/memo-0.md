# Memo 0: por que o Nimbo diz "não sei"

## 1. Por que um modelo de linguagem inventa resposta

No RAG, o retrieval traz o trecho mais parecido, não necessariamente o que responde. Exemplo: "Como importar tickets do Service Cloud?" recuperou chunks de Salesforce com score 0,874, acima do limiar (0,845). O corpus não cobre o Service Cloud. Só a regra do prompt fez o agente responder `unknown`.

O caso inverso também acontece: a pergunta tem resposta no corpus, mas o retrieval traz só parte dos chunks necessários. Aí o modelo ou se abstém (falso "não sei") ou responde com evidência incompleta, e erra.

## 2. As três defesas do Nimbo

| Defesa | Onde vive | O que pega | O que não pega |
|---|---|---|---|
| Limiar τ no score | código, antes do LLM | pergunta fora do tema, custo zero. Ex.: "qual a cotação do dólar hoje?" (top-1 0,843) | near-miss: o score fica alto porque o tema é o mesmo. Ex.: "Qual o valor do plano Unlimited?" (0,859) |
| Regra + `status: unknown` | prompt + saída estruturada | near-miss em que o documento claramente não cobre (4 de 4). Evidência incompleta em metade dos casos (3 de 6 no vector) | evidência incompleta na outra metade: o modelo responde com os chunks que tem e erra (3 de 6 no vector, 4 de 6 no hybrid) |
| Guarda de citação | código, depois do LLM | id inventado ou alterado. Ex.: no caso adv03 (`eval/adversarial_citation.py`), o modelo citou `[integracao-salesforce]` em vez de `[integracao-salesforce#frequencia]` e a guarda marcou `citation_invalid` | citação válida com afirmação errada. Quem pega é o judge |

## 3. O que os números mostram

22 perguntas respondíveis e 8 sem resposta, última rodada:

| Métrica | vector | hybrid |
|---|---|---|
| recall@5 | 0,64 | 0,57 |
| acerto (judge) | 16/22 | 16/22 |
| "não sei" correto | 8/8 | 8/8 |
| falso "não sei" | 3/22 | 2/22 |
| resposta errada com confiança | 3/22 | 4/22 |
| perguntas sem todos os chunks no top-5 | 6/22 | 6/22 |
| citação válida | 100% | 100% |
| custo total (US$) | 0,0061 | 0,0065 |
| p50 / p95 (ms) | 1.492 / 3.889 | 1.656 / 4.090 |

- **Todos os erros vêm do retrieval.** Nas duas configs, as 6 perguntas que falharam (falso "não sei" + resposta errada) tinham 1 ou 2 chunks esperados fora do top-5. Nenhum erro aconteceu com a evidência completa.
- **O recall@5 não explica o acerto.** O vector recupera mais chunks na média, mas deixa o mesmo número de perguntas incompletas (6). Por isso o acerto empata.
- **Com evidência incompleta, o modelo erra em metade dos casos.** Das 6 perguntas incompletas, o vector se absteve em 3 e respondeu errado em 3. O hybrid se absteve em 2 e respondeu errado em 4.
- **O limiar barrou 4 das 8 perguntas sem resposta, sem custo de API.** As outras 4 são near-miss (top-1 de 0,859 a 0,874, todas acima de τ) e caíram na regra do prompt.
- **A diferença entre as configs é ruído.** Em outras três execuções com o mesmo retrieval, o hybrid deu falso "não sei" de 5, 3 e 4 em 22, e acerto de 16, 16 e 15. O vector deu 3 a 4 falsos "não sei" e 15 a 16 acertos. A oscilação de uma rodada para outra (até 2 casos) é maior que a diferença entre as configs.
- **O judge concorda com os meus rótulos em 8 de 10 casos.**
- **A guarda de citação não pegou nenhum caso no golden set.** No teste adversarial, o modelo forjou um id em 1 de 5 casos, e a guarda pegou esse caso.

## 4. O risco que sobra

- **Evidência incompleta vira resposta errada.** 6 de 22 perguntas (27%) ficam sem algum chunk necessário, e em metade delas o modelo responde mesmo assim. Em produção, isso significa uma resposta errada com citação válida, que o atendente tende a repassar sem conferir. É o risco mais grave do sistema hoje.
- **Near-miss depende só do prompt.** As 4 near-miss passaram o limiar (0,859 a 0,874). A mais alta supera a pergunta em escopo de menor score (0,869): as distribuições se sobrepõem e nenhum τ separa as duas.
- **τ calibrado com 8 perguntas e margens mínimas.** O q05 passou com 0,846 (0,001 acima de τ) e a pergunta do dólar foi barrada com 0,843 (0,002 abaixo). Se a base crescer ou o embedding mudar, a distribuição de scores muda. Os scores tendem a subir, o limiar barra menos e o "não sei" cai, então monitorar só a alta do "não sei" não detecta o cenário perigoso.
- **Judge e gerador da mesma família.** O Sonnet 5.5 avalia o Haiku 5.5, e a concordância com os meus rótulos (8/10) foi medida em só 10 casos.
- **Golden set pequeno.** Cada caso vale 4,5 pontos percentuais de acerto (1/22).

O que eu faria, em ordem:

1. Medir a cobertura completa com top-5 e top-10. Se o top-10 fechar as 6 perguntas incompletas, resolvo o risco principal sem rerank.
2. Se não fechar, testar um rerank e medir o ganho de cobertura contra o custo e a latência adicionais.
3. Monitorar em produção a distribuição do score top-1 e a taxa de "não sei" nas duas direções.
4. Ampliar o golden set, calibrar o judge com cerca de 20 respostas rotuladas à mão e adicionar um judge de outra família.

## 5. Decisão

Vector em produção. As duas configs empatam no que importa: mesmo acerto (16/22) e as mesmas 6 perguntas com evidência incompleta. O vector é a opção mais simples (um índice só), e o hybrid errou com confiança em 1 caso a mais na última rodada, diferença que está dentro do ruído. Custo e latência são marginais e não pesam na decisão.

O gargalo não é a escolha entre vector e hybrid, é a cobertura do retrieval. O próximo passo é o item 1 acima.

Mudo para hybrid se, num golden set maior (alvo: 100 perguntas), ele superar o vector em pelo menos 3 casos de acerto pelo judge em 3 rodadas seguidas.