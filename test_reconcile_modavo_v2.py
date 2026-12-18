import csv
from pathlib import Path
import pytest
from reconcile_modavo_v2 import AUD_REQUIRED_COLUMNS, INV_REQUIRED_COLUMNS, normalize_status, reconcile_modavo_v2

def write_csv(path,headers,rows):
 with path.open("w",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=headers);w.writeheader();w.writerows(rows)

def test_normalize_status_accents_spaces_hyphens():
 assert normalize_status("Aprovado para Teste")==("aprovado_para_teste",False)
 assert normalize_status("Triagem-Comercial Pósitiva")==("triagem_comercial_positiva",False)
 assert normalize_status("Frete grátis para todo o Brasil")==("status_nao_padronizado",True)

def test_invalid_headers_raise(tmp_path):
 ip=tmp_path/"inventario.csv";ap=tmp_path/"auditoria.csv"
 write_csv(ip,["id_link","url_original"],[{"id_link":"001","url_original":"https://meli.la/a"}]);write_csv(ap,AUD_REQUIRED_COLUMNS,[])
 with pytest.raises(ValueError,match="inventario.csv"):reconcile_modavo_v2(ip,ap,tmp_path/"manifesto.json")

def test_duplicates_conflicts_and_special_cases(tmp_path):
 rows=[
 {"id_link":"043","url_original":"","produto_identificado":"","preco_brl":"","comissao_percentual":"","vendedor":"","status":"em_analise","observacoes":""},
 {"id_link":"146","url_original":"https://meli.la/2zmRmTT","produto_identificado":"Corrente São Jorge MLB7853228066 MLBU5578339503","preco_brl":"R$ 610,00","comissao_percentual":"32%","vendedor":"","status":"liberado_para_teste","observacoes":"alternativo https://meli.la/1WyA2VM"},
 {"id_link":"196","url_original":"https://meli.la/u196","produto_identificado":"Item 196","preco_brl":"120,50","comissao_percentual":"15,5","vendedor":"Loja 196","status":"em_analise","observacoes":""},
 {"id_link":"197","url_original":"https://meli.la/u197","produto_identificado":"Item 197","preco_brl":"75,00","comissao_percentual":"pendente","vendedor":"Loja 197","status":"em_analise","observacoes":""},
 {"id_link":"203","url_original":"https://meli.la/13wDN3T","produto_identificado":"Anel MLB5100175249","preco_brl":"150,00","comissao_percentual":"18","vendedor":"Loja A","status":"duplicado_consolidado","observacoes":""},
 {"id_link":"212","url_original":"https://meli.la/u212","produto_identificado":"","preco_brl":"100,00","comissao_percentual":"12","vendedor":"Loja B","status":"em_analise","observacoes":""},
 {"id_link":"214","url_original":"https://meli.la/1Eu3G6K","produto_identificado":"Anel MLB5100175249","preco_brl":"150,00","comissao_percentual":"18","vendedor":"Loja A","status":"em_analise","observacoes":"conflito MLB9999999999"},
 {"id_link":"214","url_original":"https://meli.la/divergente","produto_identificado":"Anel MLB5100175249","preco_brl":"150,00","comissao_percentual":"18","vendedor":"Loja A","status":"em_analise","observacoes":""},
 {"id_link":"215","url_original":"https://meli.la/u215","produto_identificado":"Item 215","preco_brl":"120,00","comissao_percentual":"xx","vendedor":"Loja 215","status":"em_analise","observacoes":""}]
 audits=[{"url":r["url_original"],"id_link":r["id_link"],"preco_minimo_ok":"sim","comissao_minima_confirmada":"nao","material_comprovado":"pendente","reputacao_e_reclamacoes":"pendente","descricao_e_fotos":"ok","entrega_e_prazo":"ok","status":"Frete grátis" if r["id_link"] in {"196","197"} else r["status"],"decisao":"aguardar","pendencias":"sem prova"} for r in rows]
 [a for a in audits if a["id_link"]=="214"][1]["url"]="https://meli.la/outro";ip=tmp_path/"inventario.csv";ap=tmp_path/"auditoria.csv"
 write_csv(ip,INV_REQUIRED_COLUMNS,rows);write_csv(ap,AUD_REQUIRED_COLUMNS,audits);m=reconcile_modavo_v2(ip,ap,tmp_path/"manifesto_146.json")
 assert m["public_publishable"] is False and all(not x["public_publishable"] for x in m["registros"])
 assert m["estatisticas"]["ids_duplicados_inventario"]==1 and "MLB5100175249" in m["duplicidades_por_mlb"]
 by={f'{x["id_link"]}#{x["ocorrencia"]}':x for x in m["registros"]}
 assert by["043#1"]["produto_identificado"] is None and by["043#1"]["url_comparacao"]=="ausente"
 assert "https://meli.la/1WyA2VM" in by["146#1"]["urls_preservadas_sem_papel"]
 assert by["146#1"]["comissao_percentual"] is None
 assert by["146#1"]["comissao_percentual_historica"] == 32.0
 assert by["146#1"]["comissao_estado"] == "NAO_CONFIRMADO"
 assert "COMISSAO_HISTORICA_NAO_CONFIRMADA" in by["146#1"]["flags"]
 url_rows=list(csv.DictReader((tmp_path/"urls_evidencia.csv").open(encoding="utf-8-sig"),delimiter=";"))
 urls146=[r for r in url_rows if r["id_modavo"]=="146"]
 assert len(urls146) == 2
 assert {r["url"] for r in urls146} == {"https://meli.la/2zmRmTT","https://meli.la/1WyA2VM"}
 assert all(r["papel_observado"]=="NAO_CONFIRMADO" for r in urls146)
 assert all(r["destino_confirmado"]=="DESTINO_NAO_CONFIRMADO" for r in urls146)
 assert all(r["afiliado_confirmado"]=="PENDENTE_DE_VALIDACAO_AFILIADO" for r in urls146)
 assert by["196#1"]["status_auditoria_norm"]=="status_nao_padronizado"
 assert by["197#1"]["preco_brl"]==75.0 and "PRECO_ABAIXO_80" in by["197#1"]["flags"]
 assert by["212#1"]["produto_identificado"] is None and "TITULO_AUSENTE" in by["212#1"]["flags"]
 assert any(x.startswith("MLB_CONFLICT:") for x in by["214#1"]["flags"])
 assert by["214#2"]["url_comparacao"]=="divergente"
 assert "COMISSAO_AUSENTE" in by["043#1"]["flags"]
 assert "COMISSAO_NAO_INFORMADA" in by["197#1"]["flags"]
 assert "COMISSAO_INVALIDA" in by["215#1"]["flags"]
 assert m["estatisticas"]["comissao_ausente"]==1
 assert m["estatisticas"]["comissao_nao_informada"]==1
 assert m["estatisticas"]["comissao_invalida"]==1

def test_real_repo_csvs_if_present(tmp_path):
 ip=Path("inventario.csv");ap=Path("auditoria.csv")
 if not(ip.exists() and ap.exists()):pytest.skip("CSVs reais não presentes.")
 m=reconcile_modavo_v2(ip,ap,tmp_path/"manifesto_146.json")
 assert m["estatisticas"]["ids_unicos"]==146 and m["public_publishable"] is False
 assert (tmp_path/"manifesto_146.json").exists()
