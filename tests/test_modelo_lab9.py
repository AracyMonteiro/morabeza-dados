"""Lab 9 · 9 testes. Corre:  pytest tests/test_modelo_lab9.py -v"""
import pandas as pd
import pytest
from sklearn.pipeline import Pipeline

from morabeza import modelo as m


@pytest.fixture(scope="module")
def dados():
    return m.ler_dados()


def test_variaveis_uma_linha_por_cliente(dados):
    vendas, clientes = dados
    x = m.variaveis(vendas, clientes)
    assert len(x) == 477
    assert list(x.columns) == m.NUMERICAS + m.CATEGORICAS
    assert x[m.NUMERICAS].isna().sum().sum() == 0


def test_variaveis_de_um_cliente(dados):
    vendas, clientes = dados
    c1 = m.variaveis(vendas, clientes).loc["C0001"]
    assert c1["dias_sem_comprar"] == 19
    assert c1["compras_90d"] == 7
    assert c1["valor_90d"] == 77_969
    assert c1["antiguidade"] == 875
    assert c1["tipo"] == "HORECA"


def test_variaveis_sem_fuga_de_informacao(dados):
    """Uma venda DEPOIS do corte não pode mudar as variáveis."""
    vendas, clientes = dados
    antes = m.variaveis(vendas, clientes)
    venda_futura = pd.DataFrame({"venda_id": ["V999999"], "data": [pd.Timestamp("2025-05-10")],
                                 "cliente_id": ["C0001"], "produto_id": ["P001"], "ilha": ["Santiago"],
                                 "quantidade": [1000], "preco_unitario": [1000]})
    depois = m.variaveis(pd.concat([vendas, venda_futura], ignore_index=True), clientes)
    pd.testing.assert_frame_equal(antes, depois)


def test_alvo(dados):
    vendas, clientes = dados
    y = m.alvo(vendas, clientes)
    assert len(y) == 477
    assert y.name == "abandono"
    assert set(y.unique()) == {0, 1}
    assert y.sum() == 48
    assert y["C0001"] == 0


def test_dividir_com_stratify(dados):
    vendas, clientes = dados
    x, y = m.variaveis(vendas, clientes), m.alvo(vendas, clientes)
    x_treino, x_teste, y_treino, y_teste = m.dividir(x, y)
    assert (len(x_treino), len(x_teste)) == (357, 120)
    assert (y_treino.sum(), y_teste.sum()) == (36, 12)


def test_tres_modelos():
    modelos = m.criar_modelos()
    assert set(modelos) == {"logistica", "arvore", "floresta"}
    for modelo in modelos.values():
        assert isinstance(modelo, Pipeline)
        assert modelo.steps[0][0] == "prep"   # o pré-processamento fica DENTRO do pipeline


@pytest.fixture(scope="module")
def treinados(dados):
    vendas, clientes = dados
    x, y = m.variaveis(vendas, clientes), m.alvo(vendas, clientes)
    x_treino, x_teste, y_treino, y_teste = m.dividir(x, y)
    modelos = {nome: mod.fit(x_treino, y_treino) for nome, mod in m.criar_modelos().items()}
    return modelos, x, y, x_teste, y_teste


def test_avaliar_cinco_metricas(treinados):
    modelos, x, y, x_teste, y_teste = treinados
    metricas = m.avaliar(modelos["floresta"], x_teste, y_teste)
    assert list(metricas) == ["exatidao", "precisao", "sensibilidade", "f1", "auc"]
    assert all(0 <= v <= 1 for v in metricas.values())
    assert metricas["auc"] > 0.70           # ≈ 0.765
    assert metricas["sensibilidade"] > 0.4  # apanha mais de 4 em cada 10 que saem
    assert m.avaliar(modelos["logistica"], x_teste, y_teste)["sensibilidade"] > 0.6


def test_validacao_cruzada(treinados):
    modelos, x, y, x_teste, y_teste = treinados
    media = m.validacao_cruzada(m.criar_modelos()["floresta"], x, y)
    assert 0.65 < media < 0.85               # ≈ 0.735


def test_guardar_e_carregar(treinados, tmp_path):
    modelos, x, y, x_teste, y_teste = treinados
    caminho = tmp_path / "modelo_abandono.joblib"
    m.guardar(modelos["floresta"], caminho)
    assert caminho.exists()
    lido = m.carregar(caminho)
    assert (lido.predict_proba(x_teste) == modelos["floresta"].predict_proba(x_teste)).all()
