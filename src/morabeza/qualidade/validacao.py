"""Lab 7 · Parte B · Expectativas de qualidade dos dados (Great Expectations).

Um teste verifica o CÓDIGO. Uma expectativa verifica os DADOS que chegam:
"o venda_id é único", "a quantidade está entre 1 e 500", ...

Corre:   pytest tests/test_lab7_verificacao.py -v
Vê:      python scripts/validar_ficheiros.py
"""
import great_expectations as gx
from great_expectations.data_context.types.base import ProgressBarsConfig

ILHAS_VALIDAS = ["Santiago", "São Vicente", "Sal", "Boa Vista", "Fogo", "Santo Antão"]


def expectativas():
    """Devolve a lista das 6 expectativas sobre as vendas limpas.

    1. venda_id é único                             (VEM FEITA, é o modelo)
    2. cliente_id nunca está vazio                  ExpectColumnValuesToNotBeNull
    3. quantidade entre 1 e 500                     ExpectColumnValuesToBeBetween
    4. preco_unitario entre 1 e 20 000              ExpectColumnValuesToBeBetween
    5. ilha é uma das ILHAS_VALIDAS                 ExpectColumnValuesToBeInSet
    6. cliente_id tem o formato C + 4 dígitos       ExpectColumnValuesToMatchRegex, regex r"^C\\d{4}$"
    """
    return [
    # 1. venda_id é único
    gx.expectations.ExpectColumnValuesToBeUnique(
        column="venda_id"
    ),

    # 2. cliente_id nunca está vazio
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="cliente_id"
    ),

    # 3. quantidade entre 1 e 500
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="quantidade",
        min_value=1,
        max_value=500,
    ),

    # 4. preco_unitario entre 1 e 20 000
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="preco_unitario",
        min_value=1,
        max_value=20_000,
    ),

    # 5. ilha pertence à lista de ilhas válidas
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="ilha",
        value_set=ILHAS_VALIDAS,
    ),

    # 6. cliente_id tem o formato C seguido de 4 dígitos
    gx.expectations.ExpectColumnValuesToMatchRegex(
        column="cliente_id",
        regex=r"^C\d{4}$",
    ),
]


def validar(df):
    """(VEM PRONTA) Valida o DataFrame com as expectativas.

    Devolve (sucesso, falhadas): sucesso é True/False; falhadas é a lista das
    expectativas que falharam, por exemplo ["expect_column_values_to_be_unique (venda_id)"].
    """
    contexto = gx.get_context(mode="ephemeral")
    contexto.variables.progress_bars = ProgressBarsConfig(globally=False)
    lote = (
        contexto.data_sources.add_pandas("morabeza")
        .add_dataframe_asset("vendas")
        .add_batch_definition_whole_dataframe("todas")
        .get_batch(batch_parameters={"dataframe": df})
    )
    suite = gx.ExpectationSuite(name="vendas_morabeza")
    for expectativa in expectativas():
        suite.add_expectation(expectativa)
    resultado = lote.validate(suite)
    falhadas = [
        f"{r.expectation_config.type} ({r.expectation_config.kwargs.get('column')})"
        for r in resultado.results
        if not r.success
    ]
    return resultado.success, falhadas
