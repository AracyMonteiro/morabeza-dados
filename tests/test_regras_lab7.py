"""Lab 7 · Parte A · OS TEUS TESTES às regras de negócio.

Cada teste recebe a fixture `regras` (vem do conftest.py) e usa as funções assim:
    regras.margem(...), regras.classe_cliente(...), regras.desconto(...)

Corre:      pytest tests/test_regras_lab7.py -v        (todos têm de passar)
Depois:     python scripts/cacar_mutantes.py           (têm de apanhar os 4 mutantes)
"""
import pytest


# ---------------------------------------------------------------- MODELO (vem feito)
# Um teste com parametrize: a mesma função de teste corre 3 vezes, uma por linha.
@pytest.mark.parametrize(
    "preco, custo, esperado",
    [
        (100, 60, 0.4),     # valor normal
        (250, 200, 0.2),    # outro valor normal
        (80, 80, 0.0),      # fronteira: vender ao preço de custo
    ],
)
def test_margem_valores_normais(regras, preco, custo, esperado):
    assert regras.margem(preco, custo) == esperado


# ---------------------------------------------------------------- A TUA VEZ
# test_margem_preco_zero_da_erro
#         Com pytest.raises(ValueError), confirma que regras.margem(0, 50) dá erro.
def test_margem_preco_zero_da_erro(regras):
    with pytest.raises(ValueError):
        regras.margem(0, 50)


# test_classe_cliente (com parametrize)
#         Testa valores normais E as fronteiras: 0, 99_999, 100_000, 499_999, 500_000, 2_000_000
@pytest.mark.parametrize(
    "faturacao, esperado",
    [
        (0, "Bronze"),
        (99_999, "Bronze"),
        (100_000, "Prata"),
        (499_999, "Prata"),
        (500_000, "Ouro"),
        (2_000_000, "Ouro"),
    ],
)
def test_classe_cliente(regras, faturacao, esperado):
    assert regras.classe_cliente(faturacao) == esperado

# test_classe_negativa_da_erro
#         regras.classe_cliente(-1) tem de dar ValueError.

def test_classe_negativa_da_erro(regras):
    with pytest.raises(ValueError):
        regras.classe_cliente(-1)
#test_desconto (com parametrize)
#         Testa: (5, "Bronze") -> 0.0 · (10, "Bronze") -> 0.05 · (50, "Prata") -> 0.10
#                (10, "Ouro") -> 0.10 · (50, "Ouro") -> 0.12  (o máximo!)
@pytest.mark.parametrize(
    "quantidade, classe, esperado",
    [
        (5, "Bronze", 0.0),
        (10, "Bronze", 0.05),
        (50, "Prata", 0.10),
        (10, "Ouro", 0.10),
        (50, "Ouro", 0.12),
    ],
)
def test_desconto(regras, quantidade, classe, esperado):
    assert regras.desconto(quantidade, classe) == esperado