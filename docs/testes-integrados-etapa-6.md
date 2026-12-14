# Etapa 6 — testes integrados, idempotência e recuperação

## Cobertura adicionada

- Conciliação exclusivamente por URL afiliada exata; título semelhante não é prova de vínculo.
- URL repetida no inventário é classificada como ambígua e não recebe associação automática.
- IDs PAP duplicados no mesmo snapshot permanecem pendentes.
- Reexecução com as mesmas entradas mantém os relatórios de auditoria e conciliação byte a byte; o histórico registra cada execução separadamente, com novo run_id.
- Snapshot JSON inválido interrompe o fluxo antes de criar relatórios ou histórico.
- Inventário ausente interrompe o fluxo sem criar saídas parciais.

## Semântica de idempotência

Os relatórios derivados são determinísticos para entradas iguais. O histórico é append-only por desenho: cada execução efetiva cria um evento próprio, mesmo que o conteúdo de entrada seja idêntico. Isso preserva rastreabilidade, mas não equivale a um armazenamento imutável ou a uma garantia contra edição do arquivo local.

## Recuperação e segurança

Falhas de leitura/parse são fail-closed: não há tentativa de adivinhar campos, vincular por título, aprovar ou atualizar registros. A conciliação não altera inventario.csv, auditoria.csv nem o PAP. Não há escrita de status, publicação, restauração ou exclusão.

## Limites ainda pendentes

Estes testes exercitam fixtures controladas e o pipeline de integração. Não equivalem a uma execução completa contra snapshot ao vivo dos 29 registros PAP nem comprovam o coletor recorrente autenticado. A etapa operacional depende de fornecer snapshot autenticado e de configurar armazenamento/credencial seguros fora do repositório.
