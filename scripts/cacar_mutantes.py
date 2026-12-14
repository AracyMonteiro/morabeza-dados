"""Lab 7 · Caça aos mutantes.

Corre os TEUS testes (tests/test_regras_lab7.py) contra as regras certas e
contra 4 versões com erros escondidos. Um bom conjunto de testes:
  - passa com as regras certas;
  - FALHA com cada mutante (= "apanhou-o").

    python scripts/cacar_mutantes.py
"""
import os
import subprocess
import sys

TESTES = "tests/test_regras_lab7.py"
MUTANTES = {
    "m1": "mutantes/m1.py",
    "m2": "mutantes/m2.py",
    "m3": "mutantes/m3.py",
    "m4": "mutantes/m4.py",
}


def correr(mutante=None):
    env = dict(os.environ)
    env.pop("LAB7_MUTANTE", None)
    if mutante:
        env["LAB7_MUTANTE"] = mutante
    r = subprocess.run([sys.executable, "-m", "pytest", TESTES, "-q", "-p", "no:cacheprovider"],
                       env=env, capture_output=True, text=True)
    return r.returncode


if __name__ == "__main__":
    if correr() != 0:
        print("Os teus testes falham com as regras CERTAS. Corrige-os primeiro:")
        print(f"    pytest {TESTES} -v")
        sys.exit(1)
    print("Regras certas: os teus testes passam. Bom.\n")
    apanhados = 0
    for nome, caminho in MUTANTES.items():
        apanhou = correr(caminho) != 0
        apanhados += apanhou
        print(f"  {nome}: {'APANHADO' if apanhou else 'escapou  <- falta um teste'}")
    print(f"\n{apanhados} de {len(MUTANTES)} mutantes apanhados.")
    sys.exit(0 if apanhados == len(MUTANTES) else 1)
