"""Fixtures partilhadas pelos testes.

A fixture `regras` dá o módulo das regras de negócio. Normalmente é
src/morabeza/qualidade/regras.py; quando o script de caça aos mutantes
corre, a variável LAB7_MUTANTE aponta para um ficheiro com erros.
"""
import importlib
import importlib.util
import os

import pytest


@pytest.fixture
def regras():
    caminho = os.environ.get("LAB7_MUTANTE")
    if not caminho:
        return importlib.import_module("morabeza.qualidade.regras")
    spec = importlib.util.spec_from_file_location("regras_mutante", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo
