# Identidade visual MODAVO — aplicação e governança

Data: 15/12/2026  
Ambiente: WordPress staging, site ID `259724115`.

## Sistema visual

- Marca: MODAVO.
- Paleta: preto `#0B0B0C`, preto quente `#141312`, dourado `#C5A15D`, dourado claro `#EAD8AD`, marfim `#F8F5EF`.
- Wordmark: letras MODAVO em dourado sobre fundo preto.
- Monograma/favicon: M dourado sobre fundo preto.
- A proposta azul metálica encontrada no acervo não foi usada como identidade desta vitrine porque a identidade comercial recuperada define preto e dourado.

## WordPress staging

- Site logo: attachment ID `590`, `modavo-wordmark-preto-dourado.png`, 290×64.
- Site icon: attachment ID `591`, `modavo-monograma-dourado.png`, 512×512.
- Tema ativo: Twenty Twenty-Five.
- Cabeçalho: template part `twentytwentyfive//header` agora usa `core/site-logo`.
- Rodapé: template part `twentytwentyfive//footer` exibe o wordmark; links e aviso de afiliados preservados.
- Página inicial ID `6`: wordmark aplicado ao cabeçalho e rodapé próprios, com CSS responsivo.
- Páginas públicas verificadas: Início, Loja, Sobre a MODAVO, Transparência e afiliados, Carrinho, Finalização de compra e Minha conta. Não foram localizadas referências textuais a ELITE MEN LUXURY no conteúdo dessas páginas.

## Reversão

- Página inicial: revision anterior ID `589`.
- Rodapé: revision anterior ID `519`.
- Cabeçalho e rodapé são overrides customizados; remover o override restaura o template do tema.
- Identidade do site antes da mudança: `site_logo=0`, `site_icon=0`.
- Configuração após mudança: `site_logo=590`, `site_icon=591`.

## Testes

- Capturas geradas para Início, Sobre e Transparência em 1200 px e 390 px.
- Todas as capturas retornaram `ready`; o staging continua com visibilidade pública `coming_soon`.
- O WordPress confirmou site logo 590 e site icon 591 após a gravação.
- Nenhum produto PAP foi alterado: 32 drafts, 154 trash, 0 publish após a aplicação.
- O feed público GitHub continua vazio (`products: []`), e o gate de aprovação PAP permanece intacto.

## GitHub

Na PR #22:
- `index.html` e `public/index.html` usam a paleta preta/dourada e incluem o favicon.
- `favicon.svg` e `public/favicon.svg` são cópias sincronizadas.
- `.github/workflows/cloudflare-static-assets.yml` valida três arquivos públicos e compara cada um com sua cópia na raiz.
- `catalogo-publico.json` não foi alterado.

O slug do repositório `elite-men-luxury` e o nome do Worker Cloudflare continuam legados. Não foram alterados porque isso pode mudar o destino de deploy; renomeação administrativa e atualização coordenada permanecem pendentes.
