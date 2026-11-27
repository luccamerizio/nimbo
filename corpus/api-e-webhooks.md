# API e Webhooks

## Autenticação
A API REST usa tokens Bearer gerados em Configurações > Desenvolvedores. Tokens podem ser revogados a qualquer momento.

## Principais recursos
Tickets, contatos, usuários, etiquetas e mensagens. A documentação completa está em docs.nimbo.example/api.

## Webhooks
Configure URLs para receber eventos como ticket.criado, ticket.atualizado e mensagem.recebida. Cada evento chega em formato JSON.

## Segurança dos webhooks
Cada requisição traz o cabeçalho X-Nimbo-Signature, um HMAC SHA-256 do corpo. Valide-o com o segredo do webhook antes de processar.

## Tentativas e falhas
Se o seu endpoint não responder com status 2xx em 10 segundos, tentamos de novo até 5 vezes com intervalo crescente. Após isso o webhook é desativado e avisamos por e-mail.
