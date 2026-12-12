# Levantamento de migração e consolidação — MODAVO

Data do levantamento: 12/12/2026
Branch principal: `main`
Branch de trabalho: `modavo-rebrand`

## Decisão de identidade
MODAVO é a única marca comercial ativa. Toda interface, texto público, documentação operacional e material novo deve usar MODAVO. Nomes anteriores só podem permanecer quando indispensáveis à proveniência histórica, auditoria ou identificação técnica de origem; nunca devem ser apresentados como marca atual.

## Alterações efetivamente aplicadas na branch main
- README principal atualizado para MODAVO e para a regra de comissão elegível a partir de 12%.
- Página `index.html` substituída pela versão de identidade MODAVO já revisada na branch `modavo-rebrand` (azul, azul-marinho e branco/off-white).
- Adicionado `catalogo-publico.json`, ausente da árvore principal.
- Adicionado `scripts/sincronizar_mercadolivre.py`, ausente da árvore principal.
- Workflow `.github/workflows/sincronizar-mercadolivre.yml` ajustado para fazer checkout da própria branch `main`, eliminando a dependência cruzada da branch `modavo-rebrand`.
- Adicionados `scripts/validar_links_afiliados.py` e `.github/workflows/validar-links-afiliados.yml` à branch principal, com checkout em `main`, para centralizar a auditoria dos links afiliados.
- Documentação ativa de auditoria, protocolo de liberação, Linha Negra, ficha técnica e plano executivo alinhada com a versão MODAVO da branch de trabalho.

## Situação do repositório e branches
- Repositório existente preservado: `cardelitstorm-beep/elite-men-luxury`.
- Branches identificadas: `main`, `modavo-rebrand` e outras branches históricas/de trabalho.
- A branch `modavo-rebrand` já contém documentação e arquivos com identidade MODAVO.
- O slug do repositório ainda contém o nome técnico antigo. Não foi renomeado: a conexão disponível permite ler e atualizar arquivos, mas não expõe uma operação segura de renomeação do repositório. Não criar outro repositório nem trocar URLs às cegas.
- O histórico de commits não será reescrito. Commits antigos são trilha de auditoria imutável; a identidade atual deve ser MODAVO nos arquivos ativos e commits futuros.

## Inventário e preservação
- O responsável informa uma base de 147 links de anúncios validados. Esse total é a referência operacional declarada.
- Os arquivos históricos do repositório apresentam recortes e contagens anteriores divergentes; não usar esses recortes para substituir o total informado nem declarar que a lista integral de 147 já foi reconciliada.
- `inventario.csv`, `auditoria.csv`, `metricas.csv`, `vendedores.csv` e os CSVs auxiliares de catálogo não foram alterados nesta etapa. A varredura textual desses arquivos não encontrou ocorrências do nome comercial anterior.
- Preservar URLs afiliadas, MLB, variações, comissão, preço, vendedor, status, datas e observações. Não deduplicar nem reescrever linhas históricas sem comparação por identificador e evidência.
- A validação de redirecionamento dos links afiliados é uma rotina separada da consulta autenticada da API do Mercado Livre.

## Testes automáticos após a consolidação
- A validação do catálogo na branch principal foi corrigida e passou: [GitHub Actions run 48907015419](https://github.com/cardelitstorm-beep/elite-men-luxury/actions/runs/48907015419).
- O teste confirmou a validação comercial e a integração da vitrine com `catalogo-publico.json`, incluindo busca, categoria e ordenação alfabética.
- A auditoria de links afiliados na branch principal também passou: [GitHub Actions run 48906660791](https://github.com/cardelitstorm-beep/elite-men-luxury/actions/runs/48906660791).

## Resultado da auditoria de links na branch principal
- Execução: [GitHub Actions run 48906660791](https://github.com/cardelitstorm-beep/elite-men-luxury/actions/runs/48906660791), concluída com sucesso.
- Artefato: `auditoria-links-modavo`, disponível na execução até 11/01/2027.
- O arquivo `auditoria.csv` contém 146 registros de dados (147 linhas incluindo cabeçalho). Foram encontrados 145 URLs afiliadas distintas e uma linha sem URL: Link 043, que deve permanecer pendente até recuperar a URL original.
- As 145 URLs retornaram HTTP 200 e chegaram ao domínio `www.mercadolivre.com.br`, mas todas terminaram em uma página de perfil/social do Mercado Livre, sem MLB identificável. Resultado: 145 `DESTINO_ML_ID_PENDENTE`.
- Portanto, a execução comprova somente que os redirecionamentos alcançam o domínio do Mercado Livre. Não comprova destino de anúncio individual, comissão, atribuição afiliada ou disponibilidade.
- A contagem atual do arquivo ainda não reconcilia os 147 links informados pelo responsável. Não acrescentar links fictícios nem alterar a base para forçar a contagem; recuperar a fonte faltante e conciliar com os 147 registros declarados.

## Estado da sincronização API
- Execução consultada: [GitHub Actions run 48906082768](https://github.com/cardelitstorm-beep/elite-men-luxury/actions/runs/48906082768).
- A execução consultou um único item, `MLB3552269945`, e recebeu HTTP 403 Forbidden com resposta HTML do Mercado Livre.
- O log mostra que o secret `MERCADOLIBRE_ACCESS_TOKEN` foi disponibilizado ao job (valor mascarado). Portanto, essa falha não comprova ausência do secret; é necessário investigar autorização, escopo, conta autorizadora, bloqueio de requisição ou resposta de proteção do serviço.
- Nenhum item foi sincronizado nessa execução e o catálogo original foi preservado.
- Não repetir a execução em lote até resolver o 403 e validar primeiro um item individual.

## Pendências para concluir a migração integral
1. Fazer varredura semântica de todas as branches e arquivos, classificando ocorrências antigas em texto público, documentação ativa, proveniência histórica ou identificador técnico.
2. Atualizar documentação e materiais ativos que ainda contenham identidade antiga; manter os dados de origem e o histórico de auditoria intactos.
3. Conferir o relatório do artefato `auditoria-links-modavo` e reconciliar a lista completa de 147 links sem perda de registros.
4. Corrigir e testar a sincronização API individual antes de habilitar lote.
5. Revisar categorias, duplicidade real e campo separado de título SEO (`seo_title`), preservando o título original do Mercado Livre como referência.
6. Avaliar eventual renomeação do slug do repositório somente quando houver permissão administrativa e plano de atualização das integrações, URLs e webhooks.

## Limite desta entrega
Esta etapa consolidou a branch principal e registrou o levantamento. Não representa uma substituição integral de todo o conteúdo de todas as branches, nem uma renomeação do slug do repositório, nem validação dos 147 links, nem publicação no WordPress.
