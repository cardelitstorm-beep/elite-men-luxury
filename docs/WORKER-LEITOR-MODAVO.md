# MODAVO CORE — Worker leitor de links

## Estado
Código preparado; ainda não publicado. A fila é importada de `data/inventory/fila_unica_leitura.json`.

## Endpoints
- `GET /api/reader/status`: mostra tamanho da fila e configuração.
- `POST /api/reader/run`: processa sequencialmente um lote de 1 a 5 links.

Exemplo de corpo:
```json
{ "cursor": 0, "batch_size": 3 }
```
Enviar cabeçalho `Authorization: Bearer <READER_TOKEN>`.

## Regras de leitura
- Segue no máximo 8 redirecionamentos HTTPS e só aceita hosts explícitos do Mercado Livre e `meli.la`.
- Não usa proxy, browser fingerprinting, CAPTCHA solver ou tentativa de contornar bloqueios.
- HTTP 403, 429 e 451 são registrados como `BLOQUEIO`.
- MLB só é extraído da URL final efetivamente observada; não usa IDs inferidos de imagem ou sequência.
- Consulta `https://api.mercadolibre.com/items/{MLB}` apenas após resolução.
- Retorna apenas campos públicos úteis: título, preço, quantidade disponível, status, vendedor, miniatura, imagens, permalink e atualização.
- Não valida comissão, atribuição afiliada, reputação do vendedor nem garantia.

## Persistência
Se a variável de ambiente `RESULTS_KV` estiver vinculada a um namespace KV, cada resultado é salvo com chave `read:{source_id}`. Sem KV, os resultados são retornados na resposta HTTP e não ficam persistidos pelo Worker.

## Configuração antes de qualquer deploy
1. Criar um namespace KV no Cloudflare e vinculá-lo como `RESULTS_KV` no `wrangler.jsonc`.
2. Configurar o segredo `READER_TOKEN` com valor forte e privado usando Wrangler.
3. Revisar hosts de redirecionamento e limites.
4. Executar primeiro com `batch_size: 1` em ambiente controlado.
5. Só então considerar deploy, mediante autorização explícita.

## Limites conhecidos
- A lista importada é um snapshot de build. Mudanças na fila exigem novo build/deploy.
- KV guarda os resultados por registro; não reescreve o JSON versionado da fila no GitHub.
- O Mercado Livre pode responder com bloqueio, erro transitório ou dados indisponíveis. O Worker registra o estado sem contornar controles.
- A lista pública `2DAvARU` permanece fora desta fila e exige fluxo próprio de extração.
