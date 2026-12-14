"""Lab 7 · Valida os dois ficheiros de vendas e mostra o relatório.

    python scripts/validar_ficheiros.py
"""
import pandas as pd

from morabeza.qualidade.validacao import expectativas, validar

print(f"Tens {len(expectativas())} expectativas.\n")
for nome in ["vendas_limpas.csv", "vendas_suspeitas.csv"]:
    df = pd.read_csv(f"data/qualidade/{nome}", dtype={"venda_id": str, "cliente_id": str})
    sucesso, falhadas = validar(df)
    print(f"{nome}: {len(df)} linhas -> {'PASSA' if sucesso else 'FALHA'}")
    for f in falhadas:
        print("   falhou:", f)
    print()
