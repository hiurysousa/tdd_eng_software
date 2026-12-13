"""Funções auxiliares internas de validação do núcleo de domínio."""

from __future__ import annotations

from datetime import date, datetime


def validar_texto_obrigatorio(valor: object, campo: str) -> str:
    """Garante que o valor é str não vazio e retorna o texto sem espaços externos."""
    if not isinstance(valor, str):
        raise ValueError(f"{campo} deve ser uma string.")
    texto = valor.strip()
    if not texto:
        raise ValueError(f"{campo} não pode ser vazio nem composto apenas por espaços.")
    return texto


def validar_data(valor: object, campo: str) -> date:
    """Garante que o valor é estritamente datetime.date (rejeitando datetime.datetime)."""
    if not isinstance(valor, date) or isinstance(valor, datetime):
        raise ValueError(f"{campo} deve ser uma instância de datetime.date.")
    return valor


def validar_inteiro(valor: object, campo: str) -> int:
    """Garante que o valor é estritamente int (rejeitando bool)."""
    if not isinstance(valor, int) or isinstance(valor, bool):
        raise ValueError(f"{campo} deve ser um número inteiro.")
    return valor
