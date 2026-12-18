"""Lab 10 · Testes do relatório (não alteres este ficheiro).

    pytest tests/test_relatorio_lab10.py -v
"""
import pandas as pd
import pytest

from morabeza import kit
from morabeza.relatorio import DadosInvalidos, indicadores, main, top_risco, verificar

JULHO = "data/julho_2025/vendas_julho_2025.csv"
VAZIO = "data/julho_2025/vendas_julho_vazio.csv"


@pytest.fixture(scope="module")
def julho():
    return kit.limpar_vendas(kit.ler_vendas_brutas(JULHO))


@pytest.fixture(scope="module")
def clientes():
    return kit.ler_clientes()


def test_verificar_aceita_e_recusa(julho):
    verificar(julho)  # dados bons: não pode dar erro
    with pytest.raises(DadosInvalidos):
        verificar(julho.head(0))
    with pytest.raises(DadosInvalidos):
        verificar(julho.drop(columns="ilha"))


def test_indicadores_de_julho(julho, clientes):
    ind = indicadores(julho, clientes)
    assert ind["n_vendas"] == 1409
    assert ind["faturacao"] == 7_104_450
    assert list(ind["por_ilha"])[0] == "Santiago"
    assert ind["por_ilha"]["Santiago"] == 3_132_294


def test_peso_de_cada_tipo_de_cliente(julho, clientes):
    pct = indicadores(julho, clientes)["pct_tipo"]
    assert list(pct)[0] == "HORECA"
    assert pct["HORECA"] == 55.9
    assert abs(sum(pct.values()) - 100) < 0.5


def test_top_risco():
    risco = pd.DataFrame({"cliente_id": [f"C{i:04d}" for i in range(15)],
                          "prob_abandono": [0.1, 0.9, 0.3, 0.7, 0.5, 0.2, 0.8, 0.05,
                                            0.6, 0.4, 0.95, 0.15, 0.65, 0.35, 0.55]})
    copia = risco.copy()
    top = top_risco(risco)
    assert len(top) == 10
    assert list(top["prob_abandono"]) == sorted(top["prob_abandono"], reverse=True)
    assert top.loc[0, "prob_abandono"] == 0.95
    assert list(top.index) == list(range(10))
    pd.testing.assert_frame_equal(risco, copia)
    assert len(top_risco(risco, n=3)) == 3


def test_main_gera_o_relatorio(tmp_path, capsys):
    saida = tmp_path / "relatorio.md"
    assert main([JULHO, str(saida)]) == 0
    texto = saida.read_text(encoding="utf-8")
    assert "7 104 450 CVE" in texto and "| Santiago |" in texto and "HORECA" in texto
    assert texto.count("| C0") == 10


def test_main_falha_com_clareza(tmp_path, capsys):
    assert main([VAZIO, str(tmp_path / "r.md")]) == 1
    assert "ERRO" in capsys.readouterr().out
    assert main(["nao_existe.csv", str(tmp_path / "r.md")]) == 2
    assert "não encontrado" in capsys.readouterr().out
