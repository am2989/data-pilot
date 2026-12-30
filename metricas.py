"""Todas as contas são feitas aqui. A IA só explica os resultados."""
import pandas as pd
from limpeza import limpar

limpar()
DF = pd.read_csv("sales_limpo.csv", sep=";", decimal=",", parse_dates=["data"])
CATEGORIAS = sorted(DF["categoria"].unique())

def filtrar(categoria=None, data_inicio=None, data_fim=None):
    d = DF
    if categoria:
        if categoria not in CATEGORIAS:
            raise ValueError(f"Categoria inválida. Opções: {CATEGORIAS}")
        d = d[d["categoria"] == categoria]
    if data_inicio:
        d = d[d["data"] >= pd.to_datetime(data_inicio)]
    if data_fim:
        d = d[d["data"] <= pd.to_datetime(data_fim)]
    return d

def concluidos(**f):
    d = filtrar(**f)
    return d[d["status"] == "concluido"]

def receita_total(**f):
    return round(float(concluidos(**f)["receita"].sum()), 2)

def total_pedidos(**f):
    return int(concluidos(**f)["pedido_id"].nunique())

def ticket_medio(**f):
    n = total_pedidos(**f)
    return round(receita_total(**f) / n, 2) if n else 0.0

def clientes_unicos(**f):
    return int(concluidos(**f)["cliente_id"].nunique())

def receita_por_cliente(**f):
    n = clientes_unicos(**f)
    return round(receita_total(**f) / n, 2) if n else 0.0

def taxa_cancelamento(**f):
    """Percentagem sobre todos os pedidos, não só os concluídos."""
    d = filtrar(**f)
    return round(float((d["status"] == "cancelado").mean() * 100), 2) if len(d) else 0.0

def receita_por_mes(**f):
    d = concluidos(**f)
    s = d.groupby(d["data"].dt.strftime("%Y-%m"))["receita"].sum().round(2)
    return s.to_dict()

def top_cidades(**f):
    s = concluidos(**f).groupby("cidade")["receita"].sum().nlargest(5).round(2)
    return s.to_dict()
