# Auditoria de duplicidade de links e divergência entre branches — 2026-12-14

## Escopo
Leitura somente; nenhuma URL, registro de produto, branch ou arquivo operacional foi excluído ou alterado nesta auditoria. A comparação foi feita no repositório `cardelitstorm-beep/elite-men-luxury`, entre `modavo-rebrand` e `main`.

## Resultado estático dos links
- `inventario.csv` em `modavo-rebrand`: 146 linhas de dados; 146 URLs curtas distintas preenchidas; nenhuma URL curta repetida literalmente.
- `auditoria.csv` em `modavo-rebrand`: 146 linhas de dados; nenhuma URL curta repetida literalmente.
- O registro `059/124` representa explicitamente uma única URL (`https://meli.la/1Efi9BG`) para dois identificadores históricos. A consolidação já está refletida como um único registro; não há uma segunda linha idêntica a excluir.
- Os registros 045 (`https://meli.la/2reuRrZ`) e 212 (`https://meli.la/1Mr1VVi`) são URLs curtas diferentes. A documentação diz que a URL 212 foi associada provisoriamente ao 045, mas que a duplicidade não foi confirmada. O destino final dos dois links não pôde ser resolvido nesta inspeção. Portanto, 212 é **suspeita de duplicidade / bloqueada para publicação**, não duplicata comprovada e não deve ser apagada ainda.
- O registro 043 não contém URL; não é um link duplicado. Deve permanecer como pendência histórica até recuperação da origem.
- `catalogo-publico.json` está com `products: []`; não há produtos ou links ativos no feed público estático neste branch.

## Limite da verificação
A verificação acima detecta repetição literal de URLs. Ela não prova que duas URLs curtas diferentes apontem ao mesmo anúncio MLB. Para fechar duplicidade semântica, é necessário executar o resolvedor de redirecionamentos e comparar o identificador final do anúncio (`MLB...`). O validador existente documenta essa distinção e não altera o CSV de origem; sua execução de rede não foi concluída nesta auditoria.

## Divergência entre branches
- `modavo-rebrand`: 57 arquivos (blobs) na árvore consultada.
- `main`: 32 arquivos (blobs).
- Há arquivos exclusivos de cada branch e arquivos de mesmo caminho com conteúdo divergente. Logo, não são cópias equivalentes e uma limpeza por nome de arquivo ou por branch poderia descartar histórico, inventário ou correções.
- `modavo-rebrand` é base dos PRs abertos #13, #14 e #17. O PR #17 contém a correção do gate global de aprovação PAP 0.2.6; excluir a branch agora quebraria a referência de base dos PRs ainda ativos.

## Decisão operacional
1. Não apagar a branch `modavo-rebrand` nem fazer limpeza em massa.
2. Manter o link 212 fora de qualquer feed/catálogo até resolver o destino e comparar seu ID MLB com o link 045.
3. Se os destinos forem o mesmo anúncio, eleger um único link afiliado válido como canônico e preservar o outro como alias/histórico, com decisão documentada; remover definitivamente apenas a entrada duplicada da fonte operacional ativa depois de validar referências e dependências.
4. Manter o registro histórico 059/124 consolidado como uma linha, sem duplicar.
5. Executar a auditoria de redirecionamentos e comparar IDs MLB de todos os 146 links antes de declarar a deduplicação concluída.
6. Preservar `catalogo-publico.json` vazio até existir aprovação PAP verificável.

## Estado
**Concluído:** contagem e comparação literal das URLs curtas nos dois CSVs; identificação da suspeita 045/212; verificação de que o feed público está vazio; leitura das divergências entre branches e dependências de PR.

**Pendente:** resolução dos 146 redirecionamentos, comparação por ID MLB, classificação de duplicatas semânticas e eventual exclusão cirúrgica de entradas comprovadamente duplicadas.
