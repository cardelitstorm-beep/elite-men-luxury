# Fluxo de produtos MODAVO → PAP Afiliados Pro

Este fluxo prepara um CSV compatível com o PAP. Ele **não cadastra diretamente**, não publica e não altera o catálogo público. A importação no PAP continua sendo uma ação manual e revisável.

## Fonte e responsabilidades

1. `inventario.csv`: fonte de produto, link afiliado, preço histórico, comissão registrada e status.
2. `auditoria.csv`: validações comerciais e técnicas.
3. `catalogo/classificacao_inventario.csv`: categoria do produto.
4. `pap/liberacoes.csv`: autorização explícita, por item, para preparar um rascunho no PAP.
5. `pap/papafpro-export.csv`: exportação recente do PAP, incluindo publicados e rascunhos, usada para detectar duplicidades por URL e título.
6. `pap/registros-existentes-wordpress.csv`: snapshot dos quatro rascunhos lidos diretamente no WordPress; funciona como trava adicional de título enquanto os metadados do PAP não estão disponíveis.
7. `scripts/preparar_importacao_pap.py`: valida as fontes e gera o CSV.
8. `.github/workflows/preparar-importacao-pap.yml`: executa a validação e disponibiliza o CSV como artefato do GitHub Actions.

## Como operar

1. No PAP Afiliados Pro, exporte todos os produtos (incluindo rascunhos).
2. Salve a exportação atual em `pap/papafpro-export.csv` na branch `modavo-rebrand`. Não use a planilha de exemplo como exportação.
3. Atualize uma linha em `pap/liberacoes.csv` somente depois de concluir a auditoria do item. O campo `liberado_para_pap` precisa ser `sim`.
4. Informe o ID do anúncio MLB, comissão confirmada, preço conferido, data da conferência, origem nacional, material, reputação/reclamações, link e duplicidade.
5. Execute manualmente o workflow **Preparar importação PAP**.
6. Revise o artefato CSV gerado. Só então importe em PAP Afiliados Pro > Importar/Exportar CSV e confira o preview.
7. O PAP cria novos registros como rascunho quando a coluna ID fica vazia. Não publique em massa.

## Regras de segurança

- A exportação do PAP deve ter sido verificada nos últimos 7 dias; a mesma janela vale para a conferência do produto.
- A geração bloqueia comissão abaixo de 12%, preço confirmado abaixo de R$ 80, link inválido, auditoria bloqueada, material não comprovado, origem não confirmada e duplicidade.
- A checagem contra a exportação atual do PAP compara a URL afiliada e o título normalizado. O ID MLB é validado no registro de liberação e contra os demais itens do lote, mas o CSV padrão do PAP (13 colunas) não contém um campo próprio para ID MLB; portanto, não afirmar que o ID MLB foi comparado contra os produtos já cadastrados. Para uma trava absoluta por ID MLB entre produtos antigos, será necessário obter esse identificador nos metadados do PAP ou em uma exportação ampliada.
- O script também bloqueia IDs históricos 020, 033, 034, 037, 040, 042, 120, 137, 195 e 198, além do anúncio MLB3904601045. Não reativar sem orientação explícita.
- Preço fica vazio no CSV porque é variável e deve ser consultado no anúncio. Imagem, descrição, avaliação, prós/contras e ranking só são preenchidos quando houver dados aprovados; nenhum dado é inventado.
- O arquivo de exemplo do PAP serve somente para confirmar os cabeçalhos. Nenhum produto fictício ou URL de exemplo é usado.
- Se a exportação do PAP estiver ausente, o fluxo aguarda sem gerar arquivo. Se estiver vazia ou incompatível, a execução falha. Sem produtos liberados, não há CSV nem artefato.

## Cabeçalho PAP

O gerador usa os 13 cabeçalhos do arquivo de exemplo disponível na Library: 8 campos-base e 5 campos opcionais de rating/prós/contras/ranking. O PAP 2.7.1 está ativo no site MODAVO.

## Limite conhecido da deduplicação

A integração WordPress disponível lista e lê os produtos `papafpro_product`, mas não expõe os metadados internos do PAP; o tipo REST do produto anuncia somente título, editor, imagem destacada, resumo e autosave. Os quatro rascunhos atuais foram registrados em `pap/registros-existentes-wordpress.csv`, com seus IDs e títulos; links afiliados e IDs MLB continuam indisponíveis. A consulta de capacidades remotas não encontrou uma ferramenta de exportação do PAP. A exportação completa do site WordPress envia um link por e-mail e inclui dados de todo o site, por isso não foi iniciada como substituto da exportação específica do PAP. Até obter a exportação do próprio PAP, a geração permanece bloqueada. O CSV de 13 colunas permite deduplicação por URL e título, não por ID MLB histórico.

## Estado inicial

Nenhum item está pré-liberado em `pap/liberacoes.csv`. A lista começa vazia intencionalmente. Os rascunhos já existentes no PAP não serão recriados. Nenhum produto será importado automaticamente.

## Reconciliação de integridade histórica

Na conferência da branch `modavo-rebrand`, `inventario.csv` e `auditoria.csv` têm 146 registros cada, sem IDs internos duplicados e com correspondência exata de IDs entre os dois arquivos. O Link 043 existe como registro pendente, sem URL/produto identificados; não deve ser preenchido por inferência.

A planilha de reconciliação histórica recuperada registra que os totais alegados de 143/144/145 referências não foram reconciliados e que apenas 60 referências operacionais estavam consolidadas naquele acervo (21 na frente ativa e 39 no arquivo). Portanto, não há evidência primária suficiente para afirmar que a base correta seja 147 nem para inventar uma referência faltante.

O gerador valida correspondência exata de IDs entre inventário e auditoria e bloqueia duplicidades. Não impõe uma contagem total histórica não comprovada. A divergência histórica permanece documentada até surgir a fonte primária integral.
