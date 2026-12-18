"""Testes do Laboratório 8 (Sessão 12). Corre: pytest tests/test_s08_segmentacao.py -v"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from morabeza import segmentacao as seg

PASTA = Path(__file__).parent.parent / "data" / "tabelas"


@pytest.fixture(scope="module")
def rfm():
    vendas = pd.read_csv(PASTA / "vendas.csv", parse_dates=["data"])
    clientes = pd.read_csv(PASTA / "clientes.csv")
    return seg.calcular_rfm(vendas, clientes)


def test_calcular_rfm(rfm):
    assert rfm.shape == (477, 5), "uma linha por cliente com compras e 5 colunas"
    assert list(rfm.columns) == ["recencia", "frequencia", "valor", "ticket_medio", "tipo"]
    assert rfm["valor"].sum() == 171752890
    assert rfm["frequencia"].sum() == 33788
    assert rfm["recencia"].min() >= 1


def test_preprocessador_normaliza_e_codifica(rfm):
    X = seg.criar_preprocessador().fit_transform(rfm)
    assert X.shape == (477, 7), "4 colunas numéricas normalizadas + 3 tipos de cliente codificados"
    assert np.allclose(X[:, :4].mean(axis=0), 0, atol=1e-9), "as numéricas devem ficar com média 0"


def test_avaliar_k(rfm):
    tabela = seg.avaliar_k(rfm)
    assert list(tabela["k"]) == list(range(2, 9))
    assert tabela["inercia"].is_monotonic_decreasing, "a inércia desce sempre que k aumenta"
    assert tabela.loc[tabela["silhueta"].idxmax(), "k"] == 2
    assert tabela.set_index("k").loc[3, "silhueta"] == pytest.approx(0.363, abs=0.01)


def test_segmentar(rfm):
    segmentos = seg.segmentar(rfm, 3)
    assert segmentos.index.equals(rfm.index)
    assert sorted(segmentos.value_counts().tolist()) == [74, 92, 311]


def test_perfil_segmentos(rfm):
    perfil = seg.perfil_segmentos(rfm, seg.segmentar(rfm, 3))
    assert len(perfil) == 3 and perfil["clientes"].sum() == 477
    perdidos = perfil.loc[perfil["recencia"].idxmax()]
    assert perdidos["clientes"] == 92 and perdidos["recencia"] > 200
    grandes = perfil.loc[perfil["valor"].idxmax()]
    assert grandes["pct_horeca"] > 75


# ---------------------------------------------------------------- Extensão (aparece SKIPPED se por fazer)

def test_extensao_pca(rfm):
    try:
        coords, var = seg.pca_2d(rfm)
    except NotImplementedError:
        pytest.skip("extensão por fazer")
    assert list(coords.columns) == ["pc1", "pc2"] and len(coords) == 477
    assert var == pytest.approx([0.472, 0.259], abs=0.01)


def test_extensao_grafico(rfm, tmp_path):
    try:
        coords, _ = seg.pca_2d(rfm)
        seg.grafico_segmentos(coords, seg.segmentar(rfm, 3), str(tmp_path / "segmentos.png"))
    except NotImplementedError:
        pytest.skip("extensão por fazer")
    assert (tmp_path / "segmentos.png").stat().st_size > 10_000
