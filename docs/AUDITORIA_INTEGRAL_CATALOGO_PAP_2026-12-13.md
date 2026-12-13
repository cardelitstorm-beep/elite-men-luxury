# Auditoria integral do catálogo PAP — 13/12/2026

## Escopo e fontes consultadas
- WordPress staging, site ID `259724115`, CPT `papafpro_product` (PAP Afiliados Pro).
- Listagens integrais por status: publicados, rascunhos e lixeira.
- Leitura individual de todos os 32 itens ativos/rascunhos (29 publicados + 3 rascunhos), incluindo conteúdo, excerpt, mídia e metadados expostos pela REST API.
- GitHub branch `modavo-rebrand`: `inventario.csv` e `auditoria.csv`.
- A auditoria é técnica/comercial documental. Ela não substitui confirmação atual do painel de afiliados nem validação em tempo real do anúncio.

## 1. Contagem real no PAP
| Status WordPress | Quantidade |
|---|---:|
| Publicados no staging | 29 |
| Rascunhos | 3 |
| Lixeira | 154 |
| Total desses três status | 186 |

Os 29 publicados e os 3 rascunhos têm imagem destacada cadastrada. Os 32 foram lidos individualmente. Os 154 itens na lixeira foram enumerados integralmente em duas páginas de listagem; a lixeira foi preservada, sem restauração ou exclusão.

### Rascunhos existentes
| PAP ID | Produto | Situação |
|---|---|---|
| 141 | Pulseira Masculina Cadeado 6 mm com Fecho Duplo | Rascunho; pendências comerciais |
| 130 | Corrente Masculina São Jorge 60 cm, Pingente 30 mm | Rascunho; aprovado apenas para teste na auditoria GitHub, não para produção |
| 127 | Pulseira Masculina Esteira 16 mm Dourada | Rascunho; pendências comerciais |

Nenhum rascunho foi publicado nesta auditoria.

## 2. Conciliação PAP × GitHub
- `inventario.csv`: 146 linhas de dados, 146 IDs internos únicos; status: 97 `em análise`, 36 `liberado para teste`, 10 `excluido comercial`, 3 `triagem comercial positiva`.
- `auditoria.csv`: 146 linhas de dados, 145 URLs únicas; decisões: 88 `nao_aprovado`, 2 `reprovado`, 8 `pendencia_monitoravel`, 33 `liberado_para_teste_com_pendencias_monitoraveis`, 1 `aprovado_para_teste`, 5 `bloqueado_piso_R$80`, 2 `liberado para teste`, 4 `em_analise_com_pendencias_monitoraveis`, 3 registros históricos preservados/substituídos operacionalmente.
- Entre os 32 itens ativos/rascunhos do PAP, 31 URLs foram encontradas nos dois CSVs. A exceção é o PAP ID 64, URL `https://meli.la/13tLN2n`, mantida fora do inventário principal conforme a ordem-mestra histórica e documentada no diagnóstico operacional.
- Os 31 registros conciliados distribuem-se assim: 19 `nao_aprovado`, 4 `pendencia_monitoravel`, 7 `liberado_para_teste_com_pendencias_monitoraveis` e 1 `aprovado_para_teste`.
- Entre os 29 publicados: 19 estão `nao_aprovado`, 4 em `pendencia_monitoravel`, 5 liberados somente para teste com pendências e 1 é a exceção PAP 64 fora do inventário. Nenhum dos 29 publicados possui aprovação final de produção na auditoria.
- Entre os 3 rascunhos: IDs 141 e 127 estão liberados somente para teste com pendências; ID 130 está `aprovado_para_teste`. Essa classificação não equivale a aprovação de produção.

### IDs PAP publicados que exigem correção de decisão/comercial antes de produção
- `nao_aprovado`: 100, 94, 93, 92, 89, 88, 87, 86, 85, 84, 83, 81, 80, 79, 76, 75, 63, 62, 61.
- `pendencia_monitoravel`: 98, 91, 78, 77.
- Liberados apenas para teste, com pendências: 90, 82, 74, 73, 72.
- Exceção histórica controlada: 64.

### IDs PAP em rascunho
- Liberados apenas para teste, com pendências: 141 e 127.
- Aprovado para teste, não para produção: 130.

## 3. Auditoria SEO dos 32 ativos/rascunhos
- Os 32 itens foram consultados individualmente em contexto de edição.
- Nenhum retornou metadados SEO individuais na propriedade `meta` da REST API: sem `jetpack_seo_html_title` ou `advanced_seo_description` expostos/persistidos nesses registros.
- O CPT PAP declara suporte a `title`, `editor`, `thumbnail`, `excerpt` e `autosave`; não declara suporte `custom-fields` na resposta de tipo consultada. Isso limita a edição/validação de metadados SEO individuais por esta interface.
- Os excerpts dos produtos repetem um aviso genérico para consultar o anúncio do parceiro e confirmar características/disponibilidade. O aviso é útil como ressalva, mas não substitui uma descrição exclusiva, informativa e otimizada para cada produto.
- Os títulos contêm termos relevantes de produto e intenção de busca, mas os slugs preservam fragmentos longos de títulos antigos, preço e expressões pouco naturais em vários registros.
- As configurações globais de formatos SEO para páginas, posts, grupos e arquivos estão vazias (padrão automático). A meta description da Home foi atualizada separadamente e não resolve SEO individual do CPT PAP.
- Não foi possível confirmar, pela resposta REST, o HTML final renderizado de title, meta description, canonical e schema de cada produto. Portanto, não declarar esses elementos como corrigidos ou ausentes no HTML público sem inspeção renderizada.

## 4. Problemas comerciais que impedem aprovação de produção
As pendências mais recorrentes nos registros conciliados são:
- comissão ainda informada historicamente pelo usuário ou sem reconfirmação no painel;
- identidade e reputação do vendedor efetivo não comprovadas (perfil afiliado não é o vendedor);
- material-base, método/espessura do banho e garantia sem comprovação suficiente;
- reclamações/avaliações negativas sem análise concluída;
- estoque, origem do envio e prazo por CEP não confirmados;
- preço e disponibilidade sujeitos a alteração no marketplace.

O registro PAP 130 tem decisão `aprovado_para_teste`, preço R$ 610 e comissão de 32% informada como confirmada na auditoria; ainda assim, há pendências monitoráveis e não é aprovação final de produção.

## 5. Integridade e proteção dos dados
- Nenhum produto foi publicado, despublicado, restaurado, excluído ou renumerado nesta auditoria.
- Nenhum preço, comissão, link afiliado, CSV ou metadado de produto foi alterado.
- A lixeira foi preservada.
- A exceção PAP 64 não recebeu ID interno inventado nem foi inserida nos CSVs.
- O site continua em staging; esta auditoria não autoriza lançamento público.

## 6. Plano de correção priorizado
1. Resolver a exposição de metadados SEO do CPT PAP e testar o HTML renderizado de um produto antes de aplicar em lote.
2. Reescrever excerpts individualmente com palavra-chave principal, atributos comprovados, utilidade e CTA, preservando ressalvas comerciais; não replicar o mesmo texto genérico em todo o catálogo.
3. Corrigir slugs apenas após verificar redirecionamentos/canonical para não quebrar URLs existentes.
4. Revalidar no painel PAP/Mercado Livre preço, estoque e comissão de cada item; confirmar vendedor, material, garantia, reputação e entrega.
5. Manter como rascunho ou retirar da vitrine os registros `nao_aprovado`/pendentes até conclusão das evidências. Não transformar liberação para teste em aprovação de produção.
6. Reconciliar separadamente os 154 itens na lixeira antes de qualquer restauração ou exclusão; não fazer ações em massa.

## Conclusão
A base WordPress/PAP contém 29 produtos publicados no staging, 3 rascunhos e 154 itens na lixeira. Dos 29 publicados, nenhum está aprovado para produção segundo a auditoria GitHub atualmente conciliada. O principal bloqueio não é quantidade de cadastro: é qualidade/comprovação comercial e falta de SEO individual verificável nos 32 registros ativos/rascunhos. A correção deve começar pela integração de metadados SEO do CPT e pela validação comercial, sem publicar em lote.


## 7. Correção da integração SEO individual — 13/12/2026
- Instalado e ativado no staging o plugin MODAVO — Integração SEO Individual do PAP v1.0.0 (`modavo-pap-seo-bridge`).
- O plugin acrescenta suporte `custom-fields` ao CPT `papafpro_product` e expõe os metadados individuais Jetpack SEO (`jetpack_seo_html_title` e `advanced_seo_description`) via REST, preservando registros nativos já existentes.
- Verificação posterior: o CPT passou a declarar `custom-fields`; o produto PAP 100 passou a retornar os dois campos SEO em `meta`.
- Teste de gravação realizado no rascunho PAP 130: os dois campos aceitaram gravação via REST e foram lidos de volta; os valores temporários foram imediatamente limpos. O item permaneceu `draft` e seu título/conteúdo não foram alterados.
- Nenhum título SEO ou meta description comercial foi preenchido em definitivo. Nenhum produto, status, preço, link ou dado comercial foi alterado.
- Pendente de validação final: inspeção do HTML renderizado de uma URL de produto para confirmar title, meta description, canonical e schema. O endpoint de leitura pública do staging não pôde ser acessado pela ferramenta de inspeção nesta execução.
- Próximo passo após a inspeção do HTML: preencher SEO individual dos produtos com conteúdo factual; depois revisar títulos/excerpts e validar cada requisito comercial antes de qualquer mudança de publicação.


## Correção da integração SEO individual do CPT — 2026-12-13 (18:28 BRT)

- O CPT `papafpro_product` passou a declarar suporte a `custom-fields` após a integração MODAVO de SEO individual estar ativa.
- O REST de edição agora expõe os metadados Jetpack SEO `jetpack_seo_html_title` e `advanced_seo_description` nos produtos PAP.
- Teste controlado no produto PAP ID 141 (rascunho): gravação REST dos dois campos, leitura de confirmação e limpeza dos valores de teste. Resultado final: ambos os campos vazios; status permaneceu `draft`; título, conteúdo, resumo, mídia e link de afiliado não foram alterados.
- Foi instalado um pacote redundante de integração SEO durante o diagnóstico e imediatamente desativado após confirmar que a integração Jetpack/PAP já ativa mantinha `custom-fields` e os metadados REST disponíveis. Não deixar duas integrações SEO concorrentes ativas.
- Limitação ainda aberta: o HTML público/renderizado de uma página individual não pôde ser inspecionado porque a URL de staging não ficou acessível pela ferramenta de leitura externa. Portanto, a escrita REST está comprovada; a presença final de title/meta description no HTML e a ausência de duplicidade de tags ainda precisam de validação no frontend.
- Nenhum dos 29 produtos publicados foi alterado, aprovado ou republicado nesta etapa. Nenhum produto teve status comercial alterado.

### Próxima etapa
Preencher os campos Jetpack SEO individuais e reescrever títulos/resumos somente depois de validar cada ficha do anúncio e as condições comerciais. Em seguida, inspecionar o HTML renderizado para confirmar title, description, canonical e tags sociais.


## Avanço estratégico — validação da página individual (2026-12-13)

- O WordPress identificou o template efetivo do PAP ID 100 como `single` do tema Twenty Twenty-Five.
- A captura visual via WordPress Screenshot foi concluída com `status=ready` e `capture_shows=site`; a visibilidade geral do site continua `coming_soon`.
- O endpoint de captura não fornece o HTML-fonte da página. A resposta REST em contexto `view` devolve conteúdo renderizado, mas não inclui o cabeçalho HTML (`<title>`, meta description, canonical e Open Graph). Portanto, a presença e unicidade dessas tags ainda não foram comprovadas.
- O produto PAP ID 100 foi lido em contexto `view`; título e resumo atuais continuam genéricos e com texto de cautela, mas não foram modificados nesta etapa por falta de validação comercial/fonte completa.
- Próxima ação técnica: obter o HTML-fonte real de uma página PAP por método autenticado/preview compatível com staging e validar as tags SEO antes de qualquer preenchimento em lote.


## Verificação aprofundada do produto PAP ID 100 — 2026-12-13

- Endpoint REST em contexto `view` confirmou URL individual: `https://selfless-hologram-tastemaker.wpcomstaging.com/?post_type=papafpro_product&p=100`.
- Metadados Jetpack retornados para o ID 100: `jetpack_seo_html_title=""` e `advanced_seo_description=""`. Portanto, este produto publicado não tem valores individuais preenchidos nesses campos no registro.
- Captura WordPress MShots retornou `status=ready`, `capture_shows=site`, `site_visibility=coming_soon`. Isso confirma captura visual, mas não fornece HTML-fonte.
- A tentativa de abrir a URL individual pela ferramenta de leitura web retornou inacessível. Não foi possível ler `<head>`, `<title>`, meta description, canonical, Open Graph ou schema no HTML efetivamente entregue.
- O conteúdo visível no REST inclui o nome do produto, preço textual de R$ 200,64, descrição cautelar e link de afiliado `https://meli.la/2osA5uj`. Esses elementos são dados do registro, não comprovação atual do anúncio externo.
- Nenhum campo, título, descrição, preço, URL, status ou metadado do produto 100 foi alterado.

### Bloqueio para fechar a validação de HTML
A página está protegida por `Coming Soon` e o endpoint de captura não expõe o HTML-fonte. Para comprovar as tags, é necessário acesso de preview/autenticado que permita obter o código-fonte da página ou disponibilizar temporariamente uma URL de pré-visualização acessível ao inspetor. Não abrir o site ao público para contornar esse bloqueio.


## Correção de arquitetura editorial MODAVO — 2026-12-13

### Regra de produto e conteúdo
A MODAVO não é uma reprodução de anúncios do Mercado Livre. O marketplace é fonte de referência e canal de afiliado; a página MODAVO deve ter identidade editorial própria. Para cada produto, manter campos separados:
1. título original do marketplace (referência técnica, não headline pública);
2. headline/título comercial MODAVO (H1 e título de vitrine, reescrito com palavra-chave principal no início, sem alegações não comprovadas);
3. descrição editorial MODAVO (texto original, legível, escaneável, com atributos confirmados e limitações explícitas);
4. preço e disponibilidade (campos próprios, atualizados da fonte, nunca embutidos no corpo editorial);
5. SEO title e meta description (metadados próprios, diferentes da headline e da descrição integral);
6. link afiliado e identificador do anúncio (campos técnicos separados, preservando o link meli.la).

### Evidência concreta do PAP ID 100
O REST em contexto `view` mostra o título como "Corrente Tijolinho 1mm com Pingente Nossa Senhora Aparecida 60 cm"; o corpo HTML contém preço em um parágrafo `modavo-card-price`, seguido de texto genérico/cautelar e link de parceiro. O excerpt repete preço + frase genérica. Os metadados `jetpack_seo_html_title` e `advanced_seo_description` estão vazios. Assim, o preço está misturado ao conteúdo editorial e o texto não funciona como descrição comercial própria. Não editar este ou outros produtos publicados sem revalidar a oferta e seus atributos.

### Auditoria de plugins SEO ativos
A lista de plugins ao vivo retornou:
- `MODAVO — Integração SEO Individual do PAP` 1.0.0: ativo.
- `MODAVO — SEO Individual para PAP` 1.0.0: inativo.
- Jetpack 16.5: ativo.

O código versionado do plugin ativo `modavo-pap-seo-bridge.php` adiciona suporte `custom-fields` e registra os campos Jetpack para REST. O código lido não contém hooks de saída no `wp_head`, filtro de document title, canonical, Open Graph ou schema. Portanto, comprova a exposição dos campos para edição, mas não comprova que as tags SEO sejam renderizadas no HTML. O plugin inativo tem descrição de catálogo que promete renderização de title/description/OG; não ativar nem presumir seu comportamento sem revisar seu código e testar compatibilidade com Jetpack.

### Diretriz de correção antes de qualquer lote
A integração deve ser única e cobrir separadamente: persistência dos campos, renderização HTML, apresentação editorial e sincronização dos dados do anúncio. Não usar o título do marketplace como headline final nem colocar preço dentro do campo de descrição. O resolvedor pode buscar/atualizar dados de origem, mas não deve substituir o texto editorial MODAVO por conteúdo bruto do marketplace. A sincronização precisa preservar os campos editoriais e o link afiliado.

### Estado de execução
Nenhum produto foi editado nesta auditoria. Nenhum status foi alterado. A vitrine permanece Coming Soon. O plugin SEO bridge ativo foi apenas inspecionado; não foi ativado/desativado nesta etapa. A correção do template da vitrine permanece pendente porque o código do plugin ativo `MODAVO Dark Gold Storefront 0.1.4` não está presente no repositório versionado consultado, e não foi obtido seu código-fonte instalado.
