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

## Evidência manual do usuário

A fila também aceita confirmação manual documentada: `user_confirmed_destination=true` registra que o usuário confirmou o anúncio de destino; `user_confirmed_product` registra o produto informado/identificado; `reference_product_url` guarda uma URL de referência original quando fornecida; `notes` preserva o tipo e o conteúdo da evidência, inclusive captura de tela e taxa de ganhos exibida. Esses campos são copiados para o relatório para não perder evidências quando o resolvedor automático for bloqueado.

Estados conceituais separados:
- `LINK_AFILIADO_CONFIRMADO`: origem gerada pelo fluxo de afiliados, confirmada por evidência da plataforma ou declaração explícita do usuário; não equivale a comissão recebida.
- `DESTINO_CONFIRMADO_PELO_USUARIO`: anúncio confirmado pelo usuário por abertura/captura de tela.
- `TAXA_EXIBIDA`: percentual de ganhos visível na tela; registrar em `notes`, sem tratar como comissão creditada.
- `COMISSAO_RECEBIDA`: só registrar com evidência de lançamento/relatório de comissão efetivamente creditada.

## Limite fundamental

Um redirecionamento até um anúncio confirma o destino observado naquela execução, mas **não comprova que a atribuição de comissão pertence à conta do usuário**. Essa confirmação exige evidência do ambiente autenticado/painel de afiliados do Mercado Livre. O relatório sempre mantém essa distinção.

Links bloqueados ou sem ID não são classificados como inválidos automaticamente. Nenhum link é reescrito; cada URL original é preservada no relatório.

## Entrada inicial

A fila em `data/affiliate-links-inbox.csv` contém links enviados pelo usuário nesta conversa. O link reenviado `1s8fvX9` foi deduplicado. Produtos não confirmados permanecem sem associação presumida.
