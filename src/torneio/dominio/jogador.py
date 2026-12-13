"""Entidade Jogador do núcleo de domínio."""

from __future__ import annotations

from datetime import date

from torneio.dominio._validacoes import (
    validar_data,
    validar_inteiro,
    validar_texto_obrigatorio,
)

RATING_MINIMO = 0
RATING_MAXIMO = 3500


class Jogador:
    """Representa um jogador elegível para participação em torneios de xadrez."""

    def __init__(
        self,
        id: str,
        nome: str,
        data_nascimento: date,
        rating_fide: int | None = None,
    ) -> None:
        self._id = validar_texto_obrigatorio(id, "id")
        self._nome = validar_texto_obrigatorio(nome, "nome")
        self._data_nascimento = validar_data(data_nascimento, "data_nascimento")

        if rating_fide is not None:
            rating = validar_inteiro(rating_fide, "rating_fide")
            if rating < RATING_MINIMO or rating > RATING_MAXIMO:
                raise ValueError(
                    f"rating_fide deve estar entre {RATING_MINIMO} e {RATING_MAXIMO}."
                )
            self._rating_fide: int | None = rating
        else:
            self._rating_fide = None

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def data_nascimento(self) -> date:
        return self._data_nascimento

    @property
    def rating_fide(self) -> int | None:
        return self._rating_fide

    def calcular_idade(self, data_referencia: date) -> int:
        referencia = validar_data(data_referencia, "data_referencia")
        if referencia < self._data_nascimento:
            raise ValueError("data_referencia não pode ser anterior à data_nascimento.")

        anos = referencia.year - self._data_nascimento.year
        if (referencia.month, referencia.day) < (
            self._data_nascimento.month,
            self._data_nascimento.day,
        ):
            anos -= 1
        return anos

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Jogador):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)
