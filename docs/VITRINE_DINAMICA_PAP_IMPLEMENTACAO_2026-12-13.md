# Vitrine dinâmica PAP — implementação inicial

Data: 13/12/2026  
Branch: `modavo-rebrand`  
Site alvo para validação: staging WordPress ID `259724115`

## Problema confirmado

A Home (página 6) contém o shortcode estático do PAP com uma lista explícita de 29 IDs. Isso impede que a vitrine acompanhe automaticamente novos produtos elegíveis.

O status WordPress `publish` não é suficiente para decidir exposição comercial: a auditoria atual identifica zero aprovações definitivas entre os 29 publicados tecnicamente.

## Solução preparada

Foi criado o plugin `modavo-pap-dynamic-showcase` (v0.1.0), que:

1. Consulta o CPT `papafpro_product` no momento da renderização.
2. Inclui somente registros com status `publish` e meta interna `_modavo_publicacao_aprovada = 1`.
3. Disponibiliza uma caixa de aprovação manual no editor do produto PAP.
4. Delega a renderização dos cartões ao shortcode nativo `papafpro_produtos`, sem criar catálogo paralelo.
5. Exibe uma mensagem neutra quando não há produtos aprovados.
6. Não altera status, preço, comissão, link afiliado ou conteúdo dos produtos.

A aprovação é deliberadamente independente do status técnico WordPress. O checkbox só deve ser marcado após a verificação dos critérios comerciais MODAVO.

## Validação executada

- Sintaxe PHP: `php -l` — sem erros.
- Código commitado na branch `modavo-rebrand`.
- Workflow de empacotamento ZIP adicionado ao repositório.
- Plugin ainda **não instalado nem ativado** no WordPress.
- Home ainda **não alterada**; o shortcode atual permanece intacto.
- Nenhum produto foi aprovado ou teve status alterado.
- Coming Soon permanece intacto.

## Critérios obrigatórios antes da troca na Home

1. Empacotar o plugin em ZIP instalável e validar a integridade do pacote.
2. Instalar/ativar somente no staging e confirmar a caixa de aprovação no editor PAP.
3. Testar que zero produtos aprovados gera estado vazio sem erro PHP.
4. Aprovar apenas um produto de teste explicitamente autorizado e confirmar que somente ele aparece.
5. Desmarcar a aprovação e confirmar remoção imediata da vitrine.
6. Confirmar que a saída usa o shortcode PAP original, sem catálogo ou cards paralelos.
7. Só então substituir o shortcode fixo da Home por `[modavo_pap_vitrine colunas="4" limite="24"]`.
8. Verificar desktop/mobile e manter Coming Soon até autorização de lançamento.

## Regra de segurança

Não marcar nenhum dos 29 produtos atuais como aprovado automaticamente. A auditoria disponível registra zero aprovação comercial definitiva. Produtos com pendência permanecem fora da nova vitrine até validação documental individual.
