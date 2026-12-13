"""Entidade Torneio do núcleo de domínio."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from torneio.dominio._validacoes import validar_data, validar_texto_obrigatorio
from torneio.dominio.jogador import Jogador

if TYPE_CHECKING:
    from torneio.dominio.inscricao import Inscricao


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
        self._id = validar_texto_obrigatorio(id, "id")
        self._nome = validar_texto_obrigatorio(nome, "nome")
        self._data_inicio = validar_data(data_inicio, "data_inicio")
        self._data_fim = validar_data(data_fim, "data_fim")

        if self._data_fim < self._data_inicio:
            raise ValueError("data_fim não pode ser anterior à data_inicio.")

        if data_referencia is None:
            self._data_referencia = self._data_inicio
        else:
            self._data_referencia = validar_data(data_referencia, "data_referencia")

        self._inscricoes: list[Inscricao] = []

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def data_inicio(self) -> date:
        return self._data_inicio

    @property
    def data_fim(self) -> date:
        return self._data_fim

    @property
    def data_referencia(self) -> date:
        return self._data_referencia

    @property
    def inscricoes(self) -> tuple[Inscricao, ...]:
        return tuple(self._inscricoes)

    @property
    def participantes(self) -> tuple[Jogador, ...]:
        return tuple(inscricao.jogador for inscricao in self._inscricoes)

    def registrar_inscricao(self, inscricao: Inscricao) -> None:
        from torneio.dominio.inscricao import Inscricao as InscricaoCls

        if not isinstance(inscricao, InscricaoCls):
            raise ValueError("inscricao deve ser uma instância de Inscricao.")
        if inscricao.torneio != self:
            raise ValueError("A inscrição pertence a outro torneio.")
        if any(existente.id == inscricao.id for existente in self._inscricoes):
            raise ValueError("Já existe uma inscrição com este id no torneio.")
        if self.esta_inscrito(inscricao.jogador):
            raise ValueError("O jogador já está inscrito neste torneio.")
        self._inscricoes.append(inscricao)

    def esta_inscrito(self, jogador: Jogador) -> bool:
        if not isinstance(jogador, Jogador):
            raise ValueError("jogador deve ser uma instância de Jogador.")
        return any(inscricao.jogador == jogador for inscricao in self._inscricoes)

    def calcular_idade_jogador(self, jogador: Jogador) -> int:
        if not isinstance(jogador, Jogador):
            raise ValueError("jogador deve ser uma instância de Jogador.")
        return jogador.calcular_idade(self._data_referencia)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Torneio):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)
