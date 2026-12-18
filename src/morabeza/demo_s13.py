"""Demonstração da Sessão 13 (o formador corre isto ao vivo).

    python -m morabeza.demo_s13

1. Fuga de informação: uma variável que espreita o futuro dá exatidão de 100%.
2. A exatidão engana: um "modelo" que diz sempre "ninguém sai" acerta 90%.
"""
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split

PASTA = "data/lab9"
CORTE, FIM = pd.Timestamp("2025-04-01"), pd.Timestamp("2025-07-01")


def main():
    vendas = pd.read_csv(f"{PASTA}/vendas_s1_2025_limpas.csv", parse_dates=["data"])
    clientes = pd.read_csv(f"{PASTA}/clientes.csv").set_index("cliente_id")
    passado = vendas[vendas["data"] < CORTE]
    futuro = vendas[(vendas["data"] >= CORTE) & (vendas["data"] < FIM)]

    y = pd.Series(1, index=clientes.index, name="abandono")
    y[y.index.isin(futuro["cliente_id"])] = 0
    x = pd.DataFrame(index=clientes.index)
    x["dias_sem_comprar"] = (CORTE - passado.groupby("cliente_id")["data"].max()).dt.days
    x["compras_antes"] = passado.groupby("cliente_id").size()
    x = x.fillna(180)

    print(f"Clientes: {len(y)} · abandonos: {y.sum()} ({y.mean():.0%})\n")

    print("1) FUGA DE INFORMAÇÃO")
    for nome, colunas in [("só o passado", x),
                          ("+ compras DEPOIS do corte", x.assign(
                              compras_depois=futuro.groupby("cliente_id").size()).fillna(0))]:
        xt, xs, yt, ys = train_test_split(colunas, y, test_size=0.25, stratify=y, random_state=42)
        m = RandomForestClassifier(random_state=42).fit(xt, yt)
        print(f"   {nome:28s} exatidão no teste = {accuracy_score(ys, m.predict(xs)):.0%}")
    print("   -> 100% é bom demais: o modelo está a espreitar o futuro.\n")

    print("2) A EXATIDÃO ENGANA")
    xt, xs, yt, ys = train_test_split(x, y, test_size=0.25, stratify=y, random_state=42)
    preguicoso = DummyClassifier(strategy="most_frequent").fit(xt, yt)
    p = preguicoso.predict(xs)
    print(f"   'Ninguém sai': exatidão = {accuracy_score(ys, p):.0%}, "
          f"sensibilidade = {recall_score(ys, p):.0%}")
    print("   -> acerta 90% e não apanha UM único cliente que sai.")


if __name__ == "__main__":
    main()
