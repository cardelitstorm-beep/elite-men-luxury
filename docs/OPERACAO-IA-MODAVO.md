# MODAVO — Protocolo integrado de IAs e evidências

Status: documento operacional de referência; não constitui aprovação comercial nem autorização de publicação.
Arquitetura vigente: GitHub + Cloudflare Pages + Mercado Livre.

## 1. Fonte de verdade
- Evidência primária: anúncio consultado no Mercado Livre e painel afiliado para URL afiliada/comissão.
- GitHub: arquivos, schemas, diffs, histórico e workflows efetivamente observados.
- Cloudflare: evidência de deploy/versão servida; commit sozinho não prova deploy.
- Saídas de IA são auxiliares, não substituem fontes primárias.
- IDs MODAVO R001–R076 não podem ser associados a MLB por semelhança de título sem evidência.
- Preservar URL original e URL afiliada recebidas. Nunca reconstruir, encurtar ou inferir link.

## 2. Divisão de trabalho

### IA do Mercado Livre — extratora
Consultar a lista/anúncios indicados, sem fazer nova seleção. Extrair somente campos realmente exibidos: item, título, ID MLB, URL anúncio, URL afiliada, preço, desconto/cupom, avaliação, quantidade de avaliações, vendas, vendedor, estoque, material/banho, garantia, entrega e comissão. Ausências: null ou NAO_INFORMADO; diferenciar não exibido de não consultado. Indicar a fonte por campo quando possível. Comissão precisa de evidência da área afiliada.

### Qwen — normalização e reconciliação
Operar sobre dados fornecidos e fontes que realmente consultou. Manter título bruto e normalizado. Se API oficial Mercado Livre estiver disponível e autorizada, produzir candidatos com Levenshtein 40%, Jaccard 30%, token-set 30%: >=0,92 candidato forte (ainda precisa confirmar ID/URL); 0,80–0,919 revisão manual; <0,80 baixa correspondência/manual. Pontuação não é prova. HEAD 200 e image/* para imagem é apenas validação técnica, não confirma identidade da foto. Entregar JSON de candidatos/exceções, incluindo brutos, negativos, parciais, limitações e não correspondidos. Não criar links afiliados, autoaprovar ou ocultar falhas.

### Gemini — colaborador técnico
Propor código, schemas, parsers CSV RFC4180, pipelines, reconciliação CSV/JSON, diffs, deduplicação, testes e workflows. Entregar arquivos/patch, pressupostos, comandos e resultados de testes separados de testes apenas propostos. Não afirmar acesso GitHub, execução, commit ou deploy sem evidência. Incorporar contribuições úteis após revisão de compatibilidade, segurança e escopo.

### Claude — revisor adversarial
Revisar os arquivos/diffs concretos fornecidos para requisitos, segurança, lógica, regressões e casos-limite. Relatar severidade, localização, evidência, impacto e correção. Sugerir testes e critérios de aceite. Não declarar inspeção de repositório, execução ou deploy sem acesso/execução real. Revisão textual não substitui CI, fonte primária ou aprovação humana comercial.

### ChatGPT — coordenador e executor GitHub conectado
Consolidar sem reiniciar trabalho nem descartar dados; cruzar outputs com arquivos e evidências reais; resolver divergências explicitamente; usar integração GitHub para inspeções e alterações autorizadas e reportar URL/branch/commit/PR observados. Separar FEITO, TESTADO, PENDENTE, BLOQUEADO e NÃO EXECUTADO. Não fazer merge, publicação ou deploy sem autorização explícita correspondente.

## 3. Pipeline
1. Receber e organizar dados, CSV/JSON, títulos parciais e links mesmo que falte validação externa.
2. Preservar input original, origem, lote e timestamp de consulta quando fornecido.
3. Normalizar em campos novos; não sobrescrever bruto.
4. Deduplicar por ID MLB; depois URL exata; depois título+atributos. Similaridade de título apenas sinaliza possível duplicidade, nunca elimina automaticamente.
5. Associar R-ID somente com evidência documental; não por posição ou adivinhação.
6. Auditar campos e item individualmente; deixar divergências e ausências visíveis.
7. Triagem comercial: nicho masculino, avaliação acima de 4,0 e vendas positivas quando aplicável; avaliar reputação/reclamações, estoque, material/banho, garantia e entrega com evidência. Comissão alvo >=12%, porém deve ser confirmada no painel afiliado; não presumir.
8. Candidatos ficam em catálogo de teste separado.
9. Gate público: manter catálogo vazio/sem item até existir pap_id real, evidence_ref real e liberação comercial explícita para cada produto.
10. CI/testes, revisão humana, merge autorizado e prova de deploy Cloudflare são etapas distintas.

## 4. Estados
Evidência: CONFIRMADO (direta e acessível), DIVERGENTE (fontes incompatíveis, registrar ambas), PENDENTE (sem consulta/evidência suficiente), INACESSIVEL (falha documentada), NAO_EXTRAIDO (esperado mas ausente na extração), NAO_INFORMADO (campo não mostrado pela fonte).
Técnico: RECEBIDO, NORMALIZADO, CANDIDATO, DUPLICIDADE_POSSIVEL, AUDITORIA_TECNICA_OK, PENDENTE_TECNICO, BLOQUEADO_TECNICO.
Comercial: TRIAGEM, PENDENTE_COMERCIAL, APROVADO_COM_EVIDENCIA, REPROVADO_COM_MOTIVO.
TRIAGEM_OK não significa link afiliado, comissão ou publicação confirmados. HTTP 200/abertura não prova tracking afiliado, comissão ou elegibilidade.

## 5. Contrato JSON para agentes
Preferir JSON puro em bloco quando solicitado; não misturar prosa. Campos não comprovados ficam null e são acompanhados por source/evidence. Estrutura sugerida:
- schema_version: modavo-agent-output-1.0
- source_agent: qwen | gemini | claude | mercado_livre_ai | chatgpt
- source_batch, generated_at
- stats: received, consulted, confirmed, divergent, pending, inaccessible, not_extracted
- products: id_modavo, numero_item, titulo_bruto, titulo_normalizado, id_anuncio_mlb, link_original, link_afiliado, preco_brl, avaliacao, num_avaliacoes, vendas, vendedor, estoque, comissao_percentual, status_evidencia, status_tecnico, status_comercial, evidence_ref, observacoes
- exceptions, limitations
Os nomes podem ser ajustados ao schema vigente, sem perda. Contagens e exemplos não podem ser inventados.

## 6. CSV e lotes
- UTF-8, cabeçalho, escaping RFC4180 e delimitador documentado.
- Não truncar lotes; contar recebidos, consultados, processados, pendentes e exceções.
- IDs/URLs são strings; preservar zeros à esquerda.
- Consultas manuais/IA em lotes de até 10 links, salvo limite documentado da fonte.
- Lotes individualizados e consolidação por chave; gerar relatório de duplicidades.
- Campos ausentes não são preenchidos por inferência silenciosa.

## 7. Checklist de integração
- Escopo GitHub + Cloudflare Pages + Mercado Livre.
- Diff real revisado; sem mudanças fora do escopo.
- Origem/evidência rastreável e input bruto preservado.
- MLB, URLs e R-ID preservados sem reconstrução.
- Duplicidade não excluída automaticamente por similaridade.
- Desconhecidos permanecem null/pendentes.
- CSV/JSON testados com Unicode, vírgulas, aspas, vazios e URLs.
- Comandos e resultados reais de testes registrados.
- Catálogo teste separado; gate comercial verificado.
- Sem merge, deploy ou publicação sem autorização explícita.

## 8. Relato de execução
Informar o que foi recebido, consultado, confirmado, divergente, pendente, falhou e a evidência de cada conclusão. Não usar aprovado, validado, pronto, testado ou publicado como sinônimos.
