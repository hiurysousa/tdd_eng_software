"""Testes unitários de ResultadoPartida e Partida (Etapa 2B - RED)."""

from datetime import date

import pytest

from torneio.dominio import Inscricao, Jogador, Partida, ResultadoPartida, Torneio


def _criar_cenario_com_dois_inscritos() -> tuple[Torneio, Jogador, Jogador]:
    """Cria torneio com dois jogadores distintos já inscritos."""
    torneio = Torneio(
        id="T1",
        nome="Aberto do IFCE 2026",
        data_inicio=date(2026, 6, 10),
        data_fim=date(2026, 6, 12),
    )
    j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15), rating_fide=2100)
    j2 = Jogador(id="J2", nome="Bruno Costa", data_nascimento=date(1998, 2, 28), rating_fide=2050)
    torneio.registrar_inscricao(Inscricao(id="I1", jogador=j1, torneio=torneio, data_inscricao=date(2026, 6, 1)))
    torneio.registrar_inscricao(Inscricao(id="I2", jogador=j2, torneio=torneio, data_inscricao=date(2026, 6, 1)))
    return torneio, j1, j2


class TestPartidaCriacao:
    """Testes de criação válida e preservação de atributos de Partida."""

    def test_cria_partida_completa_e_preserva_todos_os_atributos(self) -> None:
        """R-P01..R-P07: cria partida completa e verifica todos os atributos armazenados."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(
            id="P1",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=ResultadoPartida.VITORIA_BRANCAS,
            movimentos=[" e4 ", "e5", "Cf3"],
            relogio_brancas_segundos=120,
            relogio_pretas_segundos=45,
        )
        assert partida.id == "P1"
        assert partida.torneio == torneio
        assert partida.brancas == j1
        assert partida.pretas == j2
        assert partida.resultado is ResultadoPartida.VITORIA_BRANCAS
        assert partida.movimentos == ("e4", "e5", "Cf3")
        assert partida.relogio_brancas_segundos == 120
        assert partida.relogio_pretas_segundos == 45

    @pytest.mark.parametrize(
        "resultado",
        [
            ResultadoPartida.VITORIA_BRANCAS,
            ResultadoPartida.VITORIA_PRETAS,
            ResultadoPartida.EMPATE,
        ],
    )
    def test_aceita_todos_os_resultados_do_enum(self, resultado: ResultadoPartida) -> None:
        """R-P05: aceita todos os valores válidos de ResultadoPartida."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(
            id="P1",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=resultado,
        )
        assert partida.resultado is resultado

    def test_aceita_partida_sem_movimentos_e_sem_relogios_fronteira(self) -> None:
        """R-P06, R-P07 (fronteira): aceita movimentos vazios e ambos os relógios None."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(
            id="P1",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=ResultadoPartida.VITORIA_BRANCAS,
            movimentos=[],
            relogio_brancas_segundos=None,
            relogio_pretas_segundos=None,
        )
        assert partida.movimentos == ()
        assert partida.relogio_brancas_segundos is None
        assert partida.relogio_pretas_segundos is None

    def test_aceita_relogios_zerados_como_fronteira_minima(self) -> None:
        """R-P07 (fronteira): tempo restante igual a 0 segundos é válido para ambos os relógios."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(
            id="P1",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=ResultadoPartida.EMPATE,
            relogio_brancas_segundos=0,
            relogio_pretas_segundos=0,
        )
        assert partida.relogio_brancas_segundos == 0
        assert partida.relogio_pretas_segundos == 0


class TestPartidaValidacoes:
    """Testes de casos inválidos e fronteiras de erro em Partida."""

    @pytest.mark.parametrize("id_invalido", ["", "   "])
    def test_rejeita_id_vazio_ou_espacos(self, id_invalido: str) -> None:
        """R-G01, R-G02, R-P01: id vazio ou só espaços levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id=id_invalido,
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
            )

    def test_rejeita_jogador_contra_si_mesmo_com_objetos_distintos_de_mesmo_id(self) -> None:
        """R-G01, R-J07, R-P03: rejeita partida quando brancas e pretas são objetos diferentes com mesmo id."""
        torneio, j1, _ = _criar_cenario_com_dois_inscritos()
        j1_outro_objeto = Jogador(id="J1", nome="Ana S.", data_nascimento=date(2000, 5, 15))
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j1_outro_objeto,
                resultado=ResultadoPartida.EMPATE,
            )

    def test_rejeita_brancas_nao_inscrito_no_torneio(self) -> None:
        """R-G01, R-P04: jogador de brancas fora do torneio levanta ValueError."""
        torneio, _, j2 = _criar_cenario_com_dois_inscritos()
        j_externo = Jogador(id="J99", nome="Carlos Lima", data_nascimento=date(1995, 1, 1))
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j_externo,
                pretas=j2,
                resultado=ResultadoPartida.VITORIA_PRETAS,
            )

    def test_rejeita_pretas_inscrito_apenas_em_outro_torneio(self) -> None:
        """R-G01, R-P04: jogador inscrito apenas em outro torneio não pode jogar neste torneio."""
        torneio_a, j1, _ = _criar_cenario_com_dois_inscritos()
        torneio_b = Torneio(
            id="T2",
            nome="Outro Torneio",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        j_de_b = Jogador(id="J3", nome="Diana Souza", data_nascimento=date(2001, 3, 20))
        torneio_b.registrar_inscricao(
            Inscricao(id="I9", jogador=j_de_b, torneio=torneio_b, data_inscricao=date(2026, 6, 1))
        )
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio_a,
                brancas=j1,
                pretas=j_de_b,
                resultado=ResultadoPartida.VITORIA_BRANCAS,
            )

    @pytest.mark.parametrize("resultado_invalido", [None, "1-0", 1])
    def test_rejeita_resultado_que_nao_e_enum_resultado_partida(self, resultado_invalido: object) -> None:
        """R-G01, R-P05: resultado fora do enum ResultadoPartida levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=resultado_invalido,  # type: ignore[arg-type]
            )

    def test_rejeita_movimentos_passado_como_string_direta(self) -> None:
        """R-G01, R-P06: string passada diretamente como sequência de movimentos levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
                movimentos="e4",
            )

    @pytest.mark.parametrize("movimentos_invalidos", [[""], ["e4", "   "], ["e4", 123]])
    def test_rejeita_elemento_de_movimento_vazio_espacos_ou_nao_string(
        self,
        movimentos_invalidos: list[object],
    ) -> None:
        """R-G01, R-G02, R-P06: movimentos contendo item vazio, só espaços ou não-str levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
                movimentos=movimentos_invalidos,  # type: ignore[arg-type]
            )

    @pytest.mark.parametrize(
        ("relogio_brancas", "relogio_pretas"),
        [
            (60, None),
            (None, 60),
            (-1, 60),
            (60, -1),
            (True, 60),
            (60, False),
        ],
    )
    def test_rejeita_combinacoes_invalidas_de_relogios(
        self,
        relogio_brancas: int | None,
        relogio_pretas: int | None,
    ) -> None:
        """R-G01, R-G04, R-P07: rejeita apenas um relógio preenchido, tempo negativo ou bool."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
                relogio_brancas_segundos=relogio_brancas,
                relogio_pretas_segundos=relogio_pretas,
            )

    def test_dois_objetos_partida_diferentes_com_mesmo_id_sao_iguais(self) -> None:
        """R-G05, R-P08: duas instâncias distintas de Partida com mesmo id são iguais."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        p1 = Partida(id="P1", torneio=torneio, brancas=j1, pretas=j2, resultado=ResultadoPartida.EMPATE)
        p2 = Partida(id="P1", torneio=torneio, brancas=j1, pretas=j2, resultado=ResultadoPartida.VITORIA_BRANCAS)
        assert p1 is not p2
        assert p1 == p2
        assert hash(p1) == hash(p2)


class TestPartidaCoberturaAdicional:
    """Testes adicionais levantados na revisão de cobertura de Partida."""

    def test_remove_espacos_nas_extremidades_do_id(self) -> None:
        """R-G02, R-P01: id da partida tem espaços externos removidos."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(
            id="  P1  ",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=ResultadoPartida.EMPATE,
        )
        assert partida.id == "P1"

    def test_rejeita_torneio_de_tipo_invalido(self) -> None:
        """R-G01, R-P02: torneio que não é Torneio levanta ValueError."""
        _, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio="T1",  # type: ignore[arg-type]
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
            )

    def test_rejeita_brancas_de_tipo_invalido(self) -> None:
        """R-G01, R-P02: brancas que não é Jogador levanta ValueError."""
        torneio, _, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas="J1",  # type: ignore[arg-type]
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
            )

    def test_rejeita_pretas_de_tipo_invalido(self) -> None:
        """R-G01, R-P02: pretas que não é Jogador levanta ValueError."""
        torneio, j1, _ = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas="J2",  # type: ignore[arg-type]
                resultado=ResultadoPartida.EMPATE,
            )

    @pytest.mark.parametrize("movimentos_invalidos", [b"e4", 123])
    def test_rejeita_movimentos_como_bytes_ou_nao_sequencia(
        self,
        movimentos_invalidos: object,
    ) -> None:
        """R-G01, R-P06: bytes ou não-sequência em movimentos levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
                movimentos=movimentos_invalidos,  # type: ignore[arg-type]
            )

    @pytest.mark.parametrize(
        ("relogio_brancas", "relogio_pretas"),
        [
            ("60", 60),
            (60, "60"),
            (10.5, 60),
            (60, 10.5),
        ],
    )
    def test_rejeita_relogios_com_tipo_float_ou_string(
        self,
        relogio_brancas: object,
        relogio_pretas: object,
    ) -> None:
        """R-G01, R-G04, R-P07: string ou float nos relógios levanta ValueError."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        with pytest.raises(ValueError):
            Partida(
                id="P1",
                torneio=torneio,
                brancas=j1,
                pretas=j2,
                resultado=ResultadoPartida.EMPATE,
                relogio_brancas_segundos=relogio_brancas,  # type: ignore[arg-type]
                relogio_pretas_segundos=relogio_pretas,  # type: ignore[arg-type]
            )

    def test_mutacao_da_lista_original_de_movimentos_nao_afeta_partida(self) -> None:
        """Invariantes de Partida, R-P06: alterar a lista externa após criação não altera partida.movimentos."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        lista_movimentos = ["e4", "e5"]
        partida = Partida(
            id="P1",
            torneio=torneio,
            brancas=j1,
            pretas=j2,
            resultado=ResultadoPartida.EMPATE,
            movimentos=lista_movimentos,
        )
        lista_movimentos.append("Cf3")
        assert partida.movimentos == ("e4", "e5")

    def test_partidas_com_ids_diferentes_nao_sao_iguais(self) -> None:
        """R-P08: partidas com ids distintos não são iguais."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        p1 = Partida(id="P1", torneio=torneio, brancas=j1, pretas=j2, resultado=ResultadoPartida.EMPATE)
        p2 = Partida(id="P2", torneio=torneio, brancas=j1, pretas=j2, resultado=ResultadoPartida.EMPATE)
        assert p1 != p2

    def test_partida_nao_e_igual_a_outro_tipo(self) -> None:
        """R-P08: comparação de Partida com objeto de outro tipo retorna False."""
        torneio, j1, j2 = _criar_cenario_com_dois_inscritos()
        partida = Partida(id="P1", torneio=torneio, brancas=j1, pretas=j2, resultado=ResultadoPartida.EMPATE)
        assert (partida == "P1") is False
