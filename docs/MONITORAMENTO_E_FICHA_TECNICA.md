# Monitoramento e ficha técnica — ELITE MEN LUXURY

## Política de decisão
A operação usa aprovação simplificada em duas etapas:
1. **Apto para catálogo**: vendedor/anúncio sem sinais públicos relevantes de risco, preço >= R$100, comissão >=12% confirmada no painel e informações essenciais do produto verificáveis.
2. **Publicado/ativo**: só depois de preencher a ficha técnica e validar novamente preço, disponibilidade, vendedor e link afiliado.

Não marcar como aprovado quando houver informação crítica ausente. Usar status: identificado, em análise, apto para catálogo, bloqueado ou suspenso.

## Ficha técnica obrigatória
- título fiel ao anúncio
- tipo de peça e público
- material base (somente se informado)
- acabamento: banhado/folheado e teor declarado (ex.: ouro 18k), sem transformar alegação em certificação
- medidas: comprimento, largura/espessura, peso, tamanho/ajuste
- fecho e tipo de corrente
- pedras/detalhes e cor
- conteúdo da embalagem (itens incluídos e excluídos)
- garantia declarada pelo vendedor
- cuidados de conservação
- preço e data/hora de captura
- vendedor, reputação e URL do anúncio
- fotos que correspondam ao produto e às características descritas
- evidência/fonte de cada característica e campos não informados

Nunca inventar peso, teor, material, medidas, garantia ou procedência. Se não estiver no anúncio/fonte confiável, marcar "não informado" e pedir confirmação ao vendedor; não publicar como fato.

## Sinais de risco e ação
- reclamações recorrentes sobre banho descascando/escurecendo, fecho, material divergente, item diferente da foto, entrega ou atendimento: bloquear/suspender para revisão.
- reputação pública piorando ou indicador de experiência de compra ruim/mediana: alerta e revisão imediata.
- anúncio pausado, removido, sem estoque ou sem preço: suspender link do catálogo.
- estoque baixo: alerta; não estimar quantidade se não estiver exposta.
- alteração de preço/comissão: recalcular margem/atratividade e confirmar painel de afiliado.
- uma nota média boa ou muitas vendas não anulam reclamações recorrentes.

## Monitoramento: limites reais
Monitor público de páginas pode detectar mudanças visíveis em título, preço, disponibilidade e conteúdo. Não garante estoque numérico, reclamações privadas, taxa de reclamação ou dados internos do vendedor.
Para reputação detalhada, claims, estoque estruturado e métricas de negócio, integrar a API oficial do Mercado Livre com OAuth e permissões autorizadas. Não tentar acessar dados privados sem autorização.

Endpoints oficiais documentados para app autorizado:
- reputação do vendedor: GET /users/{USER_ID}
- experiência de compra por item: GET /reputation/items/{ITEM_ID}/purchase_experience/integrators
- reclamações: recursos /post-purchase/v1/claims e /affects-reputation
- permissões funcionais: métricas de negócio, publicações/sincronização e comunicação pré/pós-venda, conforme escopo realmente necessário.

## Frequência e alertas
A meta operacional é alertas tão próximos do tempo real quanto a API e limites permitirem. Enquanto não houver API autenticada, usar verificações públicas programadas e identificá-las como monitoramento parcial.
Alertas: preço mudou; anúncio indisponível; estoque esgotado/baixo quando explicitamente informado; reputação degradou; experiência de compra ruim/mediana; reclamação recorrente identificada; características/fotos divergentes; comissão abaixo do mínimo.

## Compra Garantida e comunicação
A Compra Garantida protege o comprador em condições e prazos definidos pelo Mercado Livre. Isso não é autorização para publicar informação incompleta ou inexata, nem prova de que o afiliado está isento de qualquer responsabilidade. Usar apenas características verificáveis e seguir os termos do programa de afiliados e a legislação aplicável.
