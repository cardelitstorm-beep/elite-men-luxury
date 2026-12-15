# MODAVO

Operação digital MODAVO de curadoria de joias masculinas e afiliados.

## Arquitetura oficial

**PAP → coleta verificável → validação → aprovação explícita → vitrine.**

- **PAP Afiliados Pro** é a única fonte oficial dos registros e dados comerciais dos produtos.
- **GitHub** versiona código, regras, testes, contratos de integração, snapshots minimizados e evidências. GitHub não substitui o PAP como cadastro comercial.
- **MODAVO** coordena a coleta, validação e apresentação. Não inventa nem completa dados ausentes.
- **Vitrine** consome somente dados derivados de registros PAP cuja aprovação tenha sido verificada.
- **Legado** é preservado em quarentena documental/técnica; não controla o catálogo ativo.

## Regras de sincronização

1. Não usar `inventario.csv`, planilhas antigas, JSON manual ou histórico de branches como fonte oficial de produto, preço, vendedor, comissão, estoque ou aprovação.
2. Esses arquivos podem servir como referência histórica e fila de reconciliação, sempre identificados como não autoritativos e revalidados contra o PAP.
3. Todo registro operacional deve carregar o ID PAP e evidência de leitura. Não reconciliar por título isolado.
4. A exportação pública deve ser gerada somente a partir de uma leitura PAP verificável e de aprovação explícita `_modavo_publicacao_aprovada = 1`.
5. Ausência, erro de leitura, campo não exposto ou divergência significa pendência/bloqueio — nunca aprovação implícita.
6. Nenhum workflow pode criar, atualizar, restaurar, excluir, aprovar ou publicar produtos PAP sem uma autorização específica e um plano de rollback.
7. CI verde comprova os testes do código; não prova que o site ao vivo está sincronizado.
8. Nunca armazenar tokens, cookies, senhas ou credenciais no Git.

## Estado de referência do PAP

Leitura ao vivo do staging WordPress site ID `259724115`, tipo `papafpro_product`:

- 32 registros em status `draft`.
- 154 registros em `trash`.
- 0 registros retornados em `publish` na consulta atual.
- Total reconciliado nessas duas consultas: 186 registros.
- A lixeira é histórico preservado, não fila automática de restauração.
- A consulta não autoriza alterar status nem aprovar qualquer produto.

Este é um snapshot operacional e precisa ser atualizado por nova leitura autenticada; não é uma contagem permanente.

## Estado técnico observado no WordPress

- PAP Afiliados Pro: 2.7.1, ativo.
- MODAVO — Resolvedor Mercado Livre para PAP: 0.4.1, ativo.
- MODAVO — Vitrine Dinâmica PAP: 0.2.6, ativo.
- MODAVO — Dark Gold Storefront: 0.1.4, ativo.
- MODAVO — Integração SEO Individual do PAP: 1.0.0, ativo.

Não instalar, desativar, atualizar ou substituir plugins por causa desta migração. Verificar a paridade do código-fonte antes de qualquer mudança.

## Repositórios e responsabilidades

| Repositório | Papel |
|---|---|
| `cardelitstorm-beep/elite-men-luxury` | Aplicação da vitrine, regras de catálogo e workflows existentes; nome técnico legado ainda pendente de renomeação coordenada |
| `cardelitstorm-beep/modavo` | Diagnóstico/importador de URLs do Mercado Livre em dry-run; não é o resolvedor ativo instalado |
| `cardelitstorm-beep/Modavo-audit-private` | Auditoria PAP, testes, evidências e documentação técnica |

Não criar um quarto repositório para contornar a migração. Preservar histórico, branches, PRs e links até revisar dependências e planejar a renomeação do repositório legado.

## Bloqueio de sincronização identificado

O WordPress reporta o resolvedor instalado na versão 0.4.1 e no diretório `elite-men-luxury-deploy-modavo-ml-pap-resolver/modavo-ml-pap-resolver`. O arquivo de resolvedor encontrado na branch `main` do repositório da vitrine declara versão 0.2.0 e está em outro caminho. Portanto, o código do resolvedor ativo ainda **não está comprovadamente sincronizado** com o GitHub.

O repositório `modavo` contém outro plugin, Importador MODAVO 0.1.1, explicitamente dry-run e sem gravação no PAP. Não confundir os dois plugins.

Até recuperar e comparar o pacote exato 0.4.1 instalado, não substituir, renomear ou implantar o resolvedor. O status do plugin no WordPress não prova que o código do repositório é idêntico.

## Contrato de liberação

Um produto só pode chegar à vitrine quando houver:

- ID e registro PAP confirmado;
- dados comerciais atuais lidos da fonte autorizada;
- link afiliado e identidade do anúncio verificados;
- preço, vendedor, comissão e demais critérios obrigatórios comprovados;
- imagem utilizável confirmada;
- aprovação explícita no PAP;
- evidência versionada/referenciada no GitHub;
- teste da regra de bloqueio e conferência de que o feed público contém apenas aprovados.

O feed público permanece vazio quando não há exportação PAP verificável com aprovação. Não preencher manualmente para atingir metas de quantidade.

## Próximas etapas obrigatórias

1. Recuperar o pacote exato do resolvedor 0.4.1 instalado e compará-lo com todos os arquivos/branches acessíveis no GitHub.
2. Consolidar o auditor PAP em uma implementação canônica, sem mesclar PRs sobrepostas automaticamente.
3. Executar duas leituras completas somente GET do PAP e reconciliar IDs/status.
4. Mapear vendedor e comissão pela implementação oficial do PAP 2.7.1; manter não verificável até haver prova.
5. Definir um único workflow de exportação PAP → validação → artefato de vitrine, com bloqueio fail-closed.
6. Após dependências verificadas, renomear o repositório `elite-men-luxury` para um slug MODAVO e revisar Actions, Pages/Cloudflare, webhooks, secrets, badges, links e integrações.
7. Manter o repositório antigo redirecionado pelo GitHub; não apagar o histórico nem o repositório.

Consulte `docs/contrato-sincronizacao-pap-github.md` para evidências, divergências e critérios de aceite.


## Identidade visual oficial MODAVO

- Marca comercial: **MODAVO**. “ELITE MEN LUXURY” permanece apenas como identificador histórico do repositório/infraestrutura até uma renomeação coordenada; não é nome de vitrine.
- Paleta aprovada: preto profundo (`#0B0B0C`), preto quente (`#141312`), dourado (`#C5A15D`), dourado claro (`#EAD8AD`) e texto marfim (`#F8F5EF`).
- Wordmark e monograma usam dourado sobre preto. Não usar a proposta azul metálica como identidade desta vitrine.
- A página estática e o bundle `public/` devem permanecer idênticos e usar o favicon SVG versionado.
- A identidade visual não altera o contrato de dados: o feed continua derivado do PAP e bloqueado sem aprovação explícita verificada.
- Registro técnico e evidências da aplicação no staging: [`docs/identidade-visual-modavo.md`](docs/identidade-visual-modavo.md).
