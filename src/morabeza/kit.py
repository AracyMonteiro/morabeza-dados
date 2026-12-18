"""Lab 10 · KIT (VEM PRONTO): as peças dos laboratórios anteriores, juntas.

Não precisas de mexer aqui. Usas estas funções em src/morabeza/relatorio.py:

    ler_vendas_brutas(caminho)     -> DataFrame em bruto (tudo texto)          [Lab 5]
    limpar_vendas(bruto)           -> DataFrame limpo (ilha, data, números)    [Lab 5]
    ler_clientes(caminho)          -> DataFrame dos clientes (tipo, ilha...)   [Lab 5]
    treinar_modelo_abandono()      -> modelo treinado no 1.º semestre          [Lab 9]
    prever_risco(modelo, vendas, clientes, data_corte)
                                   -> probabilidade de abandono por cliente   [Lab 9]
"""
import sqlite3
import unicodedata

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PASTA_HISTORICO = "data/fontes_s1_2025"
ILHAS_VALIDAS = ["Santiago", "São Vicente", "Sal", "Boa Vista", "Fogo", "Santo Antão"]
TIPOS = ["HORECA", "Retalho", "Institucional", "Grossista"]
_ALIASES = {"stgo": "Santiago", "sv": "São Vicente", "svicente": "São Vicente",
            "boavista": "Boa Vista", "santao": "Santo Antão"}


# ------------------------------------------------------------------ Lab 5: limpar
def _achatar(texto):
    sem_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "".join(ch for ch in sem_acentos.lower() if ch.isalnum())


_CANON = {_achatar(i): i for i in ILHAS_VALIDAS} | _ALIASES


def _ilha(texto):
    if pd.isna(texto):
        return None
    return _CANON.get(_achatar(texto))


def _data(texto):
    if pd.isna(texto):
        return pd.NaT
    formato = "%d/%m/%Y" if "/" in texto else "%Y-%m-%d"
    return pd.to_datetime(texto, format=formato, errors="coerce")


def _numero(serie):
    return (serie.astype("string").str.extract(r"(\d+(?:[.,]\d+)?)", expand=False)
                 .str.replace(",", ".", regex=False).astype(float))


def ler_vendas_brutas(caminho):
    """Lê um CSV de vendas em bruto, tudo como texto."""
    return pd.read_csv(caminho, dtype=str)


def limpar_vendas(bruto):
    """Limpa as vendas (a solução do Lab 5). Não altera o bruto."""
    out = bruto.drop_duplicates(subset="venda_id")
    out = out.assign(ilha=out["ilha"].map(_ilha), data=out["data"].map(_data),
                     quantidade=_numero(out["quantidade"]),
                     preco_unitario=_numero(out["preco_unitario"]))
    out = out.dropna(subset=["ilha", "data", "quantidade", "preco_unitario"])
    out = out.astype({"quantidade": int, "preco_unitario": int})
    return out.reset_index(drop=True)


def ler_clientes(caminho=f"{PASTA_HISTORICO}/clientes.sqlite"):
    """Lê a tabela clientes (cliente_id, nome, tipo, ilha, data_registo)."""
    conn = sqlite3.connect(caminho)
    df = pd.read_sql_query("SELECT * FROM clientes", conn)
    conn.close()
    return df


# ------------------------------------------------------------------ Lab 9: modelo
def _variaveis(vendas, clientes, data_corte):
    """Variáveis de cada cliente, calculadas SÓ com vendas antes da data de corte."""
    corte = pd.Timestamp(data_corte)
    passado = vendas[vendas["data"] < corte].assign(
        valor=lambda d: d["quantidade"] * d["preco_unitario"])
    ultimos_90 = passado[passado["data"] >= corte - pd.Timedelta(days=90)]
    por_cliente = passado.groupby("cliente_id").agg(ultima=("data", "max"))
    rec = ultimos_90.groupby("cliente_id").agg(compras_90d=("venda_id", "count"),
                                               valor_90d=("valor", "sum"))
    x = clientes.set_index("cliente_id").join(por_cliente, how="inner").join(rec).fillna(
        {"compras_90d": 0, "valor_90d": 0})
    x["dias_sem_comprar"] = (corte - x["ultima"]).dt.days
    x["antiguidade"] = (corte - pd.to_datetime(x["data_registo"])).dt.days
    for t in TIPOS:
        x[f"tipo_{t}"] = (x["tipo"] == t).astype(int)
    return x


COLUNAS_MODELO = ["dias_sem_comprar", "compras_90d", "valor_90d", "antiguidade"] + [
    f"tipo_{t}" for t in TIPOS]


def treinar_modelo_abandono():
    """Treina no PASSADO: variáveis até 1 de abril de 2025, alvo = não comprou
    de abril a junho. Devolve o modelo (floresta aleatória)."""
    vendas = limpar_vendas(ler_vendas_brutas(f"{PASTA_HISTORICO}/vendas_s1_2025.csv"))
    clientes = ler_clientes()
    x = _variaveis(vendas, clientes, "2025-04-01")
    depois = vendas[(vendas["data"] >= "2025-04-01") & (vendas["data"] < "2025-07-01")]
    y = (~x.index.isin(depois["cliente_id"])).astype(int)
    modelo = make_pipeline(StandardScaler(),
                           RandomForestClassifier(n_estimators=200, random_state=42))
    modelo.fit(x[COLUNAS_MODELO], y)
    return modelo


def prever_risco(modelo, vendas, clientes, data_corte):
    """Probabilidade de abandono de cada cliente na data de corte (o PRESENTE).
    Devolve DataFrame: cliente_id, nome, tipo, ilha, dias_sem_comprar, prob_abandono."""
    x = _variaveis(vendas, clientes, data_corte)
    prob = modelo.predict_proba(x[COLUNAS_MODELO])[:, 1]
    return (x.assign(prob_abandono=prob.round(3))
             .reset_index()[["cliente_id", "nome", "tipo", "ilha", "dias_sem_comprar",
                             "prob_abandono"]])
