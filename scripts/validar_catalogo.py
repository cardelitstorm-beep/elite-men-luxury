# 1. Alertar/bloquear comissão abaixo de 12% na validação de publicação:
commission = number(item.get("comissao_percentual"))
if commission is None:
    warnings.append(f"Link {link_id}: comissão não confirmada; acompanhar no painel")
elif commission < 12:
    errors.append(f"Link {link_id}: comissão {commission:g}% abaixo do piso de 12%")

# 2. Reduzir falso positivo de "china" em observações:
if re.search(r"\b(?:envio|origem)\s+internacional\b|\bproced[eê]ncia\s+internacional\b", notes):
    errors.append(f"Link {link_id}: origem/envio internacional incompatível")
