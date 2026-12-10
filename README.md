# ELITE MEN LUXURY

Vitrine digital de curadoria masculina e operação de afiliados.

## Fonte oficial e integração

- Este repositório é a fonte oficial do projeto e do inventário.
- `inventario.csv` é a fonte única dos produtos e links de afiliado.
- `index.html` lê o CSV publicado neste repositório; não mantém cópias manuais de cards de produtos.
- A vitrine oferece busca por texto, filtro por categoria e ordenação por preço/nome.
- O Bolt permanece como ambiente de construção conectado ao GitHub. A sincronização/publicação no Bolt depende da conexão de projeto e do deploy configurados na conta; o repositório não deve ser substituído por outro projeto.
- A validação automática do GitHub Actions verifica os critérios comerciais e a ligação da vitrine ao inventário.

## Regras comerciais vigentes

- Meta operacional: 100 produtos aprovados/liberados.
- Piso de preço para entrada no catálogo: R$ 80.
- Priorizar vendas/velocidade, estoque disponível e reputação do vendedor.
- Comissão de 32% ou mais é prioridade de auditoria, não requisito mínimo de aprovação ou publicação. Produtos com comissões menores também podem ser liberados; comissão pendente deve ficar identificada e ser confirmada antes de destacar ganhos.
- Para a loja/vendedor identificado pelo usuário como “R”, aplicar 22% automaticamente.
- Ausência de dados complementares de estoque, reputação, origem, comissão ou comprovação técnica deve ser registrada como pendência monitorável quando não houver risco grave comprovado.
- Bloquear somente preço abaixo de R$ 80, incompatibilidade clara com o posicionamento, fraude/irregularidade grave comprovada, duplicidade real ou origem/envio internacional incompatível.
- Produtos liberados para teste podem ser preparados no catálogo mesmo com comissão inferior a 32%; comissão não é filtro automático de publicação. A publicação exige revisão comercial e controle administrativo explícito.

## Categorias

- Colares e correntes
- Pulseiras
- Anéis
- Pingentes
- Kits e conjuntos
- Acessórios

A categoria é inferida a partir do título do produto para navegação da vitrine; o registro completo permanece no inventário.

## Bolt e banco de dados

- O protótipo inicial de cinco produtos fica em `bolt-prototype/index.html`.
- A estrutura Supabase está em `supabase/migrations/` e os registros piloto em `supabase/seed.sql`.
- Produtos-piloto permanecem `draft` no site público até validação e publicação administrativa.
- Instruções de conexão e segurança: `docs/BOLT_SUPABASE_SETUP.md`.

## Operação e arquivos

- `inventario.csv`: links, produto, preço, comissão, vendedor, status e observações.
- `auditoria.csv`: histórico e evidências da auditoria.
- `metricas.csv`: indicadores da operação.
- `vendedores.csv`: cadastro e acompanhamento de vendedores.
- `catalogo/`: pendências, candidatos e coleções especializadas.
- `scripts/validar_catalogo.py`: validação dos bloqueios comerciais.

## Transparência

A operação é de afiliados, sem estoque próprio ou revenda. Links de afiliados podem gerar comissão sem custo adicional ao comprador. Preços e disponibilidade podem mudar no Mercado Livre.

## Integrações e segurança

Não colocar tokens, chaves privadas, cookies ou credenciais em arquivos públicos. Segredos de APIs devem permanecer nos ambientes seguros da plataforma e nos secrets de execução. A vitrine pública usa apenas dados comerciais que podem ser exibidos ao comprador; informações internas de comissão, auditoria e pendências não são renderizadas nos cards.

## Coleção Linha Negra

A Linha Negra é uma curadoria independente para acessórios masculinos pretos, com critérios próprios de material, acabamento, durabilidade e reputação. A exigência de banho de ouro não se aplica a esta coleção; cada peça deve comprovar seu material e acabamento preto.
