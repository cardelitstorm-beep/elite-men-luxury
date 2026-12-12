# MODAVO — retomada operacional pelo GitHub

Data da revisão: 12/12/2026  
Repositório: `cardelitstorm-beep/elite-men-luxury`  
Fonte de inventário: `main`  
Área de trabalho PAP: `modavo-rebrand`

## Estado confirmado nesta revisão

- O inventário principal contém 146 registros históricos, com 145 URLs afiliadas e um registro sem URL.
- O arquivo `pap/liberacoes.csv` contém somente o cabeçalho: nenhuma liberação formal foi registrada.
- O CSV `pap/papafpro-lote-01-rascunhos.csv` contém quatro rascunhos (IDs de inventário 195, 019, 207 e 201), com links afiliados e descrições resumidas, mas sem preço atual e sem URL de imagem.
- O CSV `pap/importacao-lote-01-pendente.csv` repete esses quatro candidatos; não é uma segunda leva de produtos.
- Os quatro rascunhos não devem ser contados como produtos completos, aprovados ou publicados.
- A triagem histórica aponta os quatro candidatos como aptos apenas a avançar para preparação/validação, com pendências monitoráveis. A evidência histórica não substitui a consulta atual.
- Os sete candidatos de pesquisa online registrados não têm link afiliado nem comissão confirmados; permanecem fora de qualquer importação PAP.
- O catálogo público atual contém dez entradas. Uma delas, URL `https://meli.la/2fgZknz`, corresponde ao registro histórico ID 196 (Saimons Joias), que consta em quarentena por alerta de reputação na reconciliação histórica. Essa entrada requer revisão e não deve ser tratada como aprovada até reauditoria.
- As demais entradas do catálogo também precisam de revalidação individual antes de serem consideradas aprovadas sob os critérios atuais.

## Correções de governança aplicadas nesta retomada

O documento `CRITERIOS-CURADORIA-MODAVO.md` foi alinhado às regras comerciais vigentes:
- piso de preço de R$ 80,00, com confirmação atual;
- comissão mínima de 12%, confirmada para o anúncio/link específico;
- todas as faixas iguais ou superiores a 12% são aceitas, sem teto e sem exigência de 32%;
- vendas em primeiro lugar e avaliação em segundo no ranqueamento;
- imagem, vendedor efetivo e origem nacional precisam de evidência;
- rascunho, pendência e publicação são estados distintos.

## Fila operacional — sem aprovação automática

1. Revalidar os quatro candidatos do lote 01: 195, 019, 207 e 201. Recuperar imagem do anúncio, preço atual, vendedor efetivo, origem nacional, comissão no painel e dados atuais de vendas/avaliação.
2. Reauditar o vendedor Saimons associado ao link 2fgZknz. Manter em quarentena até resolver o alerta; não incluir no catálogo público durante a pendência.
3. Revisar as outras nove entradas do catálogo público com os mesmos critérios, sem presumir aprovação por já estarem no JSON.
4. Só depois de completar as evidências, preencher `pap/liberacoes.csv`, gerar o CSV final PAP e validar o resultado da importação no WordPress.
5. Preservar os registros históricos e não criar produtos duplicados para anúncios já existentes.

## Critério objetivo de conclusão

Um produto só pode ser chamado de:
- **Cadastrado:** registro criado e conferido no destino.
- **Completo:** título, descrição individual, preço atual, link afiliado, imagem, categoria e evidências comerciais conferidos.
- **Publicado:** produto efetivamente visível na vitrine pública.

O lote só pode ser declarado pronto quando cada produto cumprir os campos e validações exigidos. Este relatório é uma fotografia de auditoria e não declara qualquer produto como publicado ou liberado.
