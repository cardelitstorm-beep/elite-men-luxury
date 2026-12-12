# MODAVO — critérios de entrada no inventário e catálogo público

## Regra de seleção vigente
A curadoria deve priorizar exclusivamente os produtos com melhor desempenho comercial comprovado:
1. Maior volume de vendas efetivamente exibido no anúncio.
2. Maior avaliação média dos compradores, considerando também a quantidade de avaliações quando disponível.

Não criar nota mínima ou volume mínimo arbitrários. Comparar os produtos disponíveis entre si e priorizar os mais vendidos e melhor avaliados. Se vendas ou avaliação não estiverem visíveis/comprovadas, manter o registro como pendente de validação; não estimar nem preencher por suposição.

## Exclusões obrigatórias
- Duplicidade: não cadastrar duas vezes o mesmo anúncio, item_id ou URL de afiliado. Também sinalizar possível duplicidade por produto/modelo, mesmo que o link seja diferente; só manter variações reais comprovadas (por exemplo, tamanho ou comprimento) quando fizer sentido comercial.
- Compra internacional: excluir anúncios com origem, vendedor ou envio internacional/China/importação. Não basta o anúncio estar em português ou aparecer no marketplace brasileiro.
- Produto sem identificação segura ou sem link de afiliado resolvido: manter pendente, nunca publicar.
- Não inserir relógios, usados ou itens fora das cinco categorias oficiais da MODAVO.

## Dados a registrar por produto
- URL de afiliado recebida e URL de destino resolvida.
- ID do anúncio (quando disponível).
- Título real do anúncio.
- Categoria oficial: Correntes e colares; Pulseiras; Anéis; Kits; Pingentes e escapulários.
- Preço em BRL, somente se observado e com data de consulta.
- Nota média e quantidade de avaliações, somente se observadas.
- Volume de vendas, mantendo exatamente a faixa/expressão exibida no anúncio (ex.: +500 vendidos).
- Vendedor efetivo e evidência de origem/envio nacional.
- Comissão, somente quando confirmada no painel de afiliados.
- Status de curadoria e motivo objetivo de pendência/exclusão.

## Estados operacionais
- recebido: link chegou, ainda não analisado.
- em análise: anúncio e dados sendo verificados.
- pendente: falta evidência de vendas, avaliação, vendedor, origem nacional ou outro dado.
- aprovado: produto único, nacional, identificado e competitivo em vendas/avaliação.
- excluído: duplicado, internacional ou fora dos critérios.

## Regra de publicação
Somente produtos aprovados entram em `catalogo-publico.json`. O inventário pode preservar pendências e exclusões para auditoria, mas elas nunca devem aparecer na vitrine pública. Não apagar o histórico de exclusões; marcar o motivo.

## Integridade
Nunca inventar preço, comissão, vendas, avaliação, vendedor, material, origem ou URL. Não converter faixa de vendas em número exato. Não usar a comissão como substituto de qualidade comercial. A classificação deve ser reproduzível a partir das evidências do anúncio/painel e da data da consulta.
