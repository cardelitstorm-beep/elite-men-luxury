# Diagnóstico da gravação de preço no PAP — 14/12/2026

## Evidência direta no WordPress/PAP

Site: `259724115`  
Tipo: `papafpro_product`  
Leitura: WordPress.com conectado, `context=edit`.  
Escopo: somente leitura; nenhum produto foi alterado.

A consulta individual do produto PAP ID 61 retornou:

- `papafpro_affiliate_price`: string vazia.
- `papafpro_affiliate_link`: preenchido.
- `papafpro_marketplace`: `mercadolivre`.
- `_modavo_publicacao_aprovada`: `false`.
- O conteúdo HTML contém `R$ 152,00`.

O produto PAP ID 62 também retornou `papafpro_affiliate_price` vazio. A auditoria consolidada dos 29 produtos publicados registrou o mesmo problema em 29/29 itens: preço no conteúdo, mas campo estruturado vazio.

## Evidência no código histórico disponível

O arquivo histórico `wordpress-plugin/modavo-ml-pap-resolver/modavo-ml-pap-resolver.php`, recuperado da branch principal do repositório, declara versão 0.2.0.

Nesse código, o resolvedor extrai um valor de preço para `$result['price']` e o acrescenta ao HTML de `post_content` como “Preço observado”. A função `save_draft()` cria o produto e grava alguns metadados internos MODAVO, mas não chama `update_post_meta()` para a chave nativa `papafpro_affiliate_price`.

**Limite da evidência:** o WordPress informa que a versão instalada do resolvedor é 0.3.1. O arquivo 0.2.0 não prova o comportamento exato da versão 0.3.1. O PHP instalado dessa versão ainda precisa ser recuperado antes de uma correção de produção.

## Contrato obrigatório para a correção

1. Recuperar e revisar o código exato da versão instalada antes de substituir qualquer arquivo.
2. Confirmar a chave e o formato aceitos pelo PAP para `papafpro_affiliate_price` (a chave aparece na leitura autenticada do meta, mas o formato de escrita ainda precisa ser testado).
3. Normalizar o preço para o formato esperado pelo PAP, sem usar texto localizado como `R$ 152,00` se o campo exigir valor decimal canônico.
4. Gravar o preço no campo nativo usando a API de metadados do WordPress, sem depender do conteúdo ou excerpt.
5. Relê-lo imediatamente após a gravação e comparar o valor normalizado. Se não houver igualdade, interromper e registrar falha.
6. Não inventar nem copiar preço quando a extração estiver ausente, ambígua ou sem confirmação de origem/atualidade.
7. Manter o produto em rascunho no fluxo de importação. Não aprovar, publicar, restaurar, excluir nem alterar os 29 produtos existentes.
8. Garantir idempotência: reprocessar o mesmo item não pode criar duplicata nem alterar campos não relacionados.
9. Adicionar testes para preço válido, preço ausente, formato inválido, falha de gravação, falha de releitura e reexecução idempotente.

## Próximo passo técnico

A correção de código deve ficar bloqueada até recuperar o PHP exato do resolvedor 0.3.1 e confirmar o contrato de escrita do PAP. O teste de regressão adicionado à suíte do auditor reproduz o caso observado no produto 61 e exige que o preço no conteúdo continue separado do preço nativo.

## Segurança e implantação

Esta documentação e os testes são alterações de desenvolvimento no GitHub. Não alteram o WordPress/PAP. A PR permanece em rascunho; sem merge e sem deploy.
