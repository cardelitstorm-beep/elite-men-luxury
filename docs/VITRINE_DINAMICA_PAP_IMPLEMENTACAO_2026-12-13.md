# Vitrine dinâmica PAP — implementação e validação

Data: 13/12/2026  
Branch: `modavo-rebrand`  
Site alvo: staging WordPress ID `259724115`

## Problema confirmado

A Home (página 6) contém shortcode estático do PAP com 29 IDs. Isso impede a atualização automática da vitrine quando novos produtos elegíveis forem aprovados.

O status WordPress `publish` não equivale a aprovação comercial. A auditoria disponível registra zero aprovações comerciais definitivas entre os 29 produtos publicados tecnicamente.

## Implementação atual

Plugin `modavo-pap-dynamic-showcase`, versão **0.2.3**, instalado e ativo no staging.

- Consulta o CPT `papafpro_product` na renderização.
- Produção: somente status `publish` e meta interna `_modavo_publicacao_aprovada = 1`.
- Usa o shortcode nativo `papafpro_produtos` para renderizar os cartões; não cria catálogo paralelo.
- Exibe mensagem neutra quando não há produtos elegíveis.
- A meta de liberação é editável somente no contexto autenticado de edição.
- Prévia técnica opcional: `[modavo_pap_vitrine modo_teste="1" teste_id="141"]`. Exige usuário autenticado com `edit_post` no ID PAP exato; consulta diretamente esse único registro, inclusive se estiver em rascunho. Não depende da permissão genérica `edit_posts`.
- A prévia técnica não altera status e não representa aprovação comercial.

## Validações executadas

- `php -l`: sem erros de sintaxe na versão 0.2.3.
- ZIP instalável criado e instalado por substituição no staging; WordPress confirmou versão 0.2.3 ativa.
- Consulta de produção revisada: `post_status` fixo em `publish`, com a meta de liberação; nenhuma variável do modo de teste é usada na consulta de produção.
- O código atualizado foi relido no GitHub e a versão 0.2.3 foi confirmada no retorno de instalação do WordPress.
- Meta interna de liberação foi gravada e lida de volta no PAP 141; depois foi redefinida para `false`.
- PAP 141 permanece `draft`; não houve mudança de status.
- Página técnica 554 permanece `draft`; está preparada temporariamente com a prévia restrita do PAP 141, sem publicação.
- PAP 141 permanece `draft`; a flag `_modavo_publicacao_aprovada` foi marcada temporariamente como `true` somente para a prévia técnica. Isso não é aprovação comercial e será revertido após a inspeção.
- Home 6 permanece `publish` com o shortcode fixo original de 29 IDs; não foi modificada.
- Coming Soon não foi alterado.
- Nenhum produto foi aprovado comercialmente, publicado, despublicado, restaurado ou excluído.

## Limitação ainda aberta

A ferramenta de leitura de página executa shortcodes em contexto de visualização sem fornecer uma sessão de editor autenticada. Por isso, ela não pode validar a prévia positiva protegida por `is_user_logged_in()` e `current_user_can('edit_post', ID)`. A correção 0.2.3 remove a permissão genérica redundante e lê diretamente o ID exato após validar a permissão individual. A página técnica 554 e a flag temporária do PAP 141 estão preparadas para inspeção numa sessão real de editor. Ainda falta abrir a prévia nessa sessão para confirmar o cartão visualmente/por HTML final; depois disso, a flag e a página de teste serão restauradas.

## Critérios antes de trocar a Home

1. Confirmar a renderização de um único cartão em prévia autenticada.
2. Confirmar que retirar a flag remove o cartão.
3. Confirmar que a consulta de produção ignora rascunhos e produtos sem flag.
4. Só depois substituir o shortcode fixo da Home por `[modavo_pap_vitrine colunas="4" limite="24"]`.
5. Validar desktop/mobile e manter Coming Soon até autorização expressa de lançamento.

## Regra de segurança

Não marcar os 29 produtos publicados como aprovados automaticamente. Produtos com pendências comerciais permanecem fora da vitrine até validação individual documentada.


## Teste positivo ponta a ponta — 13/12/2026

- Teste executado com PAP ID 100, produto já existente e publicado: `Corrente Tijolinho 1mm com Pingente Nossa Senhora Aparecida 60 cm`.
- A flag interna `_modavo_publicacao_aprovada` foi marcada temporariamente como `true` apenas durante a prévia técnica; o status do produto permaneceu `publish` durante todo o teste.
- Página 554 permaneceu `draft`, usando o shortcode de teste restrito ao ID 100.
- Resultado confirmado via renderização WordPress: HTML de um cartão PAP real, `data-product-id="100"`, imagem destacada, título, descrição e links de afiliado `https://meli.la/2osA5uj` presentes no cartão.
- O teste provou a integração do shortcode dinâmico com a renderização nativa do PAP para um produto publicado e explicitamente indicado.
- Limpeza confirmada: flag voltou a `false`; página 554 voltou ao shortcode de produção e permaneceu `draft`; renderização de produção retornou a mensagem vazia esperada porque nenhum produto está marcado para a vitrine.
- Home ID 6 permaneceu `publish`, sem alteração; `modified` permaneceu `2026-12-13T18:08:32`.
- Observação de qualidade visual: a saída atual do PAP mostrou textos padrão em inglês (`Check the price!`, `Learn more`) e o preço não foi renderizado no campo próprio do cartão, apesar de constar no conteúdo/excerpt. São pendências de configuração/apresentação, não falha do shortcode dinâmico.
- Limitação de validação externa: a ferramenta de navegação não conseguiu abrir diretamente o encurtador `meli.la`; o link foi confirmado no HTML do cartão, mas o destino final/redirect e a oferta atual não foram validados nesta etapa.


## Diagnóstico e correção de apresentação comercial — 13/12/2026

### Diagnóstico confirmado no HTML renderizado do PAP 2.7.1
- Cartão PAP ID 100 renderizado com `papafpro-card__price` contendo o literal inglês `Check the price!`.
- Botão `papafpro-card__button` contendo o literal inglês `Learn more`.
- O preço real (R$ 200,64) está no excerpt/descrição do produto, mas `papafpro_affiliate_price` está vazio; portanto o PAP usa o fallback genérico em inglês.
- O link afiliado `https://meli.la/2osA5uj` aparece nos atributos e destinos do cartão (imagem, título, botão e badge).

### Correção aplicada na Home ID 6
- Acrescentado CSS final, escopado à vitrine MODAVO, para ocultar o fallback em inglês `Check the price!` e substituir visualmente `Learn more` por `VER OFERTA NO PARCEIRO`.
- O preço R$ 200,64 permanece visível na descrição/excerpt, sem preencher o campo PAP com dado não confirmado por integração.
- CSS gravado e relido; Home permanece `publish`; shortcode fixo dos 29 IDs não foi alterado. Esta correção não substitui a Home pela Vitrine Dinâmica.
- Não foi possível confirmar o CSS calculado/renderizado no navegador nesta execução; requer conferência visual em desktop e mobile.

### Destinos afiliados
- Teste de abertura direta de `https://meli.la/2osA5uj` pela ferramenta de navegação não foi acessível; a busca pelo código curto também não produziu destino inequívoco.
- O resultado público de busca encontrou um anúncio compatível com o produto e preço de R$ 200,64, mas isso não prova que o link curto cadastrado redireciona para aquele anúncio.
- Portanto: link presente no HTML = confirmado; destino final e rastreamento de afiliado = pendentes. Não marcar como validado.
- O resolvedor interno MODAVO foi inspecionado: faz requisição HTTPS com limite de redirecionamentos e host permitido, mas sua tela é administrativa (manage_options); a execução automatizada não dispõe dessa sessão interativa nesta etapa.

### Estado de segurança
- PAP ID 100 permanece `publish`, com `_modavo_publicacao_aprovada=false`.
- Página técnica 554 permanece `draft`, com shortcode de produção.
- Home ID 6 permanece `publish`, IDs fixos preservados; apenas o CSS de tradução foi atualizado.
- Nenhum link afiliado foi reescrito e nenhum produto foi aprovado/publicado nesta correção.


## Auditoria operacional dos 29 produtos da Home — 13/12/2026

Consulta individual ao WordPress/PAP dos 29 IDs presentes no shortcode atual da Home (100, 98, 94, 93, 92, 91, 90, 89, 88, 87, 86, 85, 84, 83, 82, 81, 80, 79, 78, 77, 76, 75, 74, 73, 72, 63, 62, 61, 64):

- 29/29 estão com status `publish` e possuem link em `papafpro_affiliate_link` e imagem destacada.
- 29/29 estão com `papafpro_affiliate_price` vazio.
- 26/29 têm `papafpro_rating=0`; 3/29 têm `papafpro_rating=5`. A nota 5 no campo, sem prova independente do anúncio e contagem de avaliações, não é suficiente para aprovação.
- A chave de comissão individual não foi retornada nos metadados consultados; comissão individual ≥12% não está comprovada.
- Logo, a auditoria dos campos PAP confirma cadastro técnico, mas não fornece preço estruturado, comissão individual ou avaliação verificável suficientes para aprovar qualquer um dos 29. Não aprovar nem trocar a Home por vitrine dinâmica vazia.

### Seletor CSS e teste real
- O cartão PAP 100 renderizado tem classes `.papafpro-card__price` e `.papafpro-card__button`.
- A Home contém os wrappers `#modavo-store` e `#modavo-ranking`; portanto, os seletores CSS adicionados à Home correspondem à estrutura real prevista.
- O CSS foi gravado e relido. A renderização HTML do shortcode de teste confirma os elementos-alvo, mas não fornece CSS calculado do navegador; conferência visual desktop/mobile continua pendente.
- Limpeza após o novo teste: PAP 100 `publish`, flag interna `false`; página 554 `draft` com shortcode de produção; Home 6 `publish` e shortcode dos 29 IDs preservado.

### Links afiliados
- 29/29 URLs curtas `meli.la` estão presentes no campo afiliado. A tentativa de abrir cinco URLs representativas pela navegação web foi recusada como inacessível pela ferramenta. Não foi possível provar destino final, anúncio ativo nem atribuição de comissão.
- Não registrar esses 29 destinos como validados. Próxima etapa operacional é executar o resolvedor dentro de sessão administrativa WordPress ou obter confirmação dos destinos/links pelo próprio usuário em navegação autenticada.


## Correção global do gate — proposta 0.2.4 (14/12/2026)

### Brecha identificada
O shortcode nativo `[papafpro_produtos]` consulta `post_status=publish`, mas não aplica `_modavo_publicacao_aprovada`. O shortcode MODAVO já filtrava a própria consulta, porém isso não impedia consultas nativas PAP, consultas mistas, `post_type=any` ou arquivos de categoria de incluir produtos sem liberação.

### Correção proposta na branch `fix/modavo-global-pap-approval-gate`
- Versão proposta: 0.2.4.
- `pre_get_posts` adiciona meta_query explícita `_modavo_publicacao_aprovada = 1` para consultas PAP exatas, inclusive quando `suppress_filters` estiver ativo.
- `posts_where` acrescenta condição SQL com `EXISTS` para consultas mistas, `post_type=any` e arquivos da taxonomia PAP; linhas de outros post types permanecem visíveis.
- Consultas wp-admin normais e AJAX administrativo privilegiado não são alteradas; AJAX público continua sujeito ao gate.
- Meta ausente, false, zero ou qualquer valor diferente de `1` não satisfaz a condição.
- O filtro não altera produtos, status, metadados ou URLs.

### Testes CI
Workflow `Test and package MODAVO dynamic PAP showcase`, run 8, commit `4a9e154852752e97694093293d30e594e8b5a9de`:
- PHP lint do plugin: sucesso.
- PHP lint do teste: sucesso.
- Teste de contrato do gate: sucesso.
- Empacotamento do ZIP: sucesso.
- Artefato ZIP enviado ao GitHub Actions: sucesso.

A versão 0.2.4 está em PR draft #17 e **ainda não foi instalada no staging**. CI confirma sintaxe e contrato dos filtros simulados, mas não substitui teste de integração no WordPress real. Antes de instalar: revisar PR, instalar somente no staging, testar shortcode PAP nativo com fixtures/IDs controlados true/false/ausente, consultas de categoria e página pública, e fazer read-back da versão. Não publicar nem alterar produtos existentes.


## Resultado de instalação no staging — 14/12/2026

### Versão instalada
- Plugin: MODAVO — Vitrine Dinâmica PAP **0.2.6**.
- Staging: WordPress site ID `259724115`.
- Estado reportado pelo WordPress após upload: `active`.
- ZIP do plugin: SHA-256 `81e0fd983f4579946da0cc39b45d963d2146ffffd94c4cb57fc379d9dfa35d58`.
- Origem: artefato GitHub Actions run `49361239231`, commit `1e87be58d11f0e95c52ce65b2be03b2d26aa1f18`.

### Correções incluídas na 0.2.6
- Gate global em consultas PAP exatas.
- Gate SQL em consultas mistas, `post_type=any`, arquivos e consultas de categoria.
- Proteção fail-closed quando consultas mistas/any usam `suppress_filters=true`.
- Consulta por query var direta `papafpro_category` também recebe o gate e, se necessário, é escopada a `papafpro_product`.
- Consultas wp-admin e REST autenticadas com capacidade `edit_posts` são preservadas para auditoria/edição; REST público continua protegido.
- Testes de contrato e REST editor/public incluídos no CI.

### CI
Run `49361239231`: sucesso.
- PHP lint do plugin e dos dois arquivos de teste: sucesso.
- Testes de contrato do gate e bypass REST administrativo: sucesso.
- Empacotamento ZIP e upload do artefato: sucesso.

### Verificação pós-instalação
- WordPress confirmou versão 0.2.6 ativa.
- Leitura REST administrativa voltou a retornar os 32 rascunhos; confirmação de que a correção de contexto REST preserva auditoria.
- Produtos PAP: 32 draft, 0 publish, 154 trash (186 no total).
- Sete páginas publicadas e zero posts publicados examinados; nenhum shortcode `papafpro_produtos` ou `modavo_pap_vitrine` nos conteúdos publicados.
- Sete categorias PAP continuam com contagem 0.
- Nenhum produto, status, meta de aprovação, preço, link ou URL foi alterado durante a instalação.

### Limite de validação
A instalação e o read-back estão confirmados. O CI valida os filtros e os contextos simulados, mas ainda não houve teste de integração com produtos reais nos três estados `true`, `false` e meta ausente. O staging não tem produtos publicados nem categorias preenchidas, e não foi criado/publicado produto artificial para simular isso. A validação ponta a ponta do comportamento público segue pendente de fixture isolada/autorizada. Produção não foi alterada.
