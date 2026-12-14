# MODAVO — Configuração segura de segredo e persistência

Status: preparação documentada; configuração operacional ainda depende de ação no painel do provedor.

## 1. Segredo — nunca no repositório

Configurar manualmente em GitHub:
Repository -> Settings -> Secrets and variables -> Actions -> New repository secret.

Nome reservado para o futuro coletor:
- `PAP_READONLY_CREDENTIAL`

O valor deve ser uma credencial técnica de menor privilégio, somente leitura, emitida pelo PAP/WordPress para este uso. Não reutilizar senha pessoal, cookie de sessão ou token administrativo. Não enviar o valor pelo ChatGPT, issue, commit, arquivo .env versionado ou log.

**Não criar o secret enquanto não houver uma credencial de serviço válida e documentada.** A integração disponível nesta sessão não tem operação para gravar GitHub Actions Secrets; não afirmar que o segredo foi configurado.

## 2. Persistência — separar dados e código

O repositório `cardelitstorm-beep/elite-men-luxury` está público. Portanto, não gravar snapshots PAP, credenciais, relatórios com dados operacionais ou histórico de execução em commits desse repositório.

Destino de produção recomendado:
- armazenamento privado de objetos (por exemplo, bucket S3/R2/Azure Blob privado);
- criptografia em trânsito e em repouso;
- identidade de serviço restrita a gravar/ler apenas o prefixo MODAVO;
- versionamento e retenção configurados;
- logs sem tokens, cookies ou cabeçalhos de autenticação.

Variáveis reservadas para integração futura:
- `MODAVO_AUDIT_STORAGE_URL`
- `MODAVO_AUDIT_STORAGE_CREDENTIAL`

Esses nomes são um contrato de configuração, não secrets já existentes.

## 3. Estrutura de cada execução

Cada execução deve gravar um diretório imutável identificado por UUID:
- `snapshot-redacted.json` — somente campos necessários, sem credenciais;
- `audit.json` — resultado do auditor;
- `reconciliation.json` — conciliação por URL exata;
- `manifest.json` — UUID, timestamp UTC, SHA-256, versão do auditor, contagens e resultado;
- `status.json` — sucesso/falha e motivo sanitizado.

Não sobrescrever execuções anteriores. Uma repetição da mesma entrada recebe novo UUID e conserva o mesmo hash de entrada. Falhas de autenticação, paginação ou integridade devem ser registradas como falha, sem classificar produto como aprovado.

## 4. Próximos passos de ativação

1. Emitir credencial PAP/WordPress de somente leitura e confirmar escopos/expiração.
2. Criar o secret `PAP_READONLY_CREDENTIAL diretamente nas configurações do GitHub.
3. Escolher e provisionar o armazenamento privado; criar as duas variáveis/segredos de armazenamento.
4. Implementar o adaptador de coleta e gravação para o provedor escolhido.
5. Executar teste controlado de ponta a ponta e verificar que logs/artefatos não contêm segredos.
6. Só então habilitar agenda recorrente.

## 5. Travas permanentes

O coletor e o auditor permanecem read-only. Não alterar status, conteúdo, metadados, flags de aprovação, vitrine ou lixeira. Não aprovar nem publicar produtos. PR #14 continua sem merge; nenhum deploy é autorizado por este documento.
