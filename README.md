# MODAVO

Vitrine digital de curadoria afiliada de joias masculinas.

## Arquitetura vigente

- **GitHub:** código-fonte, histórico, inventário operacional e validações.
- **Cloudflare Pages/Workers:** hospedagem e serviços da aplicação.
- **Mercado Livre:** origem atual dos anúncios e links afiliados.
- **ChatGPT:** apoio à auditoria, organização de dados e manutenção do projeto.

Não há dependência de CMS, construtor de sites ou plataforma de loja. A operação deve permanecer dentro das opções gratuitas disponíveis; nenhum serviço pago deve ser contratado sem autorização explícita.

## Fonte de dados e publicação

- `catalogo-publico.json` é o único feed de produtos consumido pela vitrine.
- `public/catalogo-publico.json` deve permanecer sincronizado com o arquivo raiz.
- `data/staging/` guarda registros recebidos que ainda precisam de conferência; arquivos de staging não são publicados.
- Não existe aprovação automática por sistema externo. Um produto só entra no feed público após validação comercial explícita.
- Preservar IDs e URLs originais/afiliadas exatamente como recebidos. Nunca reconstruir ou adivinhar links.
- Comissão mínima para publicação: 12%, com confirmação específica do anúncio/link. Comissão não confirmada mantém o produto fora da vitrine.
- Validar destino afiliado, anúncio correspondente, disponibilidade, preço e dados essenciais antes da liberação.
- Preços e disponibilidade podem mudar; consultar o anúncio do Mercado Livre.

## Categorias

- Correntes e colares
- Pulseiras e braceletes
- Anéis
- Pingentes e escapulários
- Kits e conjuntos

A categoria deve refletir o tipo real do produto. A vitrine é masculina.

## Operação e arquivos

- `catalogo-publico.json`: feed aprovado para publicação.
- `data/staging/`: dados pendentes, preservados sem publicação.
- `auditoria.csv`: histórico e evidências de auditoria.
- `metricas.csv`: indicadores operacionais.
- `vendedores.csv`: cadastro e acompanhamento de vendedores.
- `catalogo/`: candidatos, categorias e pendências de recuperação.
- `scripts/validar_catalogo.py`: validação dos critérios comerciais.
- `scripts/validar_links_afiliados.py`: auditoria dos links afiliados.
- `scripts/sincronizar_mercadolivre.py`: consulta metadados do anúncio pela API oficial, sem aprovar ou publicar produtos automaticamente.

## Transparência

A MODAVO é uma vitrine de curadoria afiliada, sem estoque próprio ou revenda. Links afiliados podem gerar comissão sem custo adicional ao comprador.

## Segurança

Não colocar tokens, chaves privadas, cookies ou credenciais em arquivos públicos. Segredos de API devem permanecer nos ambientes seguros da plataforma e nos secrets do GitHub Actions. A vitrine pública não deve expor comissões internas, auditorias ou pendências.

## Identidade visual

A direção visual da MODAVO é premium, com base preta e dourada, destaques comerciais em vermelho, cartões de produto claros e o embaixador joalheiro cartoon 3D aprovado. Não substituir a referência aprovada por personagem genérico ou imagem provisória apresentada como final.
