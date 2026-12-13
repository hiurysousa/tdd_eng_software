"""Entidade Torneio do núcleo de domínio."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from torneio.dominio.inscricao import Inscricao
    from torneio.dominio.jogador import Jogador


class Torneio:
    """Representa um torneio de xadrez e gerencia suas inscrições."""

    def __init__(
        self,
        id: str,
        nome: str,
        data_inicio: date,
        data_fim: date,
        data_referencia: date | None = None,
    ) -> None:
        raise NotImplementedError

    @property
    def id(self) -> str:
        raise NotImplementedError

    @property
    def nome(self) -> str:
        raise NotImplementedError

    @property
    def data_inicio(self) -> date:
        raise NotImplementedError

    @property
    def data_fim(self) -> date:
        raise NotImplementedError

    @property
    def data_referencia(self) -> date:
        raise NotImplementedError

    @property
    def inscricoes(self) -> tuple[Inscricao, ...]:
        raise NotImplementedError

    @property
    def participantes(self) -> tuple[Jogador, ...]:
        raise NotImplementedError

    def registrar_inscricao(self, inscricao: Inscricao) -> None:
        raise NotImplementedError

    def esta_inscrito(self, jogador: Jogador) -> bool:
        raise NotImplementedError

    def calcular_idade_jogador(self, jogador: Jogador) -> int:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        raise NotImplementedError
