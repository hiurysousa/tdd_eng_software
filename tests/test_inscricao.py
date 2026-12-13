"""Testes unitários da entidade Inscricao e gestão de inscrições no Torneio (Etapa 2B - RED)."""

from datetime import date, datetime

import pytest

from torneio.dominio import Inscricao, Jogador, Torneio


class TestInscricaoCriacao:
    """Testes de criação e validação de invariantes de Inscricao."""

    def test_cria_inscricao_valida_antes_do_inicio_e_preserva_atributos(self) -> None:
        """R-I01, R-I02, R-I03: cria inscrição válida e guarda id, jogador, torneio e data."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao = Inscricao(
            id="I1",
            jogador=jogador,
            torneio=torneio,
            data_inscricao=date(2026, 6, 1),
        )
        assert inscricao.id == "I1"
        assert inscricao.jogador == jogador
        assert inscricao.torneio == torneio
        assert inscricao.data_inscricao == date(2026, 6, 1)

    def test_aceita_inscricao_no_dia_exato_do_inicio_fronteira(self) -> None:
        """R-I03 (fronteira): data_inscricao == torneio.data_inicio é válida."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao = Inscricao(
            id="I1",
            jogador=jogador,
            torneio=torneio,
            data_inscricao=date(2026, 6, 10),
        )
        assert inscricao.data_inscricao == date(2026, 6, 10)

    def test_rejeita_inscricao_um_dia_apos_o_inicio_fronteira(self) -> None:
        """R-G01, R-I03 (fronteira inválida): data_inscricao > torneio.data_inicio levanta ValueError."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            Inscricao(
                id="I1",
                jogador=jogador,
                torneio=torneio,
                data_inscricao=date(2026, 6, 11),
            )

    @pytest.mark.parametrize("id_invalido", ["", "   "])
    def test_rejeita_id_vazio_ou_espacos(self, id_invalido: str) -> None:
        """R-G01, R-G02, R-I01: id vazio ou só espaços levanta ValueError."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            Inscricao(
                id=id_invalido,
                jogador=jogador,
                torneio=torneio,
                data_inscricao=date(2026, 6, 1),
            )

    def test_rejeita_jogador_de_tipo_invalido(self) -> None:
        """R-G01, R-I02: jogador que não é instância de Jogador levanta ValueError."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            Inscricao(
                id="I1",
                jogador="Ana Silva",  # type: ignore[arg-type]
                torneio=torneio,
                data_inscricao=date(2026, 6, 1),
            )

    def test_rejeita_torneio_de_tipo_invalido(self) -> None:
        """R-G01, R-I02: torneio que não é instância de Torneio levanta ValueError."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        with pytest.raises(ValueError):
            Inscricao(
                id="I1",
                jogador=jogador,
                torneio="T1",  # type: ignore[arg-type]
                data_inscricao=date(2026, 6, 1),
            )

    def test_rejeita_data_inscricao_como_datetime(self) -> None:
        """R-G01, R-G03, R-I02: datetime não é aceito em data_inscricao."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            Inscricao(
                id="I1",
                jogador=jogador,
                torneio=torneio,
                data_inscricao=datetime(2026, 6, 1, 14, 0),
            )


class TestRegistroInscricaoNoTorneio:
    """Testes de registro de inscrições no Torneio, duplicidade e outro torneio."""

    def test_registra_inscricao_e_consulta_participante_por_id(self) -> None:
        """R-T06, R-I04: registra inscrição e esta_inscrito reconhece outro objeto Jogador com mesmo id."""
        j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        j1_copia = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao = Inscricao(id="I1", jogador=j1, torneio=torneio, data_inscricao=date(2026, 6, 1))

        torneio.registrar_inscricao(inscricao)

        assert torneio.inscricoes == (inscricao,)
        assert torneio.participantes == (j1,)
        assert torneio.esta_inscrito(j1) is True
        assert torneio.esta_inscrito(j1_copia) is True

    def test_rejeita_inscricao_duplicada_com_outro_objeto_jogador_de_mesmo_id(self) -> None:
        """R-G01, R-J07, R-I05: impede duplicidade mesmo usando dois objetos Jogador distintos com mesmo id."""
        j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        j1_outro_objeto = Jogador(id="J1", nome="Ana S.", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        torneio.registrar_inscricao(
            Inscricao(id="I1", jogador=j1, torneio=torneio, data_inscricao=date(2026, 6, 1))
        )

        with pytest.raises(ValueError):
            torneio.registrar_inscricao(
                Inscricao(id="I2", jogador=j1_outro_objeto, torneio=torneio, data_inscricao=date(2026, 6, 2))
            )

    def test_rejeita_inscricao_com_id_duplicado_no_mesmo_torneio(self) -> None:
        """R-G01, R-I05: impede registrar duas inscrições com o mesmo id no mesmo torneio."""
        j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        j2 = Jogador(id="J2", nome="Bruno Costa", data_nascimento=date(1998, 2, 28))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        torneio.registrar_inscricao(
            Inscricao(id="I1", jogador=j1, torneio=torneio, data_inscricao=date(2026, 6, 1))
        )

        with pytest.raises(ValueError):
            torneio.registrar_inscricao(
                Inscricao(id="I1", jogador=j2, torneio=torneio, data_inscricao=date(2026, 6, 2))
            )

    def test_rejeita_inscricao_pertencente_a_outro_torneio(self) -> None:
        """R-G01, R-I04: torneio deve rejeitar inscrição criada para outro torneio."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio_a = Torneio(
            id="T1",
            nome="Aberto A",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        torneio_b = Torneio(
            id="T2",
            nome="Aberto B",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao_de_b = Inscricao(
            id="I1",
            jogador=jogador,
            torneio=torneio_b,
            data_inscricao=date(2026, 6, 1),
        )

        with pytest.raises(ValueError):
            torneio_a.registrar_inscricao(inscricao_de_b)

    def test_permite_mesmo_jogador_em_multiplos_torneios(self) -> None:
        """R-I06: um mesmo jogador pode se inscrever em dois torneios distintos."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio_a = Torneio(
            id="T1",
            nome="Aberto A",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        torneio_b = Torneio(
            id="T2",
            nome="Aberto B",
            data_inicio=date(2026, 7, 10),
            data_fim=date(2026, 7, 12),
        )
        torneio_a.registrar_inscricao(
            Inscricao(id="I1", jogador=jogador, torneio=torneio_a, data_inscricao=date(2026, 6, 1))
        )
        torneio_b.registrar_inscricao(
            Inscricao(id="I2", jogador=jogador, torneio=torneio_b, data_inscricao=date(2026, 7, 1))
        )

        assert torneio_a.esta_inscrito(jogador) is True
        assert torneio_b.esta_inscrito(jogador) is True

    def test_rejeita_objeto_invalido_em_registrar_inscricao(self) -> None:
        """R-G01, R-I04: registrar_inscricao rejeita objeto que não é Inscricao."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            torneio.registrar_inscricao("I1")  # type: ignore[arg-type]

    def test_dois_objetos_inscricao_diferentes_com_mesmo_id_sao_iguais(self) -> None:
        """R-G05, R-I07: duas instâncias distintas de Inscricao com mesmo id são iguais."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        i1 = Inscricao(id="I1", jogador=jogador, torneio=torneio, data_inscricao=date(2026, 6, 1))
        i2 = Inscricao(id="I1", jogador=jogador, torneio=torneio, data_inscricao=date(2026, 6, 2))
        assert i1 is not i2
        assert i1 == i2
        assert hash(i1) == hash(i2)


class TestInscricaoCoberturaAdicional:
    """Testes adicionais levantados na revisão de cobertura de Inscricao."""

    def test_remove_espacos_nas_extremidades_do_id(self) -> None:
        """R-G02, R-I01: id da inscrição tem espaços externos removidos."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao = Inscricao(
            id="  I1  ",
            jogador=jogador,
            torneio=torneio,
            data_inscricao=date(2026, 6, 1),
        )
        assert inscricao.id == "I1"

    def test_inscricoes_com_ids_diferentes_nao_sao_iguais(self) -> None:
        """R-I07: inscrições com ids distintos não são iguais."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        i1 = Inscricao(id="I1", jogador=jogador, torneio=torneio, data_inscricao=date(2026, 6, 1))
        i2 = Inscricao(id="I2", jogador=jogador, torneio=torneio, data_inscricao=date(2026, 6, 1))
        assert i1 != i2

    def test_inscricao_nao_e_igual_a_outro_tipo(self) -> None:
        """R-I07: comparação de Inscricao com objeto de outro tipo retorna False."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        inscricao = Inscricao(id="I1", jogador=jogador, torneio=torneio, data_inscricao=date(2026, 6, 1))
        assert (inscricao == "I1") is False
