# MODAVO

Vitrine digital MODAVO de curadoria de joias masculinas e operação de afiliados.

## Fonte oficial e integração

- Este repositório é a fonte oficial do projeto e do inventário.
- `inventario.csv` é a fonte única dos produtos e links de afiliado.
- `index.html` lê `catalogo-publico.json`, separado do inventário interno; não expõe comissões nem observações operacionais.
- A vitrine oferece busca por texto, filtro por categoria e ordenação por preço/nome.
- O projeto é mantido neste repositório GitHub existente. A vitrine estática consome `catalogo-publico.json`; o inventário operacional permanece separado e não é exposto ao público. A hospedagem final será configurada sem criar outro repositório.
- A validação automática do GitHub Actions verifica os critérios comerciais e a ligação da vitrine ao catálogo público. A identidade comercial, os textos, os metadados e as interfaces deste projeto devem usar exclusivamente MODAVO.

## Regras comerciais vigentes

- Meta operacional: 50 produtos na vitrine, com distribuição equilibrada entre as cinco categorias oficiais.
- Piso de preço para entrada no catálogo: R$ 80.
- Priorizar vendas/velocidade, estoque disponível e reputação do vendedor.
- Comissão mínima para publicação no site: **12%**, registrada para o link/anúncio específico por confirmação explícita do usuário ou painel. Comissão abaixo de 12%, não confirmada, vazia ou pendente mantém o produto fora da vitrine.
- Todas as faixas de comissão confirmadas a partir de 12% são aceitas; não há exigência superior a 12% nem faixa especial automática.
- Ausência de dados complementares de estoque, reputação, origem, comissão ou comprovação técnica deve ser registrada como pendência monitorável quando não houver risco grave comprovado.
- Bloquear somente preço abaixo de R$ 80, incompatibilidade clara com o posicionamento, fraude/irregularidade grave comprovada, duplicidade real ou origem/envio internacional incompatível.
- Produtos liberados para teste comercial só podem ser publicados quando também tiverem comissão confirmada de pelo menos 12%; produtos abaixo de 12%, com comissão pendente, em análise, pausados ou bloqueados não entram na vitrine.

## Categorias

- Correntes e colares (inclui corrente, cordão e colar)
- Pulseiras (inclui braceletes)
- Anéis
- Kits
- Pingentes e escapulários

A categoria é definida pelo tipo real do produto, não pelo nome promocional usado pelo vendedor. Corrente, cordão e colar pertencem à mesma categoria; bracelete pertence a Pulseiras. O registro completo permanece no inventário.

## Operação e arquivos

- `inventario.csv`: links, produto, preço, comissão, vendedor, status e observações.
- `auditoria.csv`: histórico e evidências da auditoria.
- `metricas.csv`: indicadores da operação.
- `vendedores.csv`: cadastro e acompanhamento de vendedores.
- `catalogo/`: pendências, candidatos e coleções especializadas.
- `scripts/validar_catalogo.py`: validação dos bloqueios comerciais.


## Auditorias operacionais

- [Reconciliação das planilhas PAP — 12/12/2026](docs/RECONCILIACAO-PLANILHAS-PAP-2026-12-12.md): cruzamento 30/33 × 50, divergência de IDs e bloqueios antes da importação.

## Transparência

A operação é de afiliados, sem estoque próprio ou revenda. Links de afiliados podem gerar comissão sem custo adicional ao comprador. Preços e disponibilidade podem mudar no Mercado Livre.

## Integrações e segurança

Não colocar tokens, chaves privadas, cookies ou credenciais em arquivos públicos. Segredos de APIs devem permanecer nos ambientes seguros da plataforma e nos secrets de execução. A vitrine pública usa apenas dados comerciais que podem ser exibidos ao comprador; informações internas de comissão, auditoria e pendências não são renderizadas nos cards.

## Coleção Linha Negra

A Linha Negra é uma coleção de joias masculinas da MODAVO, com critérios próprios de material, acabamento, durabilidade e reputação. A exigência de banho de ouro não se aplica a esta coleção; cada peça deve comprovar seu material e acabamento preto.


## Trava obrigatória de publicação PAP

- `liberado para teste` é status de avaliação, **não** aprovação final de publicação.
- O PAP é a fonte oficial dos dados nativos do produto. A evidência PAP (`pap_evidence`) identifica o registro e documenta a origem/consulta (`source: "PAP"`, `pap_id`, `verified_at`, `evidence_ref`); isso **não** significa aprovação comercial nem autorização de publicação.
- A liberação de exibição é uma trava interna e independente da MODAVO (`modavo_showcase_release`), baseada em `_modavo_publicacao_aprovada`. Esse metadado não é nativo do PAP e não deve ser descrito como aprovação emitida pelo PAP.
- O catálogo público exige, separadamente, evidência PAP verificável e liberação interna MODAVO explícita (`source: "MODAVO"`, `meta_key: "_modavo_publicacao_aprovada"`, `meta_value: "1"`, `verified_at` e `evidence_ref`). Ausência, falso, zero, teste ou evidência incompleta mantém o item fora da vitrine.
- Até existir exportação autenticada e verificável do PAP e liberação interna válida, `catalogo-publico.json` permanece com `products: []`.
- Não copiar candidatos do inventário para o feed público manualmente.
