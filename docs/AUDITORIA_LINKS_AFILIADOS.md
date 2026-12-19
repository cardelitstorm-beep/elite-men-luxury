# MODAVO — auditoria de links afiliados

## Objetivo

Usar os links curtos originais recebidos do Mercado Livre como fonte de referência para identificar o destino real do anúncio e cruzá-lo com o ID MLB esperado, sem reconstruir URLs ou presumir correspondências.

## Execução

No GitHub, abrir **Actions → Auditar redirecionamentos de links afiliados MODAVO → Run workflow**. A execução testa os links de `data/affiliate-links-inbox.csv` e publica dois arquivos como artefato:

- `affiliate-link-audit.csv`
- `affiliate-link-audit.json`

## Estados possíveis

- `DESTINO_MLB_IDENTIFICADO`: o redirecionamento terminou em página com ID MLB identificável.
- `ID_MLB_DIVERGENTE`: o ID encontrado diverge do ID esperado fornecido na entrada.
- `PAGINA_ABERTA_MLB_NAO_IDENTIFICADO`: página abriu, mas não foi possível extrair ID MLB.
- `BLOQUEADO_PELA_ORIGEM`: origem respondeu com bloqueio HTTP, como 403 ou 429.
- `FALHA_DE_ACESSO`: timeout, DNS, TLS ou outra falha de rede.
- `RESPOSTA_HTTP_NAO_CONFIRMADA`: resposta fora dos casos confirmáveis.
- `URL_CURTA_INVALIDA`: entrada não segue o formato meli.la esperado.

## Limite fundamental

Um redirecionamento até um anúncio confirma o destino observado naquela execução, mas **não comprova que a atribuição de comissão pertence à conta do usuário**. Essa confirmação exige evidência do ambiente autenticado/painel de afiliados do Mercado Livre. O relatório sempre mantém essa distinção.

Links bloqueados ou sem ID não são classificados como inválidos automaticamente. Nenhum link é reescrito; cada URL original é preservada no relatório.

## Entrada inicial

A fila em `data/affiliate-links-inbox.csv` contém links enviados pelo usuário nesta conversa. O link reenviado `1s8fvX9` foi deduplicado. Produtos não confirmados permanecem sem associação presumida.
