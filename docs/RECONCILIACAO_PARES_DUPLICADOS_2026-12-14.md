# MODAVO — reconciliação operacional dos pares MLB 4870623153 e 5100175249
Data: 2026-12-14
Ambiente consultado: staging WordPress.com (site 259724115)
Execução de links: GitHub Actions run 49366190083

## Conclusão executiva

A reconciliação confirma que os dois pares representam o mesmo anúncio por par, mas **não confirma equivalência de atribuição afiliada** entre os shortlinks. Os 145 links testados retornaram HTTP 200, porém todos foram classificados como DESTINO_ML_ID_PENDENTE: o resolvedor terminou no perfil social VIVODANIELGOMES, sem expor o MLB individual. Portanto, HTTP 200 não prova que o link abriu o item nem que a comissão foi atribuída.

Nenhum shortlink foi removido, substituído ou desativado. Nenhum produto foi restaurado, publicado ou permanentemente excluído.

## Evidência por par

### Inventário 148 / 204 — MLB4870623153

- 148: https://meli.la/2fkjFRR
- 204: https://meli.la/1Zx6UMp
- Identidade histórica: ambos associados ao MLB4870623153.
- Dados no inventário: produto Royal Link 2 mm, 60 cm; preço observado R$ 190,00; comissão registrada 32% para ambos, ainda sujeita à conferência no painel.
- Os dois shortlinks retornaram HTTP 200 e terminaram no perfil social VIVODANIELGOMES. Os parâmetros matt_word e matt_tool são iguais; o parâmetro ref é diferente. Isso não permite concluir qual atribui melhor comissão.
- PAP staging: o registro de inventário 148 está representado pelo post WordPress 472 (slug modavo-lista-148__trashed), já em status trash e com _modavo_publicacao_aprovada=false. O conteúdo contém o link 2fkjFRR e registra preço R$190,00/comissão 32%. Também foram encontrados registros históricos anteriores para o mesmo produto/link (posts 131 e 103), ambos em trash.
- Não foi encontrado um segundo post PAP independente para o inventário 204. O ID 204 é chave do inventário, não ID WordPress.
- Decisão: manter os dois shortlinks no inventário e preservar o post 472 e os registros históricos na lixeira. Não fazer nova exclusão nem restauração. O link 2fkjFRR permanece apenas como referência atualmente registrada no PAP histórico, não como vencedor de atribuição.

### Inventário 203 / 214 — MLB5100175249

- 203: https://meli.la/13wDN3T
- 214: https://meli.la/1Eu3G6K
- Identidade histórica: ambos associados ao MLB5100175249.
- Dados no inventário: corrente minimalista 1 mm com cruz, 70 cm; preço observado R$160,00; comissão registrada 32%. O inventário registra a comissão de 214 como confirmada pelo usuário; a de 203 consta como informada. Isso não substitui leitura de atribuição por shortlink no painel.
- Os dois shortlinks retornaram HTTP 200 e terminaram no perfil social VIVODANIELGOMES. Os parâmetros matt_word e matt_tool são iguais; o parâmetro ref é diferente. Não há evidência de qual ref gera atribuição superior.
- PAP staging: post WordPress 90 está em draft, com _modavo_publicacao_aprovada=false e papafpro_affiliate_link=https://meli.la/13wDN3T. Não foi encontrado um post PAP independente para o inventário 214/link 1Eu3G6K.
- Decisão: preservar ambos os shortlinks. Manter 13wDN3T como o link atualmente registrado no rascunho PAP 90, sem declarar que seja superior; manter 1Eu3G6K como alternativa histórica em inventário. Não alterar aprovação/status.

## Atribuição afiliada — limite de evidência

Os relatórios de validação não incluem o relatório de comissões/conversões por link do painel de afiliados. A query string apresenta refs diferentes, mas não decodifica nem prova a comissão efetivamente creditada. Para eleger um vencedor é necessário comparar, no painel oficial, a atribuição/conversão por cada shortlink ou obter do programa afiliado um relatório que associe cada ref ao link/campanha e às comissões.

## Ações executadas

1. Lidos os registros 148, 204, 203 e 214 do inventário histórico.
2. Conferidos os quatro resultados no CSV do run 49366190083.
3. Consultados os registros PAP de staging e seus metadados.
4. Confirmado que os posts 472, 131 e 103 estão em trash; post 90 está em draft.
5. Preservados os quatro shortlinks e todos os registros; nenhuma mutação no WordPress foi feita.

## Próxima etapa bloqueada por evidência externa

Obter do painel de afiliados o relatório de cliques/conversões/comissão por shortlink/ref para os quatro links. Até lá, não remover aliases, não trocar o link PAP e não declarar a deduplicação comercial concluída.

## Segurança

PAP continua sendo a fonte oficial. Todos os registros consultados permanecem fora da publicação pública; o gate de aprovação continua falso nos posts citados. Produção não foi alterada.
