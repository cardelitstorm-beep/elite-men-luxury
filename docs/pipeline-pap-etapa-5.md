# Etapa 5 — Integração do snapshot, auditoria e conciliação

## Fluxo implementado

```
Snapshot PAP obtido por sessão autenticada
        |
        v
scripts/pipeline_pap.py
        |
        +--> scripts/auditar_snapshot_pap.py
        |        |
        |        +--> build/pap-pipeline/auditoria-pap.json
        |
        +--> conciliação por URL afiliada exata
        |        |
        |        +--> build/pap-pipeline/conciliacao-pap-inventario.json
        |
        +--> scripts/registrar_execucao_pap.py
                 |
                 +--> history/execucoes-pap.jsonl
```

## Regra de conciliação

A ligação PAP↔inventário ocorre somente por URL afiliada exata, após remover apenas a barra final. Não há associação por título, aproximação textual ou inferência. URL duplicada no inventário é marcada como ambígua e não é conciliada automaticamente.

O resultado mantém separados o status do PAP e o status do inventário. Um vínculo não confirma preço, comissão, vendedor, estoque ou elegibilidade comercial.

## Uso

```bash
python scripts/pipeline_pap.py snapshot-pap.json --inventory inventario.csv
```

O comando gera dois relatórios JSON e acrescenta um evento ao histórico. Os arquivos de entrada permanecem intactos.

## Limitação operacional

Esta etapa integra os artefatos recebidos; não implementa a captura autenticada do PAP. O ambiente de execução ainda precisa fornecer um snapshot completo obtido por conexão autenticada. O pipeline falha se o snapshot ou CSV não puder ser lido, se faltarem colunas obrigatórias ou se o JSON estiver inválido.

Nenhum dado/status do PAP ou do inventário é alterado; não aprova, publica, restaura ou exclui produtos.
