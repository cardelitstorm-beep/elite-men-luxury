# Etapa 4 — Histórico de execuções do PAP

## Contrato implementado

O script `scripts/registrar_execucao_pap.py` registra cada execução do auditor em JSON Lines (um evento por linha), com:

- identificador único da execução;
- timestamp UTC;
- SHA-256 do snapshot bruto e do resultado da auditoria;
- quantidade de itens no snapshot e efetivamente auditados;
- contagem de pendências e itens elegíveis apenas para revisão humana;
- marcações explícitas de somente leitura e de não aprovação/publicação.

O arquivo de histórico é aberto em modo append, com permissão inicial restrita ao proprietário (0600), e recebe `fsync` após a gravação. O conteúdo anterior não é substituído.

## Uso

```bash
python scripts/auditar_snapshot_pap.py snapshot-pap.json > auditoria-pap.json
python scripts/registrar_execucao_pap.py snapshot-pap.json auditoria-pap.json
```

Para escolher outro destino:

```bash
python scripts/registrar_execucao_pap.py snapshot-pap.json auditoria-pap.json --history history/execucoes-pap.jsonl
```

## Limites

- Este componente registra histórico localmente; não cria sozinho armazenamento remoto durável nem agenda execuções.
- O coletor autenticado recorrente ainda precisa chamar o auditor e, em seguida, este registrador.
- Para auditoria histórica resistente à alteração, o JSONL deve ser enviado a armazenamento versionado/restrito ou artefato de execução com retenção definida. SHA-256 detecta divergências quando comparado a uma cópia confiável; não impede adulteração do próprio arquivo.
- Nenhuma credencial é armazenada neste componente.
- Nenhum dado ou status do PAP é alterado.
