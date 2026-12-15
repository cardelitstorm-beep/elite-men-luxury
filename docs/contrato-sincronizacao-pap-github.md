# Contrato operacional de sincronização MODAVO ↔ PAP ↔ GitHub

Data da leitura ao vivo: 14/12/2026.

## 1. Autoridade dos sistemas

| Sistema | Autoridade |
|---|---|
| PAP Afiliados Pro | Registro mestre dos produtos e dados comerciais |
| GitHub | Código, regras, testes, evidências, snapshots e histórico de alterações |
| MODAVO | Orquestração da coleta, validação, aprovação e apresentação |
| Feed da vitrine | Projeção derivada do PAP; nunca cadastro independente |

A regra de fluxo é PAP → coleta verificável → validação → aprovação explícita → vitrine. GitHub não é banco mestre de produtos.

## 2. Evidência ao vivo do PAP

Site WordPress staging: `259724115` / `selfless-hologram-tastemaker.wpcomstaging.com`.

O tipo `papafpro_product` está registrado e disponível no contrato de conteúdo REST, com suporte a título, editor, imagem destacada, excerpt e custom fields.

Leitura atual:
- `draft`: 32 registros, todos retornados na consulta de status não-lixeira.
- `publish`: 0 registros na consulta atual.
- `trash`: 154 registros, em duas páginas (100 + 54).
- Total reconciliado: 186 registros.
- Não foi feita nenhuma escrita no PAP durante a coleta.

A lixeira contém registros históricos e duplicidades/versões antigas. Não restaurar ou apagar em lote. O fato de estarem na lixeira não os transforma em candidatos ativos.

Exemplo de leitura detalhada: PAP ID 141 está em `draft`, possui preço nativo 30.65, link afiliado preenchido, imagem destacada 383 e `_modavo_publicacao_aprovada=false`. Ele continua rascunho e não está aprovado. A evidência é específica desse registro; não extrapolar para os demais.

## 3. Plugins ativos observados

| Plugin | Versão | Estado |
|---|---:|---|
| PAP Afiliados Pro | 2.7.1 | ativo |
| MODAVO — Resolvedor Mercado Livre para PAP | 0.4.1 | ativo |
| MODAVO — Vitrine Dinâmica PAP | 0.2.6 | ativo |
| MODAVO — Dark Gold Storefront | 0.1.4 | ativo |
| MODAVO — Integração SEO Individual do PAP | 1.0.0 | ativo |

Não alterar plugins como parte desta sincronização.

## 4. Divergência crítica: resolvedor instalado versus GitHub

O WordPress reporta o resolvedor 0.4.1 instalado no caminho:

`elite-men-luxury-deploy-modavo-ml-pap-resolver/modavo-ml-pap-resolver`.

O arquivo encontrado na branch `main` de `cardelitstorm-beep/elite-men-luxury`:

`wordpress-plugin/modavo-ml-pap-resolver/modavo-ml-pap-resolver.php`

declara versão 0.2.0. Não há prova de que esse arquivo seja o código instalado 0.4.1. É uma divergência de proveniência e versionamento que impede declarar sincronização integral.

O repositório separado `cardelitstorm-beep/modavo` contém `modavo-ml-pap-importer` versão 0.1.1, um diagnóstico de URLs em dry-run. Ele não é o resolvedor 0.4.1.

**Bloqueio:** recuperar o ZIP/artefato exato 0.4.1, calcular hash, comparar arquivos e localizar o commit/branch de origem. Até então, não sobrescrever, reinstalar, renomear ou desativar o plugin.

## 5. Divergências de autoridade documental

O README antigo do repositório da vitrine dizia que o inventário CSV era a fonte única dos produtos e links. Essa afirmação está revogada por este contrato: os CSVs e planilhas são referências históricas de trabalho, não autoridade comercial. Todos os dados ativos precisam ser relidos do PAP e validados na origem do anúncio quando aplicável.

O arquivo `catalogo-publico.json` está vazio (`products: []`) e exige aprovação PAP verificada. Manter vazio é o comportamento correto enquanto não houver exportação PAP autenticada e reconciliada.

## 6. Contrato de sincronização de ponta a ponta

1. Coletar o universo PAP com paginação completa e integridade comprovada.
2. Fazer duas leituras completas consecutivas; reconciliar IDs e status.
3. Ler campos nativos e anexos com contexto autorizado. Campo não exposto é `unverifiable`, não ausente.
4. Cruzar com Mercado Livre pelo link afiliado/ID MLB e identidade do anúncio; não pelo título isolado.
5. Validar preço atual, vendedor, comissão, reputação, vendas, origem/envio e imagem conforme política vigente.
6. Emitir relatório de diferenças por ID PAP: `approved`, `pending`, `invalid`, `duplicate`, `unverifiable`.
7. Só considerar aprovado quando `_modavo_publicacao_aprovada = 1` estiver lido no PAP e os demais critérios estiverem satisfeitos.
8. Gerar o feed público como artefato derivado da leitura PAP; nenhum CSV manual alimenta o feed diretamente.
9. Validar que todo item do feed possui ID PAP, aprovação e evidência rastreável.
10. Guardar no GitHub o código, testes, relatório minimizado, data, commit e hash do artefato. Nunca guardar credenciais ou snapshots com dados sensíveis desnecessários.

## 7. Gates de segurança

- Auditoria e sincronização inicial: somente GET no PAP.
- Nenhum publish/unpublish, restore, delete, aprovação ou alteração de metadados sem autorização específica.
- Nenhum merge/deploy automático como consequência de auditoria.
- Falha de autenticação, paginação incompleta, divergência de IDs, campo obrigatório desconhecido ou snapshot instável: interromper o feed e falhar fechado.
- CI verde não equivale a homologação PAP.
- Deploy não equivale a prova de que o runtime usa o mesmo commit.

## 8. Migração da identidade técnica

A marca no WordPress já é MODAVO (`blogname=MODAVO`, descrição comercial MODAVO). A aplicação principal também se identifica como MODAVO no README. O nome técnico do repositório `elite-men-luxury` é legado e pode ser renomeado depois da revisão das dependências.

Não criar um novo repositório nem apagar o antigo para trocar o nome. A renomeação do repositório existente preserva histórico e permite redirecionamentos do GitHub, mas precisa ser coordenada com:
- branches e PRs abertos;
- workflows e referências `uses:`;
- GitHub Pages/Cloudflare e configuração de build;
- secrets e variáveis de ambiente;
- webhooks, deploy keys e integrações;
- badges, links de documentação e URLs gravadas em sistemas externos.

A conexão GitHub disponível nesta sessão permite ler, criar branches, arquivos e PRs, mas não oferece a operação administrativa de renomear o repositório. Portanto, a renomeação do slug ainda não foi executada.

## 9. Critérios de conclusão

A operação só pode ser declarada sincronizada quando:
- pacote instalado do resolvedor tiver origem/commit/hash reconciliados;
- auditor PAP tiver coleta completa, dupla leitura estável e testes de falhas;
- campos de vendedor/comissão tiverem fonte nativa comprovada;
- feed for gerado exclusivamente a partir de PAP e aprovado;
- cada item público tiver ID PAP e evidência verificável;
- workflow GitHub testar o contrato e falhar fechado;
- staging confirmar o resultado sem mutações não autorizadas.

## Estado desta rodada

**Concluído:** leitura ao vivo do tipo PAP, contagens atuais, identificação de plugins ativos, inspeção das árvores dos três repositórios e detecção da divergência de versão/caminho do resolvedor.

**Pendente:** recuperação do pacote 0.4.1, coleta PAP dupla pelo auditor canônico, mapeamento nativo de vendedor/comissão, pipeline automático PAP→feed e renomeação administrativa do repositório.

**Não executado:** nenhuma escrita no PAP, nenhuma mudança de plugin, nenhum restore/delete de produto, nenhum merge e nenhum deploy.


## 10. Evidência adicional do resolvedor 0.4.1 — 15/12/2026

A investigação localizou uma linha de código candidata que corresponde à versão declarada no WordPress:

- PR: https://github.com/cardelitstorm-beep/elite-men-luxury/pull/16
- Branch: `fix/v0.4.1-brl-price-parser`
- Commit da branch: `51bedb176367392c166972191a8b5a2f900770f3`
- Arquivo: `modavo-ml-pap-resolver.php`
- Git blob SHA do arquivo nessa branch: `325ec34f67796889fa8d03a8b7cce471cd2d55a6`
- Versão declarada no cabeçalho: `0.4.1`
- PR permanece aberta e em rascunho; base: `fix/pap-price-native-and-readonly-audit-v0-4`.

O workflow de validação e empacotamento executou no commit acima:
- Run: `49212314908`
- Evento: `pull_request`
- Resultado: `success`
- PHP lint, teste do parser BRL, verificações de segurança PAP, empacotamento e upload do artefato: todos concluídos com sucesso.
- Artefato: `modavo-pap-resolver-installable`, ID `16716638185`, 5.824 bytes.
- Digest informado pelo GitHub Actions: `sha256:9f487ccfdcad1c3bd9a26f9ca4ee553f6e9d99067caf1fbf529c18892e13a5d5`.
- Caminho empacotado: `elite-men-luxury-deploy-modavo-ml-pap-resolver/`.

**Interpretação:** a PR #16 e o artefato provam que existe um pacote 0.4.1 produzido pelo GitHub para essa branch e que seu workflow terminou verde. Ainda não provam que os bytes instalados no WordPress são os mesmos. O digest acima identifica o ZIP do artefato, não o arquivo PHP isolado nem o diretório instalado.

**Bloqueio remanescente:** a conexão WordPress disponível informa versão e caminho do plugin, mas não expõe leitura/transferência do diretório instalado. A API GitHub disponível lista o artefato e seu digest, mas não entrega o ZIP binário nesta sessão. Portanto, não foi possível calcular hash do pacote instalado nem comparar byte a byte.

Até que o pacote instalado seja extraído por um canal autorizado de leitura (por exemplo, download do ZIP instalado pelo administrador do WordPress/hosting ou acesso de arquivos somente leitura), a PR #16 é a melhor candidata de proveniência, não uma identidade confirmada. Não reinstalar, substituir, atualizar, desativar ou renomear o plugin com base apenas nessa correspondência de versão.

## 11. Estado atualizado da sincronização

- **Comprovado:** plugin ativo no WordPress declara 0.4.1 e usa o diretório informado; GitHub possui branch 0.4.1, commit, blob e artefato com digest; workflow dessa branch terminou verde.
- **Não comprovado:** identidade binária entre artefato/branch e pacote atualmente instalado.
- **Pendente:** obter pacote instalado por leitura autorizada; calcular SHA-256 do ZIP e dos arquivos; comparar com o artefato 0.4.1; decidir e registrar o commit canônico após revisão da PR.
- **Pipeline PAP → auditor → validação → feed:** ainda não implantado como fluxo autenticado ponta a ponta. O auditor `audit_snapshot.py` atual processa JSON previamente exportado e declara expressamente que não conecta ao WordPress; o workflow de catálogo existente valida arquivos do repositório, não coleta PAP ao vivo. O feed permanece fail-closed até existir coleta autenticada, dupla leitura estável, validação por ID PAP e prova de aprovação.


## 12. Aplicação da identidade visual MODAVO no staging — 15/12/2026

Site: `selfless-hologram-tastemaker.wpcomstaging.com`, WordPress site ID `259724115`.

**Identidade aplicada e relida:**
- Site logo: attachment WordPress `590`, wordmark MODAVO dourado sobre preto.
- Site icon/favicon: attachment WordPress `591`, monograma M dourado em PNG 512×512.
- Cabeçalho do tema Twenty Twenty-Five: override customizado usando o bloco `core/site-logo`, vinculado à configuração de site logo.
- Rodapé do tema: override customizado com o wordmark MODAVO e texto de transparência preservado.
- Página inicial ID `6`: cabeçalho e rodapé HTML próprios atualizados para o mesmo wordmark; CSS responsivo para desktop e celular.
- Nome do site permanece `MODAVO`; descrição comercial e SEO existentes foram preservados.
- As sete páginas publicadas foram verificadas; não foram encontradas ocorrências textuais de “ELITE MEN LUXURY” no conteúdo dessas páginas.
- Capturas de tela do staging foram geradas com larguras de 1200 px e 390 px para início, sobre e transparência. O serviço retornou `ready` e identificou captura do site; a visibilidade pública do staging continua `coming_soon`, portanto isso não equivale a homologação pública final.

**Segurança e reversão:**
- Antes das alterações foram preservados o conteúdo original da página inicial, os estados de cabeçalho/rodapé e as configurações de identidade.
- Revisão da página inicial antes da alteração: revision ID `589`.
- Revisão do rodapé antes da alteração: revision ID `519`.
- O cabeçalho e rodapé agora são overrides customizados; excluir apenas esses overrides restaura os arquivos do tema. A página inicial pode ser revertida pela revisão `589`.
- Não houve alteração de tema, plugin, hospedagem, produto PAP, status, aprovação ou feed.

**PAP após a aplicação:**
- `draft`: 32.
- `trash`: 154 (100 + 54, duas páginas).
- `publish`: 0.
- Nenhuma escrita foi feita no tipo `papafpro_product`.

**GitHub:**
- PR #22 continua aberta e em rascunho.
- `index.html` e `public/index.html` foram alinhados à paleta preta/dourada e permanecem byte a byte idênticos.
- Adicionado `favicon.svg` e cópia em `public/favicon.svg`; workflow Cloudflare atualizado para validar o terceiro artefato e sua paridade.
- `catalogo-publico.json` permanece com `products: []` e gate PAP inalterado.
- Nome técnico do repositório `elite-men-luxury` e nome do Worker em `wrangler.jsonc` permanecem legados até migração coordenada; não foram alterados para evitar troca involuntária do destino de deploy.

**Pendente:**
- Inspeção visual manual das capturas de tela; a ferramenta gerou links mas não disponibilizou a imagem para inspeção interna.
- Merge e deploy do bundle GitHub; PR #22 permanece draft.
- Recuperar o pacote 0.4.1 instalado para comparação binária com o artefato GitHub; a divergência de proveniência do resolvedor não está fechada.
