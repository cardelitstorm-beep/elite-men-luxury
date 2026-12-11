# Piloto visual — Bolt

## Branch de teste
`pilot/bolt-premium-storefront`

Baseada no commit de produção `269b962ea8bd78b54dc04955bd25b13f9068f98c`. O piloto não altera `main` e não está autorizado para publicação.

## Objetivo
Reestruturar a experiência visual da vitrine mantendo a fonte de dados e as regras comerciais já aprovadas.

## O que já está preparado
- Nova direção visual dark / black + gold, com tipografia editorial e responsividade mobile-first.
- Hero temática de Natal, com neve discreta em CSS e chamadas para a coleção.
- Navegação, filtros rápidos por categoria, busca e ordenação.
- Cards com nome, ID, preço e link real do Mercado Livre.
- Transparência de afiliados e seção de critérios de curadoria.
- Catálogo lê `inventario.csv` desta própria branch, não da `main`.
- Apenas status `aprovado` e `liberado para teste`, preço mínimo de R$ 80, URL meli.la válida e sem incompatibilidade internacional entram no catálogo.

## Regras que não podem ser alteradas no piloto
- Não inventar produtos, imagens, preços, avaliações, vendas, comissão ou garantias.
- Comissão de 32% é prioridade de auditoria, não requisito para publicar produto já liberado.
- Não incluir itens em análise, bloqueados ou excluídos comercialmente.
- Não reintroduzir vendedores ou anúncios bloqueados por decisão comercial.
- Não alterar os CSVs de inventário/auditoria sem reconciliação explícita.
- Não fixar o nome ELITE MEN LUXURY como identidade definitiva; é provisório e deve permanecer fácil de substituir.
- Não conectar credenciais ou chaves privadas ao front-end.
- Não publicar, trocar domínio ou alterar a branch `main`.

## Imagens
O inventário atual não possui campo de imagem confiável para cada anúncio. Portanto, os cards não simulam fotos de produtos. Adicionar fotos apenas quando forem extraídas e conferidas com o anúncio correto. A arte natalina gerada para a hero deve ser adicionada como asset separado quando for carregada no projeto Bolt.

## Como abrir no Bolt
1. Abrir o projeto Bolt já conectado ao repositório existente.
2. Selecionar a branch `pilot/bolt-premium-storefront` como branch de trabalho, sem criar outro repositório.
3. Confirmar que o arquivo aberto é o `index.html` desta branch.
4. Visualizar primeiro em mobile e desktop.
5. Não clicar em publicar/deploy nem mesclar a branch sem aprovação explícita.

## Critérios de aceite
- Os produtos mostrados correspondem exatamente aos registros elegíveis do CSV da branch.
- Nenhum card abre link diferente do URL do próprio registro.
- Busca, filtros e ordenação funcionam.
- Layout sem overflow horizontal em celular.
- A branch `main` permanece intocada.
