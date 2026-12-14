"""Lab 7 · VERIFICAÇÃO (não alteres este ficheiro).

    pytest tests/test_lab7_verificacao.py -v
"""
import os
import subprocess
import sys

import pandas as pd
import pytest

from morabeza.qualidade.validacao import expectativas, validar

TESTES_DO_FORMANDO = "tests/test_regras_lab7.py"


def _correr_testes(mutante=None):
    env = dict(os.environ)
    env.pop("LAB7_MUTANTE", None)
    if mutante:
        env["LAB7_MUTANTE"] = mutante
    r = subprocess.run([sys.executable, "-m", "pytest", TESTES_DO_FORMANDO, "-q", "-p", "no:cacheprovider"],
                       env=env, capture_output=True, text=True)
    return r.returncode


# ------------------------------------------------------------------ Parte A
def test_parte_a_os_teus_testes_passam_com_as_regras_certas():
    assert _correr_testes() == 0, "Os teus testes falham com as regras certas: pytest tests/test_regras_lab7.py -v"


@pytest.mark.parametrize("mutante", ["m1", "m2", "m3", "m4"])
def test_parte_a_os_teus_testes_apanham_o_mutante(mutante):
    assert _correr_testes(f"mutantes/{mutante}.py") != 0, f"O mutante {mutante} escapou: falta um teste"


# ------------------------------------------------------------------ Parte B
def _ler(nome):
    return pd.read_csv(f"data/qualidade/{nome}", dtype={"venda_id": str, "cliente_id": str})


def test_parte_b_sao_seis_expectativas():
    assert len(expectativas()) == 6


def test_parte_b_dados_limpos_passam():
    sucesso, falhadas = validar(_ler("vendas_limpas.csv"))
    assert sucesso, f"Os dados limpos deviam passar. Falharam: {falhadas}"


def test_parte_b_dados_suspeitos_apanhados_pelas_seis():
    sucesso, falhadas = validar(_ler("vendas_suspeitas.csv"))
    assert not sucesso
    assert len(falhadas) == 6, f"Só falharam {len(falhadas)} de 6: {falhadas}"
