"""Entidade Inscricao do núcleo de domínio."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from torneio.dominio.jogador import Jogador
    from torneio.dominio.torneio import Torneio


class Inscricao:
    """Representa o vínculo formal de um jogador em um torneio."""

    def __init__(
        self,
        id: str,
        jogador: Jogador,
        torneio: Torneio,
        data_inscricao: date,
    ) -> None:
        raise NotImplementedError

    @property
    def id(self) -> str:
        raise NotImplementedError

    @property
    def jogador(self) -> Jogador:
        raise NotImplementedError

    @property
    def torneio(self) -> Torneio:
        raise NotImplementedError

    @property
    def data_inscricao(self) -> date:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        raise NotImplementedError
