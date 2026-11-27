# Troubleshooting: Widget de Chat

## Widget não aparece no site
Confirme que o script do Nimbo está antes do fechamento da tag body e que o ID do workspace está correto.

## Bloqueio por política de segurança
Se o site usa Content-Security-Policy, libere os domínios widget.nimbo.example e api.nimbo.example nas diretivas script-src e connect-src.

## Widget aparece mas não envia mensagens
Verifique se o domínio do site está na lista de domínios permitidos em Canais > Chat > Domínios.

## Conflito com outros scripts
Teste desativando outros widgets de chat. Dois widgets na mesma página podem disputar o mesmo elemento.

## Console do navegador
Abra as ferramentas de desenvolvedor e procure erros com prefixo "nimbo". Anexe-os ao chamado para acelerar a análise.
