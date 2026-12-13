"""Entidade Inscricao do núcleo de domínio."""

from __future__ import annotations

from datetime import date

from torneio.dominio._validacoes import validar_data, validar_texto_obrigatorio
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
        self._id = validar_texto_obrigatorio(id, "id")
        if not isinstance(jogador, Jogador):
            raise ValueError("jogador deve ser uma instância de Jogador.")
        if not isinstance(torneio, Torneio):
            raise ValueError("torneio deve ser uma instância de Torneio.")

        data_validada = validar_data(data_inscricao, "data_inscricao")
        if data_validada > torneio.data_inicio:
            raise ValueError(
                "data_inscricao não pode ser posterior à data_inicio do torneio."
            )

        self._jogador = jogador
        self._torneio = torneio
        self._data_inscricao = data_validada

    @property
    def id(self) -> str:
        return self._id

    @property
    def jogador(self) -> Jogador:
        return self._jogador

    @property
    def torneio(self) -> Torneio:
        return self._torneio

    @property
    def data_inscricao(self) -> date:
        return self._data_inscricao

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Inscricao):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)
