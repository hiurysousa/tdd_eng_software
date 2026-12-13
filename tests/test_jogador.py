"""Testes unitários da entidade Jogador (Etapa 2B - RED)."""

from datetime import date, datetime

import pytest

from torneio.dominio import Jogador


class TestJogadorCriacao:
    """Testes de criação e validação de invariantes de Jogador."""

    def test_cria_jogador_valido_com_rating_e_preserva_atributos(self) -> None:
        """R-J01, R-J02, R-J03, R-J04: cria jogador válido com rating e guarda atributos."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=date(2000, 5, 15),
            rating_fide=2150,
        )
        assert jogador.id == "J1"
        assert jogador.nome == "Ana Silva"
        assert jogador.data_nascimento == date(2000, 5, 15)
        assert jogador.rating_fide == 2150

    def test_cria_jogador_valido_sem_rating_fide(self) -> None:
        """R-J04: rating_fide pode ser omitido (None) para jogadores sem rating."""
        jogador = Jogador(
            id="J2",
            nome="Bruno Costa",
            data_nascimento=date(1998, 2, 28),
        )
        assert jogador.id == "J2"
        assert jogador.nome == "Bruno Costa"
        assert jogador.data_nascimento == date(1998, 2, 28)
        assert jogador.rating_fide is None

    def test_remove_espacos_nas_extremidades_de_id_e_nome(self) -> None:
        """R-G02, R-J01, R-J02: id e nome válidos têm espaços externos removidos."""
        jogador = Jogador(
            id="  J3  ",
            nome="  Clara Mendes  ",
            data_nascimento=date(2001, 1, 10),
            rating_fide=1500,
        )
        assert jogador.id == "J3"
        assert jogador.nome == "Clara Mendes"

    @pytest.mark.parametrize("id_invalido", ["", "   ", "\t\n"])
    def test_rejeita_id_vazio_ou_apenas_espacos(self, id_invalido: str) -> None:
        """R-G01, R-G02, R-J01: id vazio ou só espaços levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id=id_invalido,
                nome="Ana Silva",
                data_nascimento=date(2000, 5, 15),
            )

    @pytest.mark.parametrize("nome_invalido", ["", "   ", "\t\n"])
    def test_rejeita_nome_vazio_ou_apenas_espacos(self, nome_invalido: str) -> None:
        """R-G01, R-G02, R-J02: nome vazio ou só espaços levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome=nome_invalido,
                data_nascimento=date(2000, 5, 15),
            )

    def test_aceita_nome_com_um_caractere_como_fronteira_minima(self) -> None:
        """R-J02 (fronteira): nome com um único caractere válido deve ser aceito."""
        jogador = Jogador(
            id="J1",
            nome="A",
            data_nascimento=date(2000, 5, 15),
        )
        assert jogador.nome == "A"

    @pytest.mark.parametrize("rating_fronteira", [0, 3500])
    def test_aceita_rating_fide_nas_fronteiras_validas(self, rating_fronteira: int) -> None:
        """R-J04 (fronteira): limites inclusivos 0 e 3500 devem ser aceitos."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=date(2000, 5, 15),
            rating_fide=rating_fronteira,
        )
        assert jogador.rating_fide == rating_fronteira

    @pytest.mark.parametrize("rating_invalido", [-1, 3501, -100])
    def test_rejeita_rating_fide_fora_do_intervalo(self, rating_invalido: int) -> None:
        """R-G01, R-J04 (fronteira inválida): rating < 0 ou > 3500 levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome="Ana Silva",
                data_nascimento=date(2000, 5, 15),
                rating_fide=rating_invalido,
            )

    @pytest.mark.parametrize("rating_bool", [True, False])
    def test_rejeita_rating_fide_booleano(self, rating_bool: bool) -> None:
        """R-G01, R-G04, R-J04: bool não deve ser aceito como int para rating_fide."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome="Ana Silva",
                data_nascimento=date(2000, 5, 15),
                rating_fide=rating_bool,
            )

    def test_rejeita_data_nascimento_como_datetime(self) -> None:
        """R-G01, R-G03, R-J03: datetime.datetime não deve ser aceito como date."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome="Ana Silva",
                data_nascimento=datetime(2000, 5, 15, 12, 0),
            )

    def test_rejeita_data_nascimento_none(self) -> None:
        """R-G01, R-J03: data_nascimento ausente (None) levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome="Ana Silva",
                data_nascimento=None,  # type: ignore[arg-type]
            )


class TestJogadorIdade:
    """Testes de cálculo de idade a partir da tabela de fronteiras da especificação."""

    @pytest.mark.parametrize(
        ("data_nascimento", "data_referencia", "idade_esperada"),
        [
            (date(2000, 5, 15), date(2026, 5, 14), 25),
            (date(2000, 5, 15), date(2026, 5, 15), 26),
            (date(2000, 5, 15), date(2026, 5, 16), 26),
            (date(2000, 5, 15), date(2000, 5, 15), 0),
            (date(2000, 2, 29), date(2025, 2, 28), 24),
            (date(2000, 2, 29), date(2025, 3, 1), 25),
            (date(2000, 2, 29), date(2024, 2, 28), 23),
            (date(2000, 2, 29), date(2024, 2, 29), 24),
            (date(2000, 1, 1), date(2025, 12, 31), 25),
            (date(2000, 12, 31), date(2025, 1, 1), 24),
            (date(2000, 12, 31), date(2025, 12, 31), 25),
        ],
    )
    def test_calcula_idade_tabela_de_fronteiras(
        self,
        data_nascimento: date,
        data_referencia: date,
        idade_esperada: int,
    ) -> None:
        """R-J05, R-J06: valida todos os cenários de fronteira do cálculo de idade."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=data_nascimento,
        )
        assert jogador.calcular_idade(data_referencia) == idade_esperada

    def test_rejeita_data_referencia_um_dia_antes_do_nascimento(self) -> None:
        """R-G01, R-J05 (fronteira inválida): referência anterior ao nascimento levanta ValueError."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=date(2000, 5, 15),
        )
        with pytest.raises(ValueError):
            jogador.calcular_idade(date(2000, 5, 14))

    def test_rejeita_data_referencia_como_datetime(self) -> None:
        """R-G01, R-G03, R-J05: data_referencia do tipo datetime levanta ValueError."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=date(2000, 5, 15),
        )
        with pytest.raises(ValueError):
            jogador.calcular_idade(datetime(2026, 5, 15, 10, 0))


class TestJogadorIgualdade:
    """Testes de identidade e igualdade de Jogador."""

    def test_dois_objetos_diferentes_com_mesmo_id_sao_iguais(self) -> None:
        """R-G05, R-J07: dois objetos Jogador distintos com o mesmo id são iguais e têm mesmo hash."""
        j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15), rating_fide=2000)
        j2 = Jogador(id="J1", nome="Ana S.", data_nascimento=date(2000, 5, 15), rating_fide=2100)
        assert j1 is not j2
        assert j1 == j2
        assert hash(j1) == hash(j2)

    def test_jogadores_com_ids_diferentes_nao_sao_iguais(self) -> None:
        """R-J07: jogadores com ids distintos não são iguais."""
        j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        j2 = Jogador(id="J2", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        assert j1 != j2

    def test_jogador_nao_e_igual_a_outro_tipo(self) -> None:
        """R-J07: comparação de Jogador com objeto de outro tipo retorna False."""
        jogador = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15))
        assert (jogador == "J1") is False


class TestJogadorCoberturaAdicional:
    """Testes adicionais levantados na revisão de cobertura de Jogador."""

    @pytest.mark.parametrize("rating_tipo_invalido", ["2000", 2000.5])
    def test_rejeita_rating_fide_com_tipo_nao_inteiro(self, rating_tipo_invalido: object) -> None:
        """R-G01, R-G04, R-J04: string ou float em rating_fide levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome="Ana Silva",
                data_nascimento=date(2000, 5, 15),
                rating_fide=rating_tipo_invalido,  # type: ignore[arg-type]
            )

    def test_rejeita_id_nao_string(self) -> None:
        """R-G01, R-G02, R-J01: id de tipo não-str levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id=123,  # type: ignore[arg-type]
                nome="Ana Silva",
                data_nascimento=date(2000, 5, 15),
            )

    def test_rejeita_nome_nao_string(self) -> None:
        """R-G01, R-G02, R-J02: nome de tipo não-str levanta ValueError."""
        with pytest.raises(ValueError):
            Jogador(
                id="J1",
                nome=None,  # type: ignore[arg-type]
                data_nascimento=date(2000, 5, 15),
            )

    def test_atributos_de_jogador_sao_somente_leitura(self) -> None:
        """Invariantes de Jogador: atributos expostos por @property bloqueiam mutação externa."""
        jogador = Jogador(
            id="J1",
            nome="Ana Silva",
            data_nascimento=date(2000, 5, 15),
            rating_fide=2000,
        )
        with pytest.raises(AttributeError):
            jogador.nome = ""  # type: ignore[misc]
        with pytest.raises(AttributeError):
            jogador.rating_fide = -10  # type: ignore[misc]
