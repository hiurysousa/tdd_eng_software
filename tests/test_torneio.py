"""Testes unitários da entidade Torneio (Etapa 2B - RED)."""

from datetime import date, datetime

import pytest

from torneio.dominio import Jogador, Torneio


class TestTorneioCriacao:
    """Testes de criação e validação de invariantes de Torneio."""

    def test_cria_torneio_valido_com_data_referencia_padrao(self) -> None:
        """R-T01, R-T02, R-T03, R-T04: cria torneio válido e usa data_inicio como data_referencia padrão."""
        torneio = Torneio(
            id="T1",
            nome="Aberto do IFCE 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 15),
        )
        assert torneio.id == "T1"
        assert torneio.nome == "Aberto do IFCE 2026"
        assert torneio.data_inicio == date(2026, 6, 10)
        assert torneio.data_fim == date(2026, 6, 15)
        assert torneio.data_referencia == date(2026, 6, 10)
        assert torneio.inscricoes == ()
        assert torneio.participantes == ()

    def test_cria_torneio_de_um_unico_dia_fronteira(self) -> None:
        """R-T03 (fronteira): torneio com data_inicio == data_fim é válido."""
        torneio = Torneio(
            id="T2",
            nome="Torneio Relâmpago",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 10),
        )
        assert torneio.data_inicio == date(2026, 6, 10)
        assert torneio.data_fim == date(2026, 6, 10)

    def test_cria_torneio_com_data_referencia_explicita(self) -> None:
        """R-T04: permite informar data_referencia diferente de data_inicio."""
        torneio = Torneio(
            id="T3",
            nome="Estadual Sub-18",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
            data_referencia=date(2026, 1, 1),
        )
        assert torneio.data_referencia == date(2026, 1, 1)

    def test_remove_espacos_nas_extremidades_de_id_e_nome(self) -> None:
        """R-G02, R-T01, R-T02: aplica strip em id e nome."""
        torneio = Torneio(
            id="  T1  ",
            nome="  Copa IFCE  ",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        assert torneio.id == "T1"
        assert torneio.nome == "Copa IFCE"

    @pytest.mark.parametrize("id_invalido", ["", "   "])
    def test_rejeita_id_vazio_ou_espacos(self, id_invalido: str) -> None:
        """R-G01, R-G02, R-T01: id vazio ou só espaços levanta ValueError."""
        with pytest.raises(ValueError):
            Torneio(
                id=id_invalido,
                nome="Aberto 2026",
                data_inicio=date(2026, 6, 10),
                data_fim=date(2026, 6, 12),
            )

    @pytest.mark.parametrize("nome_invalido", ["", "   "])
    def test_rejeita_nome_vazio_ou_espacos(self, nome_invalido: str) -> None:
        """R-G01, R-G02, R-T02: nome vazio ou só espaços levanta ValueError."""
        with pytest.raises(ValueError):
            Torneio(
                id="T1",
                nome=nome_invalido,
                data_inicio=date(2026, 6, 10),
                data_fim=date(2026, 6, 12),
            )

    def test_rejeita_data_fim_um_dia_antes_da_data_inicio(self) -> None:
        """R-G01, R-T03 (fronteira inválida): data_fim < data_inicio levanta ValueError."""
        with pytest.raises(ValueError):
            Torneio(
                id="T1",
                nome="Aberto 2026",
                data_inicio=date(2026, 6, 10),
                data_fim=date(2026, 6, 9),
            )

    def test_rejeita_datas_do_tipo_datetime(self) -> None:
        """R-G01, R-G03, R-T03: datetime não é aceito para data_inicio ou data_fim."""
        with pytest.raises(ValueError):
            Torneio(
                id="T1",
                nome="Aberto 2026",
                data_inicio=datetime(2026, 6, 10, 9, 0),
                data_fim=date(2026, 6, 12),
            )

    def test_rejeita_data_referencia_do_tipo_datetime(self) -> None:
        """R-G01, R-G03, R-T04: data_referencia do tipo datetime levanta ValueError."""
        with pytest.raises(ValueError):
            Torneio(
                id="T1",
                nome="Aberto 2026",
                data_inicio=date(2026, 6, 10),
                data_fim=date(2026, 6, 12),
                data_referencia=datetime(2026, 1, 1, 0, 0),
            )


class TestTorneioIdadeEIgualdade:
    """Testes de cálculo de idade na data de referência do torneio e igualdade."""

    def test_calcula_idade_do_jogador_usando_data_referencia_do_torneio(self) -> None:
        """R-T05: calcula idade do jogador considerando a data_referencia do torneio."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
            data_referencia=date(2026, 5, 14),
        )
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        assert torneio.calcular_idade_jogador(jogador) == 25

    def test_rejeita_objeto_que_nao_e_jogador_em_calcular_idade(self) -> None:
        """R-G01, R-T05: passar algo que não é Jogador levanta ValueError."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            torneio.calcular_idade_jogador("J1")  # type: ignore[arg-type]

    def test_rejeita_objeto_que_nao_e_jogador_em_esta_inscrito(self) -> None:
        """R-G01, R-T06: esta_inscrito com tipo inválido levanta ValueError."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        with pytest.raises(ValueError):
            torneio.esta_inscrito("J1")  # type: ignore[arg-type]

    def test_dois_objetos_torneio_diferentes_com_mesmo_id_sao_iguais(self) -> None:
        """R-G05, R-T07: dois objetos Torneio distintos com mesmo id são iguais e têm mesmo hash."""
        t1 = Torneio(id="T1", nome="Aberto A", data_inicio=date(2026, 6, 10), data_fim=date(2026, 6, 12))
        t2 = Torneio(id="T1", nome="Aberto B", data_inicio=date(2026, 6, 10), data_fim=date(2026, 6, 12))
        assert t1 is not t2
        assert t1 == t2
        assert hash(t1) == hash(t2)

    def test_torneios_com_ids_diferentes_nao_sao_iguais(self) -> None:
        """R-T07: torneios com ids distintos não são iguais."""
        t1 = Torneio(id="T1", nome="Aberto", data_inicio=date(2026, 6, 10), data_fim=date(2026, 6, 12))
        t2 = Torneio(id="T2", nome="Aberto", data_inicio=date(2026, 6, 10), data_fim=date(2026, 6, 12))
        assert t1 != t2


class TestTorneioCoberturaAdicional:
    """Testes adicionais levantados na revisão de cobertura de Torneio."""

    def test_rejeita_data_fim_do_tipo_datetime(self) -> None:
        """R-G01, R-G03, R-T03: data_fim como datetime levanta ValueError."""
        with pytest.raises(ValueError):
            Torneio(
                id="T1",
                nome="Aberto 2026",
                data_inicio=date(2026, 6, 10),
                data_fim=datetime(2026, 6, 12, 18, 0),
            )

    def test_esta_inscrito_retorna_false_para_jogador_nao_inscrito(self) -> None:
        """R-T06: esta_inscrito retorna False quando o jogador não foi inscrito no torneio."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        assert torneio.esta_inscrito(jogador) is False

    def test_calcular_idade_jogador_rejeita_referencia_anterior_ao_nascimento(self) -> None:
        """R-T05, R-J05: calcular_idade_jogador levanta ValueError se data_referencia < nascimento."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2020",
            data_inicio=date(2020, 6, 10),
            data_fim=date(2020, 6, 12),
        )
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2021, 1, 1))
        with pytest.raises(ValueError):
            torneio.calcular_idade_jogador(jogador)

    def test_torneio_nao_e_igual_a_outro_tipo(self) -> None:
        """R-T07: comparação de Torneio com objeto de outro tipo retorna False."""
        torneio = Torneio(
            id="T1",
            nome="Aberto 2026",
            data_inicio=date(2026, 6, 10),
            data_fim=date(2026, 6, 12),
        )
        assert (torneio == "T1") is False
