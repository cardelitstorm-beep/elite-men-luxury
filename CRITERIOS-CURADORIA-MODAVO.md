# MODAVO — critérios de entrada no inventário e catálogo público

## Regra de seleção vigente
A curadoria deve priorizar exclusivamente os produtos com melhor desempenho comercial comprovado:
1. Maior volume de vendas efetivamente exibido no anúncio.
2. Maior avaliação média dos compradores, considerando também a quantidade de avaliações quando disponível.

Não criar nota mínima ou volume mínimo arbitrários. Comparar os produtos disponíveis entre si e priorizar os mais vendidos e melhor avaliados. Se vendas ou avaliação não estiverem visíveis/comprovadas, manter o registro como pendente de validação; não estimar nem preencher por suposição.

## Requisitos comerciais obrigatórios
- Preço mínimo de entrada: R$ 80,00. Confirmar o preço atual no anúncio antes de aprovar; preço histórico não comprova preço atual.
- Comissão mínima: 12%, confirmada para o link/anúncio específico no painel de afiliados. Todas as faixas iguais ou superiores a 12% são aceitas; não existe teto nem exigência de 32%.
- Comissão não substitui desempenho comercial e não pode ser presumida a partir de registros históricos.
- Registrar data e evidência de cada verificação. Preço e comissão não confirmados mantêm o produto pendente, fora da vitrine.

## Exclusões obrigatórias
- Duplicidade: não cadastrar duas vezes o mesmo anúncio, item_id ou URL de afiliado. Também sinalizar possível duplicidade por produto/modelo, mesmo que o link seja diferente; só manter variações reais comprovadas (por exemplo, tamanho ou comprimento) quando fizer sentido comercial.
- Compra internacional: excluir anúncios com origem, vendedor ou envio internacional/China/importação. Não basta o anúncio estar em português ou aparecer no marketplace brasileiro.
- Produto sem identificação segura: excluir da seleção atual.
- **Foto utilizável e link de afiliado válido são requisitos de entrada obrigatórios. Se faltar qualquer um dos dois, pular o candidato imediatamente e selecionar outro. Não cadastrar como rascunho, não deixar ocupando vaga como pendência e não tentar completar depois.**
- Não inserir relógios, usados ou itens fora das cinco categorias oficiais da MODAVO.
- Manter em quarentena vendedor com alerta relevante de reputação até reauditoria atualizada; não tratar alerta histórico como aprovação nem como reprovação definitiva sem nova evidência.

## Dados a registrar por produto
- URL de afiliado válida e testada, com destino resolvido (obrigatória antes do cadastro).
- ID do anúncio (quando disponível).
- Título real do anúncio.
- Categoria oficial: Correntes e colares; Pulseiras; Anéis; Kits; Pingentes e escapulários.
- Preço atual em BRL e data da consulta.
- Nota média e quantidade de avaliações, somente se observadas.
- Volume de vendas, mantendo exatamente a faixa/expressão exibida no anúncio (ex.: +500 vendidos).
- Vendedor efetivo e evidência de origem/envio nacional.
- Comissão, somente quando confirmada no painel de afiliados.
- URL/foto principal utilizável, verificada (obrigatória antes do cadastro).
- Status de curadoria e motivo objetivo de pendência/exclusão.

## Estados operacionais
- recebido: link chegou, ainda não analisado.
- em análise: anúncio e dados sendo verificados.
- pendente: somente para candidato que já tenha foto utilizável e link de afiliado válido, mas aguarde confirmação de algum dado comercial secundário antes da aprovação.
- candidato sem foto utilizável OU sem link de afiliado válido: pular e substituir; não criar cadastro.
- aprovado: produto único, nacional, identificado, preço atual >= R$80, comissão confirmada >=12% e competitivo em vendas/avaliação.
- excluído: duplicado, internacional ou fora dos critérios.

## Regra de publicação
Somente produtos aprovados entram em `catalogo-publico.json`. O inventário pode preservar pendências e exclusões para auditoria, mas elas nunca devem aparecer na vitrine pública. Não apagar o histórico de exclusões; marcar o motivo.

## Integridade
Nunca inventar preço, comissão, vendas, avaliação, vendedor, material, origem ou URL. Não converter faixa de vendas em número exato. Não usar a comissão como substituto de qualidade comercial. A classificação deve ser reproduzível a partir das evidências do anúncio/painel e da data da consulta.
