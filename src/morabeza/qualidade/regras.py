"""Lab 7 · Regras de negócio da Morabeza (VEM PRONTO E ESTÁ CERTO).

O teu trabalho NÃO é mexer aqui: é escrever testes, em tests/test_regras_lab7.py,
que provem que estas regras funcionam e que apanhem versões com erros (mutantes).
"""


def margem(preco_venda, custo):
    """Margem = (preço de venda - custo) / preço de venda, com 3 casas decimais.

    margem(100, 60) -> 0.4
    Preço de venda igual ou menor que 0 -> ValueError.
    """
    if preco_venda <= 0:
        raise ValueError("O preço de venda tem de ser maior que 0")
    return round((preco_venda - custo) / preco_venda, 3)


def classe_cliente(faturacao_anual):
    """Classe do cliente pela faturação anual, em CVE.

    menos de 100 000            -> "Bronze"
    de 100 000 a 499 999        -> "Prata"
    500 000 ou mais             -> "Ouro"
    Faturação negativa          -> ValueError
    """
    if faturacao_anual < 0:
        raise ValueError("A faturação não pode ser negativa")
    if faturacao_anual >= 500_000:
        return "Ouro"
    if faturacao_anual >= 100_000:
        return "Prata"
    return "Bronze"


def desconto(quantidade, classe):
    """Desconto (entre 0 e 1) de uma encomenda.

    Pela quantidade:  menos de 10 -> 0   ·   10 a 49 -> 0.05   ·   50 ou mais -> 0.10
    Clientes "Ouro" têm mais 0.05.
    O desconto total nunca passa de 0.12.
    """
    if quantidade >= 50:
        d = 0.10
    elif quantidade >= 10:
        d = 0.05
    else:
        d = 0.0
    if classe == "Ouro":
        d += 0.05
    return round(min(d, 0.12), 2)
