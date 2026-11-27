# Limites da API

## Requisições por minuto
Starter: 60 req/min. Pro: 300 req/min. Enterprise: 1.200 req/min, com possibilidade de aumento sob contrato.

## Cabeçalhos de controle
Cada resposta traz X-RateLimit-Limit, X-RateLimit-Remaining e X-RateLimit-Reset para você acompanhar seu consumo.

## Erro 429
Ao exceder o limite, a API responde com status 429 e o cabeçalho Retry-After indicando em quantos segundos tentar novamente.

## Boas práticas
Use webhooks no lugar de polling, agrupe operações em lote e implemente espera exponencial nas tentativas.

## Paginação
Listagens retornam no máximo 100 itens por página. Use o cursor next_cursor para percorrer resultados maiores.
