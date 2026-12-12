# MODAVO — ordem-mestra de cruzamento para o primeiro lote PAP de 50

Data do cruzamento: 12/12/2026  
Repositório: `cardelitstorm-beep/elite-men-luxury`  
Branch de referência: `main`; artefatos históricos adicionais consultados em `modavo-rebrand`.

## Objetivo operacional
Consolidar as bases históricas antes de montar o primeiro lote de 50 produtos para o PAP. Cada produto final precisa ter, no mínimo, foto real do anúncio, descrição individual, link de afiliado resolvido e tags. O arquivo final PAP só será emitido quando esses quatro campos estiverem preenchidos e os dados essenciais estiverem confirmados.

## Fontes cruzadas
- `inventario.csv` — base principal: 146 registros, 145 URLs meli.la e um registro sem URL (ID 043).
- `auditoria.csv` — 146 registros de auditoria, cruzados pelo ID/URL.
- `catalogo-publico.json` — 10 produtos atualmente na vitrine GitHub; não equivale a 10 aprovados sob a régua atual.
- `classificacao-33-produtos.json` — classificação de 33 registros históricos PAP em cinco categorias; não contém fotos nem links de afiliado.
- `catalogo/classificacao_inventario.csv` — classificação histórica de parte do inventário.
- `catalogo/candidatos_descobertos.csv` e `catalogo/pendencias_de_recuperacao.csv` — candidatos sem link afiliado original confirmado; não somar como produtos aprovados.
- `pap/papafpro-export.csv` e `pap/registros-existentes-wordpress.csv` — quatro rascunhos PAP existentes.
- `pap/papafpro-lote-01-rascunhos.csv` e `pap/importacao-lote-01-pendente.csv` — quatro candidatos do lote histórico, sem foto e sem preço preenchidos.
- `pap/validacao-lote-01-2026-12-12.csv` e `pap/candidatos-pesquisa-online.csv` — candidatos encontrados em pesquisa, ainda sem link afiliado e comissão confirmados.
- `vendedores.csv`, `metricas.csv`, `PLANO_EXECUTIVO_PRIORIZACAO.md`, `PROCESSO_AUDITORIA.md` e `PROTOCOLO_LIBERACAO_RAPIDA.md` — contexto de vendedor, métricas, prioridades e bloqueios.

## Resultado do cruzamento de integridade
1. Inventário principal: 146 linhas; 145 URLs afiliadas explícitas; ID 043 sem URL/produto; ID 212 tem URL provisória mas produto/preço não identificados.
2. Não há URL meli.la repetida literalmente na base de 146 linhas. Isso não elimina duplicidade por MLB/anúncio: a reconciliação histórica identifica 118/119 (MLB3541648309), 148/204 (MLB4870623153) e 203/214 (MLB5100175249). Manter um registro canônico por anúncio e preservar o alias/bloqueio no histórico.
3. Bloqueios internacionais históricos: IDs 026, 128, 175 e 182. Não reintroduzir.
4. IDs 112, 114, 116, 162, 166, 170, 175 e 182 aparecem abaixo do piso histórico de R$80; confirmar preço atual antes de qualquer decisão, sem apagar o histórico.
5. Vendedores Saimons Joias — IDs 196 e 197 — tiveram alerta histórico de reputação sem definição no Reclame Aqui, 57,1% de respostas e reclamações aguardando resposta. Não colocar no lote até reauditoria.
6. Fotos: nenhum dos arquivos CSV/JSON cruzados contém URL de imagem de produto utilizável. Os quatro rascunhos PAP 61–64 também não têm URL de imagem; a inspeção WordPress histórica indicou `featured_media=0` nos quatro. Portanto, foto é uma pendência real de coleta nos anúncios, não um dado já disponível nas bases.
7. Os arquivos `pap/liberacoes.csv` têm somente cabeçalho: zero liberações formais registradas. O lote anterior de quatro produtos não foi importado no PAP.
8. Os quatro registros PAP existentes devem ser preservados e não duplicados: IDs 61, 62, 63 e 64. Os IDs 61–63 correspondem às URLs 2Quito8, 33L5teK e 1jVTRES; ID 64 usa 13tLN2n e não foi localizado no inventário principal, devendo permanecer em conciliação separada.

## Ordem de execução e fila de prioridade

### Etapa 1 — não duplicar e preservar
- PAP 61–64: preservar como rascunhos existentes; não contar como novos produtos do lote 50 até completar suas fichas e fotos.
- Deduplicar os MLBs listados acima; nunca criar dois produtos para o mesmo anúncio.
- Manter os quatro bloqueios internacionais e os bloqueios de reputação/preço em quarentena até nova evidência.

### Etapa 2 — revalidar primeiro os candidatos com maior sinal comercial já registrado
A ordem abaixo é uma fila de revalidação, não uma aprovação. Dados são históricos e precisam ser atualizados no anúncio antes do PAP.

| Ordem | ID inventário | Produto resumido | Sinal histórico observado | Link afiliado | Pendência que impede o PAP |
|---:|---:|---|---|---|---|
| 1 | 195 | Pulseira Grumet Flat 6 mm | 4,6; +5.000 vendidos | https://meli.la/2twVDD5 | Foto, vendedor/origem de expedição nacional e atualização da oferta; confirmar link e dados atuais |
| 2 | 120 | Corrente 3 mm + pingente cruz | +5.000 vendidos; nota não exibida | https://meli.la/31akmub | Foto, nota, vendedor efetivo, origem nacional, comissão e dados atuais |
| 3 | 019 | Pulseira Grumet Lacraia 9 mm | 4,7; mais de 1.000 vendidos | https://meli.la/2ZpWs1U | Foto, origem nacional, vendedor/reputação e atualização |
| 4 | 198 | Pulseira Grumet Dupla 13 mm | 4,8; +1.000 vendidos | https://meli.la/2WTyiMS | Foto, vendedor efetivo, origem nacional e material/descrição confirmados |
| 5 | 207 | Kit corrente + pulseira + pingente cruz | 4,5; +1.000 vendidos | https://meli.la/33kBhKf | Foto, origem nacional, vendedor/reputação e atualização |
| 6 | 001 | Pulseira Grumet Flat 4 mm | 4,6; +1.000 vendidos | https://meli.la/2hyXYX7 | Foto, vendedor efetivo e origem nacional; comissão histórica a reconfirmar |
| 7 | 121 | Kit corrente + pulseira + pingente cruz | 4,5; +1.000 vendidos | https://meli.la/1dTjNnU | Foto, nota/reclamações, vendedor efetivo e origem nacional |
| 8 | 196 | Pulseira banhada a ouro 24K | 4,5; +1.000 vendidos | https://meli.la/2fgZknz | **Quarentena:** alerta histórico de reputação Saimons Joias; não avançar sem reauditoria |
| 9 | 201 | Kit corrente + pulseira + pingente | 4,6; +100 vendidos | https://meli.la/1amkB44 | Foto, vendedor/origem nacional e dados atuais |
| 10 | 215 | Escapulário Nossa Senhora + Jesus | 4,9; +500 vendidos | https://meli.la/2iNxf4d | Foto, origem do pacote, vendedor e reclamações atualizados |

### Etapa 3 — segunda onda
Revalidar os demais anúncios do inventário que já têm nota e vendas registradas, em ordem decrescente de vendas; dentro da mesma faixa de vendas, ordenar por maior nota e quantidade de avaliações. Não usar a comissão como substituto de demanda. Excluir internacionais e duplicados; manter pendentes quando a origem nacional ou a reputação não estiver comprovada.

### Etapa 4 — completar a cobertura das cinco categorias
Distribuir os 50 produtos finais entre:
1. Correntes e colares
2. Pulseiras
3. Anéis
4. Kits
5. Pingentes e escapulários

A categoria será atribuída pelo tipo principal do produto. Conjuntos com várias peças ficam em Kits; corrente com pingente permanece em Correntes e colares; escapulários ficam em Pingentes e escapulários.

### Etapa 5 — completar ficha PAP por produto
Campos PAP exigidos:
`ID`, `Titulo`, `Descricao`, `Preco`, `Link de Afiliado`, `URL da Imagem`, `Categoria`, `Tags`, `Rating`, `Pros`, `Cons`, `Ranking Position`, `Ranking Label`.

Para cada produto: recuperar imagem diretamente do anúncio (URL de imagem utilizável); escrever descrição individual baseada somente no anúncio; preservar o link afiliado exato; criar tags de busca específicas; registrar avaliação e vendas com data e fonte; preencher prós/contras somente com evidência; calcular ranking após a validação de todo o grupo.

## Fontes históricas que não podem ser tratadas como aprovação
- Os quatro itens do antigo lote 01 (IDs 019, 195, 201 e 207) estavam preparados como rascunhos CSV, mas sem foto e sem preço preenchidos e sem liberação formal.
- A prioridade A antiga (IDs 172, 187, 164, 168 e 165) é apenas uma fila de pesquisa de 10/12/2026; revalidar links, fotos, origem, vendedor e métricas antes de reaproveitar.
- Os candidatos de prata 925 da pesquisa de 12/12/2026 ainda não têm link de afiliado nem comissão confirmados; não entram no lote PAP até obter esses dados.
- Os candidatos descobertos Nino/Nina Abravanel e outros modelos sem link meli.la original permanecem em recuperação; não criar link substituto por suposição.

## Regra de conclusão
O lote só pode ser chamado de “50 prontos para PAP” quando houver 50 registros únicos, com foto, descrição individual, link afiliado e tags preenchidos, além das validações comerciais aplicáveis. Até lá, manter a fila e os motivos de pendência no GitHub; não exportar planilha parcial como final e não publicar automaticamente no WordPress.
