"""Enum ResultadoPartida e entidade Partida do núcleo de domínio."""

from __future__ import annotations

from collections.abc import Sequence
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from torneio.dominio.jogador import Jogador
    from torneio.dominio.torneio import Torneio


class ResultadoPartida(Enum):
    """Possíveis resultados finais de uma partida de xadrez."""

    VITORIA_BRANCAS = "1-0"
    VITORIA_PRETAS = "0-1"
    EMPATE = "1/2-1/2"


class Partida:
    """Representa uma partida registrada entre dois participantes de um torneio."""

    def __init__(
        self,
        id: str,
        torneio: Torneio,
        brancas: Jogador,
        pretas: Jogador,
        resultado: ResultadoPartida,
        movimentos: Sequence[str] = (),
        relogio_brancas_segundos: int | None = None,
        relogio_pretas_segundos: int | None = None,
    ) -> None:
        raise NotImplementedError

    @property
    def id(self) -> str:
        raise NotImplementedError

    @property
    def torneio(self) -> Torneio:
        raise NotImplementedError

    @property
    def brancas(self) -> Jogador:
        raise NotImplementedError

    @property
    def pretas(self) -> Jogador:
        raise NotImplementedError

    @property
    def resultado(self) -> ResultadoPartida:
        raise NotImplementedError

    @property
    def movimentos(self) -> tuple[str, ...]:
        raise NotImplementedError

    @property
    def relogio_brancas_segundos(self) -> int | None:
        raise NotImplementedError

    @property
    def relogio_pretas_segundos(self) -> int | None:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        raise NotImplementedError
