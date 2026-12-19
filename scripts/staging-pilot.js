/**
 * MODAVO CORE — filtros de elegibilidade e CTA do piloto.
 * Dados comerciais nulos continuam nulos; nenhuma URL é reconstruída.
 */
export function filtrarItensElegiveisStaging(payload) {
  if (!payload || !Array.isArray(payload.itens)) return [];
  const mlbsVistos = new Set();

  return payload.itens.filter((item) => {
    if (item.exibir_no_piloto !== true) return false;
    if (item.status_unicidade !== "UNICO") return false;
    if (!item.id_mlb || mlbsVistos.has(item.id_mlb)) return false;

    mlbsVistos.add(item.id_mlb);
    return true;
  });
}

export function montarEstadoCTA(item) {
  const url = item?.link_afiliado_original;
  const valido = typeof url === "string" && /^https:\/\/meli\.la\/[a-z0-9]+$/i.test(url);

  return valido
    ? { ativo: true, href: url, label: "Ver no Mercado Livre" }
    : { ativo: false, href: null, label: "Link em validação" };
}
