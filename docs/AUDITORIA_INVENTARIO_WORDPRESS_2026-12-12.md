# Auditoria inicial de inventário x WordPress — MODAVO
Data: 12/12/2026

## Escopo e contagem confirmada
- Inventário GitHub `inventario.csv`: 146 registros.
- Situações no inventário: 96 em análise; 36 liberados para teste; 10 excluídos comercialmente; 2 duplicados consolidados; 2 em triagem comercial positiva.
- WordPress staging `selfless-hologram-tastemaker.wpcomstaging.com`, tipo PAP Afiliados Pro: 52 registros ativos consultados — 29 publicados e 23 rascunhos.
- Site permanece `unlaunched` / `coming_soon`, plano Free. Nenhuma alteração de visibilidade foi feita.

## Regras aplicadas
Conforme CRITERIOS-CURADORIA-MODAVO.md: preço atual >= R$80; comissão >=12% confirmada no painel para o link/anúncio; link afiliado válido; foto utilizável; anúncio identificado; vendas e avaliação somente com evidência; origem nacional e vendedor efetivo confirmados. Não há teto de comissão. Só aprovados entram na vitrine. Registros incompletos permanecem no inventário histórico, mas não são publicados.

## WordPress — rascunhos ativos
A listagem confirmou 23 rascunhos. Todos apresentam `featured_media` numérico na listagem (indício de mídia associada, não prova de inspeção visual da imagem). Os slugs `modavo-ref-NNN` relacionam cada rascunho à referência de inventário indicada abaixo.

| PAP ID | Ref. inventário | Estado no inventário | Observação inicial |
|---:|---:|---|---|
| 146 | 097 | em análise | comissão registrada em 12%; vendedor, reputação/origem e vendas/avaliação ainda não comprovados |
| 147 | 101 | em análise | comissão registrada em 12%; vendedor, reputação/origem e vendas/avaliação ainda não comprovados |
| 145 | 058 | em análise | comissão registrada em 12%; vendedor, reputação/origem e vendas/avaliação ainda não comprovados |
| 143 | 027 | em análise | comissão histórica 20%; reconfirmar painel; vendedor, origem e desempenho pendentes |
| 144 | 099 | em análise | comissão histórica 20%; reconfirmar painel; vendedor, origem e desempenho pendentes |
| 141 | 200 | liberado para teste | comissão 22%; vendedor efetivo/origem e desempenho pendentes |
| 142 | 015 | em análise | comissão 20%; reconfirmar painel; vendedor e avaliação pendentes |
| 139 | 157 | em análise | comissão 22% a reconfirmar; vendedor efetivo/origem e desempenho pendentes |
| 140 | 159 | em análise | comissão 22% a reconfirmar; vendedor efetivo/origem e desempenho pendentes |
| 138 | 156 | em análise | comissão 22% a reconfirmar; vendedor efetivo/origem e desempenho pendentes |
| 136 | 205 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 137 | 126 | em análise | comissão 22%; vendedor efetivo/origem e desempenho pendentes |
| 135 | 154 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 133 | 152 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 134 | 153 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 132 | 150 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 131 | 148 | em análise | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 130 | 146 | liberado para teste | comissão 32%; vendedor efetivo/origem e desempenho pendentes |
| 129 | 045 | em análise | comissão histórica 32%; reconfirmar painel, vendedor, origem e desempenho |
| 128 | 068 | em análise | comissão 33%; vendedor efetivo/origem e desempenho pendentes |
| 127 | 199 | liberado para teste | comissão 20%; vendedor efetivo/origem e desempenho pendentes |
| 126 | 206 | em análise | comissão 22%; vendedor efetivo/origem e desempenho pendentes |
| 124 | 137 | em análise | comissão 22%; vendedor efetivo/origem e desempenho pendentes |

## Resultado desta etapa
- Nenhum dos 23 rascunhos pôde ser certificado como aprovado para publicação com as evidências disponíveis nesta consulta. A maior parte ainda carece de confirmação de comissão no painel, vendedor efetivo/origem nacional e evidência atual de vendas/avaliações; para os três registros com comissão de 12%, esses dados comerciais também estão incompletos.
- Não foi feita publicação em lote nem alteração de status. Isso evita expor anúncios sem validação. Tentativas anteriores de publicação foram rejeitadas pelo WordPress e não devem ser repetidas sem diagnosticar a restrição.
- Os 29 já publicados permanecem publicados no WordPress; a presente etapa não revalidou individualmente todos os seus dados de origem e não os certifica novamente.
- A auditoria dos 300 produtos originais ainda não está concluída: o arquivo mestre disponível tem 146 registros e não equivale à lista integral de 300.

## Próximas ações técnicas
1. Obter evidência atual de cada anúncio e da comissão no painel de afiliados, além de vendedor/origem e imagem.
2. Corrigir o vínculo por URL/ID MLB entre inventário e PAP; preservar URLs alternativas e variações reais.
3. Publicar apenas os aprovados, em lotes pequenos, verificando o status retornado pelo WordPress após cada gravação.
4. Completar o manifesto 1–300 a partir da lista original, sem tratar a diferença aritmética como perda.
