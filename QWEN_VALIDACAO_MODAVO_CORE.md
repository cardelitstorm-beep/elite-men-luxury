# QWEN — VALIDAR E CORRIGIR MODAVO CORE SEED

**Arquivo para auditoria:** `modavo_core_seed.json`  
**Fonte primária:** `inventario.csv` na branch `main` do repositório `cardelitstorm-beep/elite-men-luxury`

JSON: https://github.com/cardelitstorm-beep/elite-men-luxury/blob/main/modavo_core_seed.json  
CSV: https://github.com/cardelitstorm-beep/elite-men-luxury/blob/main/inventario.csv

## Solicitação

Faça uma auditoria independente, linha por linha, do JSON seed contra o CSV fonte. Não aceite métricas de relatórios anteriores sem recalculá-las diretamente nos arquivos.

### Corrigir todos os erros identificados

1. Validar JSON sintaticamente e a consistência do schema.
2. Recalcular totais reais de linhas, produtos, ofertas, duplicidades, pap_id, status e exclusões a partir do CSV.
3. Preservar TODOS os registros e os campos originais em source_archive. Nenhum dado deve ser apagado.
4. Conferir que cada registro elegível do CSV possui mapeamento para oferta, e que registros duplicados consolidados são preservados sem serem tratados como oferta ativa independente.
5. Validar integridade referencial: cada offer.product_id aponta para produto existente; marketplace e seller referenciados são consistentes.
6. Validar unicidade e estabilidade dos IDs. Não usar título sozinho como chave de identidade sem regras de deduplicação documentadas.
7. Preservar id_link original, inclusive formatos como `059/124`; não transformar a referência original destrutivamente. IDs derivados devem ser explicitamente provisórios.
8. Preservar os  pap_id numéricos e pap_status exatamente conforme CSV; não presumir aprovação PAP.
9. Validar parsing de preço e comissão. Comissão textual/histórica deve permanecer no campo raw; valores numéricos derivados devem ser null quando parsing for ambíguo. Não converter comissões pendentes em confirmadas.
10. Verificar status: mapeamentos de `excluido comercial`, `duplicado consolidado`, `liberado para teste`, `em análise` e `triagem comercial positiva` devem ser coerentes e manter o status original.
11. Não inventar MLB IDs, URLs afiliadas, imagens, categorias, vendedor ou datas. Só derivar MLB ID quando o dado explícito na observação for inequivocamente validado; preservar o texto original.
12. Verificar os dois registros sem título. Não criar identidade de produto definitiva; marcar como pendência de reconciliação.
13. Verificar histórico de preço: não inventar timestamp. Distinguir valor histórico de preço atual e deixar timestamp nulo se não houver evidência.
14. Identificar quaisquer outros erros, perda de dados, duplicação indevida ou decisões de normalização que alterem o significado da fonte.

## Entregáveis obrigatórios

- Diagnóstico com evidências e contagens recalculadas.
- Lista detalhada dos erros encontrados.
- JSON corrigido completo, não apenas trechos ou exemplos.
- Relatório de reconciliação CSV → JSON indicando cada linha fonte e seu destino.
- Lista explícita de pendências que não podem ser resolvidas sem fonte externa ou confirmação humana.
- Resumo de mudanças comparando o JSON recebido e o JSON corrigido.

**Regra absoluta:** não declarar que o arquivo está corrigido sem entregar o JSON corrigido integral e sem demonstrar a reconciliação. Se não conseguir acessar o GitHub, solicite que o usuário anexe os dois arquivos.