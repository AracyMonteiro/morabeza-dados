"""Ver a limpeza a acontecer, passo a passo.

    python scripts/ver_limpeza.py
"""
import pandas as pd

from morabeza.etl import extrair, transformar as t


def passo(titulo, funcao):
    print(titulo)
    try:
        funcao()
    except NotImplementedError:
        print("  (esta função ainda não está feita)")
    print()


bruto = extrair.ler_vendas_csv("data/fontes_s1_2025/vendas_s1_2025.csv")
print("BRUTO:", len(bruto), "linhas\n")


def ilhas():
    for ilha in ["Stgo", "SANTIAGO", "  S. Vicente", "Sao Vicente", "Boavista", "Maio"]:
        print(f"  {ilha!r:16} → {t.normalizar_ilha(ilha)!r}")


def datas():
    for data in ["2025-03-01", "01/03/2025", "29/02/2025"]:
        print(f"  {data!r:14} → {t.normalizar_data(data)}")


def numeros():
    amostra = pd.Series(["12", "12 un", "7 cx", "1250 CVE", None])
    print(pd.DataFrame({"antes": amostra, "depois": t.limpar_numero(amostra)}).to_string())


def duplicados():
    print("  antes:", len(bruto), "linhas · depois:", len(t.remover_duplicados(bruto)), "linhas")


passo("== 1. normalizar_ilha: antes → depois ==", ilhas)
passo("== 2. normalizar_data: antes → depois ==", datas)
passo("== 3. limpar_numero (vem pronta): antes → depois ==", numeros)
passo("== 4. remover_duplicados ==", duplicados)

print("== 5. limpar_vendas, passo a passo ==")
try:
    limpo = t.limpar_vendas(bruto)
except NotImplementedError:
    print("  (limpar_vendas ainda não está feita)")
    raise SystemExit
sem_dup = t.remover_duplicados(bruto)
print("  depois de remover duplicados:", len(sem_dup), "linhas")
normal = sem_dup.assign(
    ilha=sem_dup["ilha"].map(t.normalizar_ilha),
    data=sem_dup["data"].map(t.normalizar_data),
    quantidade=t.limpar_numero(sem_dup["quantidade"]),
    preco_unitario=t.limpar_numero(sem_dup["preco_unitario"]),
)
print("  depois de normalizar, vazios por coluna:")
print(normal[["ilha", "data", "quantidade", "preco_unitario"]].isna().sum().to_string())
print("  depois do dropna e astype:", len(limpo), "linhas\n")

print("== 6. a mesma venda, antes e depois ==")
venda_id = bruto.loc[bruto["quantidade"].str.contains("un", na=False), "venda_id"].iloc[0]
print(bruto[bruto["venda_id"] == venda_id][["venda_id", "data", "ilha", "quantidade", "preco_unitario"]].to_string(index=False))
print(limpo[limpo["venda_id"] == venda_id][["venda_id", "data", "ilha", "quantidade", "preco_unitario"]].to_string(index=False))

print("\n== 7. ilhas: antes 25 grafias, depois ==")
print(limpo["ilha"].value_counts().to_string())
print("\nFaturação do semestre:", (limpo["quantidade"] * limpo["preco_unitario"]).sum(), "CVE")
print("O bruto ficou igual?", len(bruto) == 9896 and bruto["ilha"].nunique() == 25)
