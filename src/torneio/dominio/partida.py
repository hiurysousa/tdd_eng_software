"""Enum ResultadoPartida e entidade Partida do núcleo de domínio."""

from __future__ import annotations

from collections.abc import Sequence
from enum import Enum

from torneio.dominio._validacoes import validar_inteiro, validar_texto_obrigatorio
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
        self._id = validar_texto_obrigatorio(id, "id")

        if not isinstance(torneio, Torneio):
            raise ValueError("torneio deve ser uma instância de Torneio.")
        if not isinstance(brancas, Jogador):
            raise ValueError("brancas deve ser uma instância de Jogador.")
        if not isinstance(pretas, Jogador):
            raise ValueError("pretas deve ser uma instância de Jogador.")
        if brancas == pretas:
            raise ValueError("brancas e pretas devem ser jogadores distintos.")
        if not torneio.esta_inscrito(brancas) or not torneio.esta_inscrito(pretas):
            raise ValueError("Ambos os participantes devem estar inscritos no torneio.")

        if not isinstance(resultado, ResultadoPartida):
            raise ValueError("resultado deve ser uma instância de ResultadoPartida.")

        if isinstance(movimentos, (str, bytes)) or not isinstance(movimentos, Sequence):
            raise ValueError("movimentos deve ser uma sequência de strings.")
        movimentos_validados = tuple(
            validar_texto_obrigatorio(movimento, "movimento")
            for movimento in movimentos
        )

        if (relogio_brancas_segundos is None) != (relogio_pretas_segundos is None):
            raise ValueError(
                "Ambos os relógios devem ser informados ou ambos devem ser None."
            )

        if relogio_brancas_segundos is not None and relogio_pretas_segundos is not None:
            rb = validar_inteiro(relogio_brancas_segundos, "relogio_brancas_segundos")
            rp = validar_inteiro(relogio_pretas_segundos, "relogio_pretas_segundos")
            if rb < 0 or rp < 0:
                raise ValueError("O tempo restante nos relógios não pode ser negativo.")
            self._relogio_brancas_segundos: int | None = rb
            self._relogio_pretas_segundos: int | None = rp
        else:
            self._relogio_brancas_segundos = None
            self._relogio_pretas_segundos = None

        self._torneio = torneio
        self._brancas = brancas
        self._pretas = pretas
        self._resultado = resultado
        self._movimentos = movimentos_validados

    @property
    def id(self) -> str:
        return self._id

    @property
    def torneio(self) -> Torneio:
        return self._torneio

    @property
    def brancas(self) -> Jogador:
        return self._brancas

    @property
    def pretas(self) -> Jogador:
        return self._pretas

    @property
    def resultado(self) -> ResultadoPartida:
        return self._resultado

    @property
    def movimentos(self) -> tuple[str, ...]:
        return self._movimentos

    @property
    def relogio_brancas_segundos(self) -> int | None:
        return self._relogio_brancas_segundos

    @property
    def relogio_pretas_segundos(self) -> int | None:
        return self._relogio_pretas_segundos

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Partida):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)
