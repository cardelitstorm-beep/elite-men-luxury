# Vitrine dinâmica PAP — implementação e validação

Data: 13/12/2026  
Branch: `modavo-rebrand`  
Site alvo: staging WordPress ID `259724115`

## Problema confirmado

A Home (página 6) contém shortcode estático do PAP com 29 IDs. Isso impede a atualização automática da vitrine quando novos produtos elegíveis forem aprovados.

O status WordPress `publish` não equivale a aprovação comercial. A auditoria disponível registra zero aprovações comerciais definitivas entre os 29 produtos publicados tecnicamente.

## Implementação atual

Plugin `modavo-pap-dynamic-showcase`, versão **0.2.1**, instalado e ativo no staging.

- Consulta o CPT `papafpro_product` na renderização.
- Produção: somente status `publish` e meta interna `_modavo_publicacao_aprovada = 1`.
- Usa o shortcode nativo `papafpro_produtos` para renderizar os cartões; não cria catálogo paralelo.
- Exibe mensagem neutra quando não há produtos elegíveis.
- A meta de liberação é editável somente no contexto autenticado de edição.
- Prévia técnica opcional: `[modavo_pap_vitrine modo_teste="1" teste_id="141"]`. Só editores autorizados podem usá-la; consulta um único PAP explicitamente indicado, inclusive se estiver em rascunho.
- A prévia técnica não altera status e não representa aprovação comercial.

## Validações executadas

- `php -l`: sem erros de sintaxe na versão 0.2.1.
- ZIP instalável criado e instalado no staging; WordPress confirmou versão 0.2.1 ativa.
- Meta interna de liberação foi gravada e lida de volta no PAP 141; depois foi redefinida para `false`.
- PAP 141 permanece `draft`; não houve mudança de status.
- Página técnica 554 permanece `draft`, com shortcode de produção e sem publicação.
- Home 6 permanece `publish` com o shortcode fixo original de 29 IDs; não foi modificada.
- Coming Soon não foi alterado.
- Nenhum produto foi aprovado comercialmente, publicado, despublicado, restaurado ou excluído.

## Limitação ainda aberta

A leitura autenticada da página técnica privada não devolveu o HTML renderizado do shortcode. Portanto, a seleção de um cartão no teste positivo ainda não foi confirmada visualmente/por HTML final. A instalação e a gravação da flag estão comprovadas; a renderização positiva ponta a ponta permanece pendente.

## Critérios antes de trocar a Home

1. Confirmar a renderização de um único cartão em prévia autenticada.
2. Confirmar que retirar a flag remove o cartão.
3. Confirmar que a consulta de produção ignora rascunhos e produtos sem flag.
4. Só depois substituir o shortcode fixo da Home por `[modavo_pap_vitrine colunas="4" limite="24"]`.
5. Validar desktop/mobile e manter Coming Soon até autorização expressa de lançamento.

## Regra de segurança

Não marcar os 29 produtos publicados como aprovados automaticamente. Produtos com pendências comerciais permanecem fora da vitrine até validação individual documentada.
