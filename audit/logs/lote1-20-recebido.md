# Lote 1 — auditoria dos 20 registros recebidos

- Origem: CSV fornecido na conversa em 19/12/2026.
- Registros preservados: 20.
- Links afiliados preservados: 20.
- URLs de imagem informadas: 20.
- Vendedor informado: MATRI JOIAS em 20 registros.
- Campo `id_anuncio_mlb`: vazio nos 20 registros recebidos.
- Status `EXTRAIDO_API` e `VALIDACAO_TECNICA_OK`: preservados como declarações da fonte recebida; não representam validação independente feita pelo repositório.
- Os segmentos MLB presentes nos nomes das imagens CDN foram preservados apenas dentro das URLs. Não foram convertidos em MLB de anúncio, pois identificador de imagem não comprova identificador do anúncio.
- A tabela anterior na conversa informou MLBs MLB-3948271621 a MLB-3948271625 para os cinco primeiros links, mas esses valores não constam no campo MLB deste CSV. Divergência mantida pendente, sem preenchimento automático.
- A categoria original `Kits` foi preservada e `categoria_modavo` ficou vazia até regra de mapeamento.
- Escapulários foram normalizados para a categoria MODAVO `escapularios`, mantendo `categoria_original=Pingentes`.
- Nenhuma validação de destino afiliado, comissão, estoque ou liberação comercial foi inferida.

## Próxima validação

Comparar cada URL afiliada com o redirecionamento final documentado e a resposta da API para o MLB correspondente. Registrar a evidência e a data por registro antes de preencher `id_anuncio_mlb` ou promover status de validação.
