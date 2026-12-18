"""Lab 9 · Modelo de abandono de clientes da Morabeza.

Pergunta: a 1 de abril de 2025, que clientes vão deixar de comprar nos 3 meses seguintes?
  - variáveis: SÓ com vendas ANTES de 1 de abril (o passado)
  - alvo:      comprou ou não entre 1 de abril e 30 de junho (o futuro)

Testa com:   pytest tests/test_modelo_lab9.py -v
"""
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA_CORTE = "2025-04-01"   # o "hoje" do modelo
DATA_FIM = "2025-07-01"     # até quando olhamos para o futuro
NUMERICAS = ["dias_sem_comprar", "compras_90d", "valor_90d", "antiguidade"]
CATEGORICAS = ["tipo"]
PASTA = "data/lab9"


# ------------------------------------------------------------- (VÊM PRONTAS)
def ler_dados(pasta=PASTA):
    """(VEM PRONTA) Vendas do 1.º semestre de 2025 (já limpas) e clientes."""
    vendas = pd.read_csv(f"{pasta}/vendas_s1_2025_limpas.csv", parse_dates=["data"])
    clientes = pd.read_csv(f"{pasta}/clientes.csv")
    return vendas, clientes


def compras_ultimos_90d(passado, corte):
    """(VEM PRONTA) Número de compras de cada cliente nos 90 dias antes do corte."""
    recentes = passado[passado["data"] >= corte - pd.Timedelta(days=90)]
    return recentes.groupby("cliente_id").size()


def antiguidade(clientes, corte):
    """(VEM PRONTA) Dias desde o registo do cliente até ao corte."""
    return (corte - pd.to_datetime(clientes["data_registo"])).dt.days


def preprocessador():
    """(VEM PRONTA) Escala as numéricas e transforma o tipo em colunas 0/1."""
    return ColumnTransformer([
        ("num", StandardScaler(), NUMERICAS),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ])


# ------------------------------------------------------------- 1. variaveis
def variaveis(vendas, clientes, data_corte=DATA_CORTE):
    """Uma linha por cliente (índice cliente_id), com as colunas NUMERICAS + CATEGORICAS.
    Usa SÓ as vendas ANTES da data de corte (senão há fuga de informação).
      dias_sem_comprar: dias entre a última compra e o corte (180 se nunca comprou)
      compras_90d:      (pronta) compras_ultimos_90d(passado, corte), 0 se não comprou
      valor_90d:        soma de quantidade × preco_unitario nos 90 dias antes do corte, 0 se não comprou
      antiguidade:      (pronta) antiguidade(clientes, corte)
      tipo:             vem da tabela clientes
    """
    corte = pd.Timestamp(data_corte)

    # Só usamos vendas anteriores à data de corte.
    passado = vendas[vendas["data"] < corte].copy()

    # Criar a tabela base com todos os clientes.
    resultado = clientes.set_index("cliente_id").copy()

    # Última compra de cada cliente antes do corte.
    ultima_compra = passado.groupby("cliente_id")["data"].max()

    # Dias desde a última compra.
    resultado["dias_sem_comprar"] = (
        corte - resultado.index.to_series().map(ultima_compra)
    ).dt.days

    # Clientes sem compras anteriores recebem o valor 180.
    resultado["dias_sem_comprar"] = (
        resultado["dias_sem_comprar"].fillna(180)
    )

    # Número de compras nos últimos 90 dias.
    resultado["compras_90d"] = (
        compras_ultimos_90d(passado, corte)
        .reindex(resultado.index, fill_value=0)
    )

    # Valor total comprado nos últimos 90 dias.
    inicio_90d = corte - pd.Timedelta(days=90)

    recentes = passado[passado["data"] >= inicio_90d].copy()

    recentes["valor"] = (
        recentes["quantidade"] * recentes["preco_unitario"]
    )

    resultado["valor_90d"] = (
        recentes.groupby("cliente_id")["valor"]
        .sum()
        .reindex(resultado.index, fill_value=0)
    )

    # Antiguidade do cliente.
    resultado["antiguidade"] = antiguidade(
        clientes,
        corte,
    ).to_numpy()

    # Tipo de cliente.
    resultado["tipo"] = clientes.set_index("cliente_id")["tipo"]

    # Devolver apenas as colunas exigidas, pela ordem correta.
    return resultado[NUMERICAS + CATEGORICAS]


# ------------------------------------------------------------- 2. alvo
def alvo(vendas, clientes, data_corte=DATA_CORTE, data_fim=DATA_FIM):
    """Série com índice cliente_id e nome "abandono":
      1 se o cliente NÃO comprou entre data_corte e data_fim; 0 se comprou.
    """ 
    corte = pd.Timestamp(data_corte)
    fim = pd.Timestamp(data_fim)

    # Compras realizadas entre 1 de abril e 30 de junho.
    futuro = vendas[
        (vendas["data"] >= corte)
        & (vendas["data"] < fim)
    ]

    # Clientes que fizeram pelo menos uma compra no período.
    clientes_com_compra = set(futuro["cliente_id"].unique())

    # 1 = abandono; 0 = continuou a comprar.
    resultado = (
        ~clientes["cliente_id"].isin(clientes_com_compra)
    ).astype(int)

    resultado.index = clientes["cliente_id"]
    resultado.name = "abandono"

    return resultado

# ------------------------------------------------------------- 3. dividir
def dividir(x, y):
    """Treino 75% e teste 25%, com stratify=y e random_state=42.
    Devolve x_treino, x_teste, y_treino, y_teste.
    """
    return train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

# ------------------------------------------------------------- 4. criar_modelos
def criar_modelos():
    """Dicionário com 3 Pipelines (preprocessador + modelo), todos com class_weight="balanced":
      "logistica": LogisticRegression(max_iter=1000)
      "arvore":    DecisionTreeClassifier(max_depth=3, random_state=42)
      "floresta":  RandomForestClassifier(n_estimators=200, min_samples_leaf=5, random_state=42)
    """
    classificadores = {
        "logistica": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
        ),
        "arvore": DecisionTreeClassifier(
            max_depth=3,
            random_state=42,
            class_weight="balanced",
        ),
        "floresta": RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=5,
            random_state=42,
            class_weight="balanced",
        ),
    }

    return {
        nome: Pipeline([
            ("prep", preprocessador()),
            ("modelo", classificador),
        ])
        for nome, classificador in classificadores.items()
    }


# ------------------------------------------------------------- 5. avaliar
def avaliar(modelo, x_teste, y_teste):
    """Dicionário com 5 métricas, arredondadas a 3 casas:
      exatidao, precisao, sensibilidade, f1, auc
    (a auc usa as probabilidades: modelo.predict_proba(x_teste)[:, 1])
    """
    previsoes = modelo.predict(x_teste)
    probabilidades = modelo.predict_proba(x_teste)[:, 1]

    metricas = {
        "exatidao": accuracy_score(y_teste, previsoes),
        "precisao": precision_score(
            y_teste, previsoes, zero_division=0
        ),
        "sensibilidade": recall_score(
            y_teste, previsoes, zero_division=0
        ),
        "f1": f1_score(
            y_teste, previsoes, zero_division=0
        ),
        "auc": roc_auc_score(y_teste, probabilidades),
    }

    return {
        nome: round(valor, 3)
        for nome, valor in metricas.items()
    }


# ------------------------------------------------------------- 6. validacao_cruzada
def validacao_cruzada(modelo, x, y):
    """Média da AUC em validação cruzada com 5 partes (cv=5), arredondada a 3 casas."""
    resultados = cross_val_score(
        modelo,
        x,
        y,
        cv=5,
        scoring="roc_auc",
    )

    return round(resultados.mean(), 3)


# ------------------------------------------------------------- 7. guardar e carregar
def guardar(modelo, caminho):
    """Guarda o modelo num ficheiro com joblib."""
    joblib.dump(modelo, caminho)


def carregar(caminho):
    """Lê o modelo guardado e devolve-o."""
    return joblib.load(caminho)
