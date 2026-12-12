# MODAVO — reconciliação das planilhas PAP
Data do registro: 12/12/2026
Branch: `main`
Status: auditoria de conciliação; **não é lote liberado para importação**.

## Objetivo
Registrar no repositório oficial os resultados do cruzamento entre a planilha mestre de 50 produtos e a preparação histórica de 30/33 produtos, preservando os arquivos de origem e impedindo atualizações incorretas no PAP.

## Fontes de trabalho
- `MODAVO_catalogo_50_produtos_PAP.xlsx` — aba `Curadoria 50`, adotada como base mestre de candidatos.
- `MODAVO_50_PRODUTOS_SEO_PAP.xlsx` — material complementar de SEO e verificações pendentes.
- `MODAVO_PAP_33_PREPARACAO.xlsx` — preparação parcial, com 30 linhas na aba `PAP Importação` e 33 registros na aba `Controle 33`.

Esses arquivos são fontes de trabalho; este registro não afirma que seus dados comerciais históricos continuam atuais.

## Resultado do cruzamento por link afiliado
- A aba `Controle 33` contém 33 registros; a aba `PAP Importação` contém 30 linhas.
- Foram identificados **23 links coincidentes** entre `Controle 33` e a base mestre de 50.
- **27 registros da base mestre de 50** não têm link correspondente no recorte de 30/33.
- **10 registros de `Controle 33`** não têm link afiliado ou não encontram correspondência por link na base mestre. Isso não significa que sejam dez produtos novos: é necessário distinguir ausência de link, divergência de URL e produto fora da base mestre.

A comparação foi feita por igualdade exata do link afiliado. Links diferentes para o mesmo anúncio/produto ainda exigem deduplicação por MLB e identidade do anúncio.

## Divergências que bloqueiam a importação
### Grumet Flat 6 mm — ID PAP conflitante
O link `https://meli.la/2twVDD5` aparece:
- com referência PAP **71** na preparação 30/33;
- com referência **195** no cadastro mestre de 50.

O link coincide, mas os IDs divergem. Não atualizar, sobrescrever nem criar registro com base apenas nessa divergência. Confirmar o registro existente diretamente no PAP antes de qualquer operação.

### ID 150 — conflito de identidade
O histórico anterior associou o ID 150 ao Grumet Flat 6 mm, mas a planilha mestre de 50 associa o ID 150 a outro produto: Escapulário masculino São Jorge Rei18K, link `https://meli.la/1AdfB79`.

**Regra de segurança:** não reutilizar o ID 150 nem qualquer ID PAP sem consulta ao cadastro real do PAP. Em arquivo de preparação, manter o campo ID vazio até a confirmação.

## Integridade dos dados e liberação
A preparação de 30 produtos tem estrutura de 13 colunas PAP, mas não contém os dados completos necessários para uma importação validada. Na inspeção anterior, preço, imagem e avaliação não estavam preenchidos de forma suficiente para liberar os registros.

Não foram confirmados nesta conciliação:
- preço atual dos anúncios;
- comissão atual de cada link no painel de afiliados;
- nota e quantidade de avaliações atuais;
- volume atual de vendas;
- URL de imagem utilizável por produto;
- correspondência definitiva dos IDs no PAP.

Não preencher esses campos com valores históricos ou estimativas.

## Regras obrigatórias para a próxima etapa
1. Preservar as três planilhas de origem e o histórico do inventário.
2. Deduplicar por link, MLB e identidade do anúncio; não depender somente do título.
3. Só considerar para cadastro um candidato com **foto utilizável e link de afiliado válido**. Se faltar qualquer um, pular e substituir o candidato; não criar cadastro incompleto nem pendência operacional para ele.
4. Aplicar os critérios vigentes: preço atual mínimo de R$ 80, comissão confirmada mínima de 12%, avaliação mínima de 4,0 quando disponível e volume de vendas analisado contextualmente, sem piso fixo arbitrário.
5. Confirmar vendedor e origem/envio nacional e verificar os demais critérios de curadoria.
6. Preencher o ID PAP somente após conferir o registro existente no sistema.
7. Gerar arquivo de importação somente depois de validar todos os campos obrigatórios e revisar duplicidades.

## Decisão
**Nenhuma importação PAP foi executada por esta auditoria.** O documento registra a reconciliação e os bloqueios encontrados; não declara 50 produtos prontos, não altera registros existentes e não publica produtos na vitrine.


## Verificação direta do PAP — WordPress staging (12/12/2026)
Consulta realizada no site `selfless-hologram-tastemaker.wpcomstaging.com`, tipo de conteúdo `papafpro_product`.

- A listagem do tipo PAP retornou 56 registros; somente **1** apareceu com imagem destacada preenchida.
- O registro PAP **150** está em rascunho e corresponde à **Pulseira Masculina Grumet Flat 6 mm Banhada a Ouro 18K**, com link `https://meli.la/2twVDD5` e imagem destacada de mídia **149**.
- A mídia 149 foi confirmada como imagem WebP do produto, com URL: `https://selfless-hologram-tastemaker.wpcomstaging.com/wp-content/uploads/2026/12/modavo-pulseira-grumet-flat-6mm-matri.webp`.
- O registro PAP **71** para o mesmo Grumet Flat 6 mm está na lixeira (`trash`), não é o registro ativo em rascunho.
- Portanto, para o anúncio `https://meli.la/2twVDD5`, o registro PAP a preservar é **150**. Não criar outro produto para esse link e não restaurar o 71 sem necessidade.
- A divergência com o número 150 na planilha mestre deve ser tratada como diferença entre referência da planilha/inventário e ID real do PAP; o ID PAP foi resolvido pela consulta direta ao WordPress.

### Consequência operacional
O único item identificado com imagem destacada nesta consulta é o PAP 150. Os outros registros sem imagem destacada não devem ser considerados prontos para importação. Isso não prova que inexistam outras imagens reutilizáveis em anúncios externos; apenas confirma que não estão associadas como imagem destacada nesses registros PAP.


## Segunda imagem de produto localizada e conferência pública dos anúncios
A biblioteca de mídia do WordPress contém também:
- Mídia **148**: `Pulseira Grumet Lacraia 9mm — MATRI JOIAS`, WebP 922×1024, com texto alternativo identificando a pulseira masculina Grumet Lacraia 9 mm. URL: `https://selfless-hologram-tastemaker.wpcomstaging.com/wp-content/uploads/2026/12/modavo-pulseira-grumet-lacraia-9mm-matri.webp`.
- Essa imagem não está associada como imagem destacada a um produto PAP. Não associar ao produto de 13 mm (PAP 76), pois a medida não corresponde. A imagem só pode ser usada no candidato 9 mm se o link e a identidade do anúncio forem confirmados.

### Sinais encontrados em resultados públicos do Mercado Livre
- MLB3552269945 / Grumet Flat 6 mm: resultado público consultado exibe R$117,80 no Pix, nota 4,6 com 1.189 opiniões, mais de 1.000 vendidos, estoque disponível e vendedor MATRI JOIAS. O anúncio informa variações de comprimento. O PAP 150 já possui imagem destacada.
- MLB4878931054 / Grumet Lacraia 9 mm: resultados públicos exibem nota 4,7 e mais de 500 vendidos, mas os preços variam conforme oferta/cupom e a quantidade de opiniões aparece diferente entre variantes (197/209). Não fixar preço sem abrir a oferta pelo link afiliado no momento da aprovação.
- Os resultados públicos não confirmam a comissão do programa de afiliados. A comissão de 22% que aparece no inventário é histórica/registrada, não substitui confirmação atual no painel.

### Decisão atualizada
- Grumet Flat 6 mm: manter o PAP 150 existente; não importar duplicata.
- Grumet Lacraia 9 mm: imagem correspondente localizada e link existente no inventário (`https://meli.la/2ZpWs1U`), mas não há produto PAP correspondente confirmado nesta verificação. Manter como candidato em validação, sem importar até confirmar preço no anúncio afiliado e comissão atual >=12%, além da origem/envio nacional.
- Não emitir ainda lote PAP de 50: a auditoria encontrou apenas duas imagens de produtos identificadas na biblioteca, insuficientes para cumprir a regra de foto utilizável para todo o lote.
