# MODAVO — Configuração segura de segredo e persistência

Status: preparação documentada; configuração operacional ainda depende de ação no painel do provedor.

## 1. Segredo — nunca no repositório

Configurar manualmente em GitHub:
Repository -> Settings -> Secrets and variables -> Actions -> New repository secret.

Nome reservado:
- `PAP_READONLY_CREDENTIAL`

O valor deve ser uma credencial técnica de menor privilégio, somente leitura, emitida para este uso. Não reutilizar senha pessoal, cookie de sessão ou token administrativo. Não enviar o valor pelo ChatGPT, issue, commit, arquivo versionado ou log.

Não criar o secret enquanto não houver credencial válida e documentada. A integração disponível nesta sessão não possui operação para gravar GitHub Actions Secrets.

## 2. Persistência — separar dados e código

O repositório `cardelitstorm-beep/elite-men-luxury` é público. Não gravar snapshots PAP, credenciais, relatórios operacionais ou histórico de execução nele.

Destino recomendado: armazenamento privado de objetos (S3/R2/Azure Blob), com criptografia em trânsito e repouso, identidade de serviço de menor privilégio, versionamento e retenção.

Variáveis reservadas:
- `MODAVO_AUDIT_STORAGE_URL`
- `MODAVO_AUDIT_STORAGE_CREDENTIAL`

São nomes de configuração, não secrets já existentes.

## 3. Estrutura por execução

Diretório imutável por UUID:
- `snapshot-redacted.json`
- `audit.json`
- `reconciliation.json`
- `manifest.json` com UUID, timestamp UTC, hashes SHA-256, versão, contagens e resultado
- `status.json` com estado e motivo sanitizado

Não sobrescrever execuções anteriores. Falhas de autenticação, paginação ou integridade interrompem a execução sem aprovar produtos.

## 4. Verificação adicional — autenticação WordPress.com (13/12/2026)

Foi consultado o suporte do WordPress.com para o site 259724115. A resposta não confirmou procedimento oficial para emitir credencial técnica de serviço com privilégio mínimo na REST API, nem confirmou disponibilidade de Application Passwords no ambiente Atomic ou capabilities mínimas para leitura do CPT `papafpro_product` e metadados PAP. Nenhuma alteração foi feita no site.

O suporte precisa confirmar:
- mecanismo de autenticação de serviço suportado no plano/site;
- exposição do CPT e dos metadados necessários na REST API;
- permissões/capabilities mínimas para leitura;
- política de expiração e revogação.

## 5. Provisionamento privado — ação externa necessária

Como o repositório de código é público e não há conector de provisionamento de bucket nesta sessão, a alternativa inicial mais simples é criar um repositório privado separado para os dados de auditoria. Não reutilizar o repositório público de código. Após a criação, confirmar que a integração GitHub tem acesso antes de gravar qualquer arquivo.

Alternativamente, provisionar bucket privado em provedor de objetos e fornecer apenas o identificador/endpoint não secreto. A credencial de armazenamento deve ser cadastrada diretamente no cofre de segredos.

## 6. Ativação

1. Confirmar com o suporte WordPress.com a credencial de serviço somente leitura.
2. Criar `PAP_READONLY_CREDENTIAL` diretamente nas configurações do GitHub.
3. Criar o repositório privado de auditoria ou bucket privado e cadastrar credenciais no cofre.
4. Implementar adaptadores de coleta e persistência.
5. Testar ponta a ponta, inclusive recuperação e ausência de segredos em logs/artefatos.
6. Só então habilitar agenda recorrente.

## 7. Travas permanentes

Coletor e auditor read-only. Não alterar status, conteúdo, metadados, flags de aprovação, vitrine ou lixeira. Não aprovar nem publicar produtos. PR #14 continua sem merge; nenhum deploy é autorizado.
