# MODAVO — Dark Gold Storefront

Plugin WordPress para apresentar a curadoria MODAVO em uma experiência premium, responsiva e integrada ao PAP Afiliados Pro.

## Requisitos
- WordPress com suporte a instalação de plugins.
- PAP Afiliados Pro ativo e registrando o post type \`papafpro_product\`.
- Taxonomia PAP \`papafpro_category\`.
- Elementor (opcional; o plugin funciona também no editor WordPress).

## Instalação
1. Compacte a pasta \`modavo-dark-gold-storefront\` em ZIP.
2. No WordPress: Plugins → Adicionar novo → Enviar plugin.
3. Ative **MODAVO — Dark Gold Storefront**.
4. Em Configurações → MODAVO Dark Gold, informe o ID do anexo da imagem oficial do Embaixador na Biblioteca de Mídia.
5. Edite a página inicial no Elementor e adicione o widget **Shortcode** com \`[modavo_home]\`.
6. Mantenha a página em rascunho/pré-visualização até validar imagens, links, preços e responsividade.

## Shortcodes
- \`[modavo_home]\`: página completa com cabeçalho, hero, índice de categorias no topo, destaques, mais vendidos (somente quando houver métrica de vendas), novidades e disclosure.
- \`[modavo_vitrine categoria="aneis" limite="8" titulo="Anéis selecionados"]\`: vitrine filtrada por slug da categoria PAP.

## Dados e integridade
- Consulta apenas produtos publicados no post type PAP.
- Não inventa preço, avaliação ou volume de vendas.
- Cards sem imagem destacada são omitidos.
- O link de afiliado é lido dos metadados MODAVO conhecidos ou do marcador \`MODAVO_AFILIADO:\` no conteúdo; se não houver link, o botão de compra não é exibido.
- A seção Mais vendidos só aparece quando existe a métrica numérica \`_modavo_sales_count\`.
- Destaques são produtos marcados com o metadado \`_modavo_featured = 1\`.
- Usa o logotipo configurado como Logotipo do Site no WordPress. A imagem do Embaixador é selecionada pelo ID de anexo nas configurações do plugin.

## Elementor
Arraste o widget **Shortcode** para a página e cole \`[modavo_home]\`. Não é necessário construir os cards manualmente.

## Privacidade
O plugin não envia dados para serviços externos e não altera status, preços, categorias, imagens ou links dos produtos PAP.
