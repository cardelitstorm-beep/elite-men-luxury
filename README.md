# MODAVO

Vitrine independente de curadoria afiliada de joias masculinas. A MODAVO não possui checkout próprio nem estoque próprio; a compra é concluída no ambiente do vendedor.

## Arquitetura

- **GitHub:** código, histórico, inventário, auditorias e validações.
- **Cloudflare Pages:** hospedagem do site e Pages Functions em advanced mode; D1 fica vinculado ao projeto Pages.
- **Cloudflare D1:** catálogo operacional, evidências PAP, auditoria de links e métricas.
- **Mercado Livre:** fonte atual de anúncios e links afiliados.
- **ChatGPT/Codex:** apoio técnico, auditoria e execução autorizada.

A operação deve permanecer nas opções gratuitas disponíveis. Não contratar serviços pagos sem autorização expressa.

## Publicação comercial

A API pública expõe somente registros que atendam simultaneamente aos critérios do Worker:
- anúncio e link afiliado individual identificados;
- URL afiliada HTTPS do domínio `meli.la`;
- auditoria mais recente do link confirmando destino do tipo produto;
- aprovação PAP vigente;
- comissão confirmada de pelo menos 12%, com referência de evidência;
- avaliação mínima de 4 estrelas, estoque positivo e imagem HTTPS;
- preço de referência a partir de R$ 80, salvo exceção documentada;
- categoria masculina permitida e status de publicação aprovado.

A lista pública MODAVO do Mercado Livre permanece acessível como alternativa: https://meli.la/2DAvARU.

**Nenhum produto é publicado por possuir apenas título, preço ou fotografia.** Dados pendentes podem ser organizados fora da vitrine; não devem ser promovidos automaticamente.

## Categorias

- Correntes e cordões
- Pulseiras
- Anéis
- Pingentes e escapulários
- Braceletes

Relógios podem ser avaliados futuramente. Brincos não fazem parte das categorias prioritárias.

## Dados e governança

- `catalog_items`: itens catalogados e seu estado de publicação.
- `link_audits`: histórico de verificação do destino dos links.
- `pap_approvals`: trilha de aprovação PAP.
- `deploy_events`: histórico de eventos de implantação.
- `click_events` e `conversion_events`: métricas de cliques e conversões registradas.

O feed `catalogo-publico.json` é mantido como artefato de contrato e validação; a vitrine não lê dados pendentes diretamente. A API D1 é a única fonte dos cartões publicados.

## Segurança

- Tokens e segredos ficam apenas em secrets/bindings seguros.
- O endpoint administrativo exige `ADMIN_TOKEN`.
- A API pública não retorna comissão, referências de auditoria ou notas internas.
- As rotas de clique consultam novamente os critérios de publicação antes de registrar o evento e devolver o link.
- Migrações são aditivas; nenhuma migração remota ou publicação é executada pelo CI. O workflow faz apenas validação e dry-run.

## Identidade visual

Direção premium masculina: preto e dourado, cartões claros, CTA vermelho, fotografias reais dos produtos e prioridade visual para a vitrine. O embaixador cartoon 3D aprovado deve ser inserido a partir do arquivo original; a marcação tipográfica temporária não é apresentada como a arte oficial.
