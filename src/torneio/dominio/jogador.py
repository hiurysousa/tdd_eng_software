"""Entidade Jogador do núcleo de domínio."""

from __future__ import annotations

from datetime import date


class Jogador:
    """Representa um jogador elegível para participação em torneios de xadrez."""

    def __init__(
        self,
        id: str,
        nome: str,
        data_nascimento: date,
        rating_fide: int | None = None,
    ) -> None:
        raise NotImplementedError

    @property
    def id(self) -> str:
        raise NotImplementedError

    @property
    def nome(self) -> str:
        raise NotImplementedError

    @property
    def data_nascimento(self) -> date:
        raise NotImplementedError

    @property
    def rating_fide(self) -> int | None:
        raise NotImplementedError

    def calcular_idade(self, data_referencia: date) -> int:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        raise NotImplementedError
