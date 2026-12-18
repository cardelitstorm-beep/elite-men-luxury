# MODAVO — Etapa 7: automação recorrente

Data da verificação: 2026-12-13

## Estado confirmado

A etapa 7 **não está concluída para produção**.

O workflow `.github/workflows/pap-audit-tests.yml` executa testes e compilação em eventos de push e pull request. Ele não possui `schedule` nem `workflow_dispatch`, e não coleta dados do PAP.

O pipeline `scripts/pipeline_pap.py` recebe um snapshot JSON já obtido por sessão autenticada. Ele não autentica, não faz chamadas ao PAP e não recupera credenciais.

A integração GitHub disponível nesta execução permite ler e gravar arquivos e consultar execuções, mas não disponibiliza operações para configurar GitHub Actions Secrets. Não foi possível comprovar um mecanismo de credencial de serviço protegido para o coletor. Nenhuma credencial deve ser enviada no chat ou gravada no repositório.

## O que está pronto

- Auditor de snapshot PAP em modo somente leitura.
- Pipeline local: snapshot -> auditoria -> conciliação por URL afiliada exata -> histórico JSONL.
- Testes automatizados de lógica e invariantes de segurança.
- Workflow CI para testes e compilação.

## Bloqueios para ativação recorrente

1. Definir uma credencial de serviço de menor privilégio, armazenada em um cofre de segredos suportado.
2. Implementar e testar o coletor autenticado com paginação, captura de metadados e tratamento de expiração/rotação de credencial.
3. Persistir snapshots, relatórios e histórico em armazenamento durável, com retenção e controle de acesso.
4. Só então adicionar agendamento e alertas, após validar uma execução ponta a ponta em ambiente controlado.

## Critérios de aceite

- Coleta autenticada reproduzível dos registros PAP, com paginação e contagem reconciliada.
- Nenhum segredo em código, logs, artefatos públicos ou histórico.
- Falha de autenticação, página ausente ou divergência interrompe a execução com estado explícito; não gera aprovação.
- Reexecução idempotente para a mesma entrada; histórico de execução separado e verificável.
- Conciliação conserva URLs ambíguas e registros sem correspondência como pendências.
- Nenhuma alteração de status, conteúdo, metadados, flag de aprovação, vitrine ou lixeira no PAP.
- Nenhum produto é aprovado ou publicado automaticamente.

## Decisão operacional

Manter a automação recorrente **desativada** até que os quatro bloqueios sejam resolvidos e os critérios de aceite sejam demonstrados. A PR permanece em rascunho e sem merge; não executar deploy.
