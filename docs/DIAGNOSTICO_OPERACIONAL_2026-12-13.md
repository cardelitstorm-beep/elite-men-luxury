# Diagnóstico operacional MODAVO — 13/12/2026

## Escopo desta verificação
Leitura do WordPress.com/PAP Afiliados Pro e do repositório `cardelitstorm-beep/elite-men-luxury`, branch `modavo-rebrand`. Este documento registra fatos observados; não autoriza lançamento público nem alteração destrutiva do catálogo.

## WordPress / PAP — estado observado
- Site: MODAVO, ID 259724115, endereço de staging `selfless-hologram-tastemaker.wpcomstaging.com`.
- Tipo de conteúdo PAP: `papafpro_product`, nome “Produtos”; suporta título, editor, imagem destacada, resumo e autosave; taxonomias `papafpro_category` e `papafpro_tag`.
- Produtos no estado `publish`: 29.
- Produtos em `draft`: 3 (IDs 127, 130 e 141).
- Produtos em `trash`: 154 (100 na primeira página e 54 na segunda).
- A contagem da lixeira deve ser reconciliada com o inventário antes de restaurar ou excluir qualquer registro.
- Plugins ativos incluem PAP Afiliados Pro 2.7.1, MODAVO — Resolvedor Mercado Livre para PAP 0.3.1 e MODAVO — Dark Gold Storefront 0.1.4.
- A lista de capacidades remotas do site não expõe ferramentas PAP específicas. A integração disponível para esta verificação é a API geral de conteúdo WordPress.

## Publicação PAP — causa provável delimitada
O código 0.3.1 do resolvedor, localizado na branch `deploy/modavo-ml-pap-resolver`, declara expressamente que audita/corrige produtos PAP existentes mantendo-os como rascunho. O método de gravação rejeita registros que não estejam em `draft`; não há rotina de transição para `publish`. Portanto, esse plugin não é o mecanismo de publicação e não pode resolver sozinho a transição de status. A causa exata da recusa do endpoint WordPress ainda requer diagnóstico do mapeamento de capacidades do CPT e da resposta completa da API.

## GitHub — inventário e auditoria
- `inventario.csv`: 146 registros, 146 IDs únicos, 1 URL ausente, nenhuma URL duplicada.
- Status no inventário: 97 em análise; 36 liberados para teste; 10 excluídos comercialmente; 3 em triagem comercial positiva.
- `auditoria.csv`: 146 registros; 145 URLs únicas; nenhuma URL duplicada.
- Decisões: 88 não aprovados; 2 reprovados; 8 pendências monitoráveis; 33 liberados para teste com pendências monitoráveis; 1 aprovado para teste; 5 bloqueados por piso R$80; 2 liberados para teste; 4 em análise com pendências monitoráveis; 3 históricos preservados/substituídos.
- Não interpretar “aprovado para teste” como aprovação final de produção.

## Divergência de arquitetura
O README declara o inventário como fonte operacional e descreve `catalogo-publico.json` como artefato separado. Porém, a Home estática `index.html` ainda usa paleta azul/marinho, estrutura de vitrine própria e grade de três colunas no desktop; o arquivo `catalogo-publico.json` contém apenas 10 produtos e não demonstra sincronização automática com os 29 produtos publicados no PAP. Esses arquivos não devem ser tratados como a vitrine WordPress atual nem como fonte de verdade do catálogo PAP. Antes de reutilizar/publicar a vitrine GitHub, é necessário provar geração automatizada a partir do PAP e aplicar a identidade visual aprovada.

## Riscos técnicos no resolvedor 0.3.1
- O plugin procura o primeiro URL do Mercado Livre encontrado no conteúdo/metadados, sem distinguir de forma robusta URL afiliada de URL canônica. Pode registrar o URL errado em `_modavo_affiliate_url`.
- Em redirecionamentos, revalida o domínio permitido, mas não revalida HTTPS/porta em cada salto.
- A consulta de lote carrega todos os rascunhos antes de filtrar por cursor, o que escala mal.
- Preço extraído de HTML/JSON é apenas observado e não prova preço atual, estoque, comissão, vendedor ou elegibilidade comercial.
- O plugin não publica produtos; foi concebido para manter rascunhos.

## Próximas ações seguras
1. Reconciliar os 154 itens na lixeira com IDs/links do inventário; não restaurar nem excluir em massa.
2. Diagnosticar capacidades REST do CPT `papafpro_product` e capturar a resposta completa da tentativa de publicação.
3. Auditar os 29 publicados individualmente contra preço, comissão confirmada >=12%, URL afiliada, origem nacional e demais critérios do projeto.
4. Definir PAP/WordPress como fonte única de cadastro; qualquer JSON público deve ser exportação automatizada, de leitura, validada e sem dados internos.
5. Corrigir o resolvedor em branch de teste, com validação de redirects, identificação segura do link afiliado e paginação eficiente; testar antes de substituir a versão ativa.
6. Consolidar a Home WordPress com a identidade preta/dourada/branca, fundo branco nas fotos, cartões e mobile; não substituir o site por `index.html` estático.
7. Manter Coming Soon até autorização expressa de lançamento.

## Alterações realizadas nesta auditoria
Nenhuma alteração em produtos, status, plugins, configurações do WordPress ou catálogo. Este arquivo é somente um registro de diagnóstico.


## Atualização de verificação — 13/12/2026, 17:53 (BRT)
Nova leitura ao vivo do WordPress confirmou novamente 29 produtos em `publish` e 3 em `draft`; os três rascunhos continuam com os mesmos IDs:
- **127 — Pulseira Masculina Esteira 16 mm Dourada**: conteúdo mantém o link afiliado `https://meli.la/2JyRCyp`; descrição informa largura de 16 mm e acabamento anunciado como banho de ouro 18K. Composição/material-base, vendedor, comissão confirmada, estoque, envio/origem e garantia não foram comprovados nesta leitura.
- **130 — Corrente Masculina São Jorge 60 cm, Pingente 30 mm**: link afiliado `https://meli.la/2zmRmTT`; descrição informa pingente de 30 mm, corrente de 60 cm e acabamento anunciado como banho de ouro 18K. Largura da corrente, material-base, vendedor, comissão confirmada, estoque, envio/origem e garantia não foram comprovados nesta leitura.
- **141 — Pulseira Masculina Cadeado 6 mm com Fecho Duplo**: link afiliado `https://meli.la/1fYVTig`; descrição informa largura de 6 mm, fecho duplo, comprimento de 19 cm e acabamento anunciado como banho de ouro 18K. Material-base, vendedor, comissão confirmada, estoque, envio/origem e garantia não foram comprovados nesta leitura.

A consulta REST em contexto de edição não retornou o objeto `meta` dos três itens, apesar de solicitado. Isso não prova que os metadados não existam no banco; significa apenas que não foram expostos nessa resposta. O endpoint de tipos confirma o slug `papafpro_product` e os campos suportados, mas não revela `capability_type`, `map_meta_cap` nem as capacidades específicas do CPT. A causa da recusa de publicação, portanto, continua **não determinada**; não foi feita nova tentativa de publicar produtos.

A leitura das capacidades remotas do site retornou 18 ações disponíveis e nenhuma ação PAP específica. PAP Afiliados Pro 2.7.1 e os dois plugins MODAVO (Resolvedor 0.3.1 e Dark Gold Storefront 0.1.4) permanecem ativos. Nenhum status, conteúdo, plugin, configuração ou registro de produto foi alterado nesta atualização.

## Próximo passo técnico delimitado
Obter o código efetivamente instalado/registrado do CPT PAP e a resposta integral do endpoint REST para a transição de status, ou testar o fluxo nativo de publicação no painel PAP com um registro de teste não elegível para produção. Não contornar permissões via alteração direta de banco nem publicar produto sem validação comercial.


## Auditoria cruzada inicial dos 29 publicados — 13/12/2026
Foi feita leitura individual dos 29 registros publicados no CPT `papafpro_product`, extraindo os links curtos presentes no conteúdo e cruzando-os com `inventario.csv` e `auditoria.csv` da branch `modavo-rebrand`.

### Resultado do cruzamento por URL afiliada
- 28 dos 29 produtos publicados encontraram correspondência exata na auditoria.
- 1 produto ficou sem correspondência exata: WordPress ID 64, “Corrente Piastrine 2mm com Pingente Estrela de Davi”, URL `https://meli.la/13tLN2n`. Precisa ser conciliado com o inventário antes de qualquer decisão.
- Entre os 28 correspondentes: 19 estão classificados como `nao_aprovado`; 4 como `pendencia_monitoravel`; 5 como `liberado_para_teste_com_pendencias_monitoraveis`.
- Nenhum dos 29 foi identificado como aprovação final para produção por esse cruzamento. “Liberado para teste” não significa validação final.
- Nos campos de comissão dos 28 correspondentes: 8 estão como `pendente_reconfirmacao`, 5 como `pendente`, 5 como `sim`, 5 como `confirmada`, e 5 têm valores informados pelo usuário/confirmados no histórico, mas que exigem leitura cuidadosa do campo e reconfirmação conforme a regra de evidência. Não tratar automaticamente os estados históricos ou relatos do usuário como confirmação atual do painel PAP.
- Os conteúdos atuais exibem preço textual e link de afiliado, mas isso não comprova preço atual, estoque, origem do envio, prazo por CEP, composição/material-base, garantia ou comissão vigente.

### Itens que exigem atenção imediata
1. **ID 64** — cadastrar/conciliar a referência de inventário e auditoria da URL `13tLN2n`, preservando histórico.
2. **IDs 98, 91, 77 e 78** — classificados como pendência monitorável; revisar pendências específicas antes de qualquer nova decisão.
3. **IDs 90, 82, 74, 73 e 72** — liberados apenas para teste com pendências monitoráveis; não elevar a produção sem comprovar os requisitos comerciais essenciais.
4. **19 registros** — decisão atual `nao_aprovado`; manter fora de qualquer fila de publicação comercial até nova evidência e reavaliação.

Esta é uma auditoria cruzada inicial baseada no conteúdo WordPress e nos dois CSVs versionados. Não houve alteração de produto, status, metadado ou plugin. O catálogo continua com 29 publicados e 3 rascunhos; a contagem de publicados é técnica, não uma declaração de elegibilidade comercial.


### Conciliação adicional do produto WordPress ID 64
A busca no histórico do repositório localizou a URL `https://meli.la/13tLN2n` em `ORDEM-MESTRA-CRUZAMENTO-PAP-50.md`. Esse documento anterior já registrava que o PAP ID 64 deveria permanecer em conciliação separada, fora do inventário principal, sem duplicação. O arquivo histórico `classificacao-33-produtos.json` contém referências de classificação 64 e 70 para o mesmo título de produto, “Corrente Piastrine 2 mm com pingente Estrela de Davi”. Isso sugere divergência histórica de referência entre artefatos, mas não comprova qual ID é o registro mestre do inventário atual. Portanto, o ID 64 continua preservado e pendente de conciliação; nenhum ID foi renumerado ou criado.


## Conciliação executada — duplicidade PAP ID 64 / ID 70 — 13/12/2026
Após autorização do responsável, os dois registros foram consultados diretamente no CPT `papafpro_product` do WordPress staging:
- **ID 64** permanece como registro ativo/publicado no staging: título “Corrente Piastrine 2mm com Pingente Estrela de Davi”, URL afiliada `https://meli.la/13tLN2n`, mídia destacada 338.
- **ID 70** já estava no status `trash` antes desta ação: título “Corrente Piastrine 2mm + Pingente Estrela de Davi Banhado a Ouro - R$ 134,30”, a mesma URL afiliada `https://meli.la/13tLN2n`, mídia destacada 341.
- A correspondência exata da URL confirma duplicidade operacional entre os dois registros. O ID 64 é mantido como referência ativa porque já está publicado no staging; o ID 70 permanece na lixeira como registro histórico/arquivado.
- **Não foi feita exclusão permanente.** A diferença de título e a mídia 341 do ID 70 são dados históricos exclusivos ainda não conciliados; apagá-lo definitivamente poderia eliminar informação útil. Nenhum registro foi criado, renumerado ou restaurado.
- O inventário principal e a auditoria não foram alterados porque a ordem-mestra histórica determina que PAP 64 permaneça fora do inventário principal até existir ID interno comprovado. A exceção está formalmente documentada na seção de fechamento abaixo; não há pendência de atribuição de ID a ser resolvida por suposição.
- Nenhuma mudança de visibilidade pública foi feita; o site permanece em staging/Coming Soon.


## Fechamento da conciliação PAP 64 / PAP 70 — 13/12/2026
- A ordem-mestra histórica `ORDEM-MESTRA-CRUZAMENTO-PAP-50.md` (commit histórico `fe3b3931a0ff4476c27a6a5b5a54ab56b0d6b97f`) determina expressamente que PAP 61–64 sejam preservados e que o PAP 64, URL `https://meli.la/13tLN2n`, permaneça em conciliação separada por não ter sido localizado no inventário principal.
- O arquivo histórico `classificacao-33-produtos.json` registra PAP 64 e PAP 70 com o mesmo título/categoria. Esses números são referências de registros PAP, não IDs internos do inventário GitHub.
- A leitura atual do WordPress confirmou PAP 64 como `publish` no staging e PAP 70 como `trash`, ambos com o mesmo link afiliado; PAP 70 foi preservado na lixeira, sem exclusão permanente.
- A busca integral atual nos dois CSVs não encontrou a URL `13tLN2n`. Isso é consistente com a ordem-mestra: PAP 64 é uma exceção histórica explicitamente mantida fora do inventário principal até conciliação separada. Não existe evidência suficiente para atribuir-lhe um ID interno de inventário.
- **Decisão de conciliação:** não criar linha fictícia, não usar 064/070 como ID de inventário, não renumerar nem alterar os CSVs. Registrar PAP 64 como exceção histórica controlada e PAP 70 como referência duplicada preservada em lixeira. A divergência operacional entre os dois registros PAP está resolvida; a ficha comercial do produto continua fora do inventário principal e não está aprovada para produção.
- **Escopo das alterações:** somente este relatório foi atualizado. Nenhum produto, status, CSV, plugin ou configuração WordPress foi alterado nesta etapa.


## Ajuste SEO da página inicial — 13/12/2026
- Página inicial WordPress ID 6 (`inicio-modavo`) teve o título SEO atualizado para: “MODAVO | Joias Masculinas, Correntes e Pulseiras”.
- Meta description definida e confirmada: “Encontre joias masculinas na MODAVO: correntes, pulseiras, anéis e pingentes selecionados para destacar seu estilo. Confira produtos e ofertas.”
- A descrição geral do site foi alinhada para “Joias masculinas: correntes, pulseiras, anéis e pingentes com curadoria de estilo pela MODAVO.”
- `jetpack_seo_noindex` permanece `false` na página, mas isso não significa que o site esteja publicamente indexável: o endereço continua sendo staging e o modo Coming Soon permanece ativo.
- Escopo: somente metadados SEO da Home e descrição geral do site foram alterados. Nenhum produto, link afiliado, conteúdo comercial ou status de publicação foi alterado.
- Próxima etapa técnica necessária: auditoria SEO individual dos produtos PAP (título, descrição exclusiva, canonical/schema, indexabilidade e dados estruturados), após confirmar o mecanismo de saída de metadados do CPT PAP.
