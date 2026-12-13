# Especificação do Núcleo de Domínio — Torneio de Xadrez

## 1. Objetivo e Escopo

Este documento especifica o núcleo de domínio de um sistema de gerenciamento de torneios de xadrez e registro de partidas, seguindo **Arquitetura Hexagonal** e **Desenvolvimento Orientado a Testes (TDD)**.

O núcleo de domínio:
- Contém exclusivamente entidades, enumerações, regras de negócio e invariantes.
- Utiliza apenas a biblioteca padrão do Python (zero dependências de frameworks, persistência ou interface de usuário).
- Não implementa motor de xadrez (validação de legalidade de lances no tabuleiro).

Estrutura alvo do pacote de domínio (`src/torneio/dominio/`):
- `jogador.py`: classe `Jogador`
- `torneio.py`: classe `Torneio`
- `inscricao.py`: classe `Inscricao`
- `partida.py`: enum `ResultadoPartida` e classe `Partida`
- `__init__.py`: reexportação pública das entidades e enum

---

## 2. Regras Gerais e Contrato de Tipos (`R-G`)

| ID | Regra | Comportamento em violação |
|----|-------|---------------------------|
| **R-G01** | Toda violação de regra de negócio, invariante ou tipo inválido em tempo de execução levanta `ValueError`. | Levantar `ValueError` com mensagem descritiva. |
| **R-G02** | Campos textuais obrigatórios (`id`, `nome` e cada elemento de `movimentos`) devem ser `str`, não vazios e não compostos apenas por espaços em branco; espaços nas extremidades são removidos com `strip()`. | Levantar `ValueError`. |
| **R-G03** | Campos de data (`data_nascimento`, `data_inicio`, `data_fim`, `data_referencia`, `data_inscricao`) devem ser estritamente `datetime.date` (objetos `datetime.datetime` são rejeitados, embora sejam subclasse de `date` em Python). | Levantar `ValueError`. |
| **R-G04** | Campos inteiros (`rating_fide`, `relogio_brancas_segundos`, `relogio_pretas_segundos`), quando não `None`, devem ser estritamente `int` (objetos `bool` são rejeitados, embora sejam subclasse de `int` em Python). | Levantar `ValueError`. |
| **R-G05** | A unicidade global de `id` entre instâncias soltas é responsabilidade da camada de persistência (fora do núcleo). Dentro do núcleo, a identidade de entidades (`__eq__` e `__hash__`) é determinada pelo atributo `id` dentro da mesma classe. | — |

---

## 3. Entidades, Enumerações e Relacionamentos

### Visão geral dos relacionamentos
- Um **`Torneio`** possui zero ou mais **`Inscricao`** (agregação gerenciada pelo próprio `Torneio`).
- Uma **`Inscricao`** associa exatamente um **`Jogador`** a exatamente um **`Torneio`** em uma `data_inscricao`.
- Um **`Jogador`** pode estar inscrito em múltiplos torneios, mas **no máximo uma vez** no mesmo torneio.
- Uma **`Partida`** pertence a um **`Torneio`**, envolve dois jogadores distintos (`brancas` e `pretas`) que devem estar inscritos **nesse mesmo torneio**, registra um **`ResultadoPartida`**, uma sequência ordenada de `movimentos` e, opcionalmente, o estado final dos relógios de ambos os jogadores.

---

### 3.1 `Jogador` (`src/torneio/dominio/jogador.py`)

Representa um participante elegível para inscrição em torneios.

**Assinatura e atributos (somente leitura via `@property`):**
```python
class Jogador:
    def __init__(
        self,
        id: str,
        nome: str,
        data_nascimento: date,
        rating_fide: int | None = None,
    ) -> None: ...

    @property
    def id(self) -> str: ...
    @property
    def nome(self) -> str: ...
    @property
    def data_nascimento(self) -> date: ...
    @property
    def rating_fide(self) -> int | None: ...

    def calcular_idade(self, data_referencia: date) -> int: ...
    def __eq__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...
```

**Regras de negócio (`R-J`):**

| ID | Regra | Ação em violação |
|----|-------|------------------|
| **R-J01** | `id` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-J02** | `nome` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-J03** | `data_nascimento` é obrigatório e deve ser `datetime.date` (não `datetime.datetime`). | Levantar `ValueError`. |
| **R-J04** | `rating_fide` pode ser `None` (jogador sem rating oficial) ou `int` (não `bool`) no intervalo inclusivo `0 <= rating_fide <= 3500`. | Levantar `ValueError`. |
| **R-J05** | `calcular_idade(data_referencia)` exige `data_referencia` do tipo `datetime.date` (não `datetime.datetime`) e `data_referencia >= data_nascimento`. | Levantar `ValueError`. |
| **R-J06** | A idade é o número de anos completos entre `data_nascimento` e `data_referencia`: `(ref.year - nasc.year) - 1` se `(ref.month, ref.day) < (nasc.month, nasc.day)`, senão `ref.year - nasc.year`. Para nascidos em `29/02`, em ano não bissexto o aniversário é considerado completo a partir de `01/03` (em `28/02` ainda não completou). | — |
| **R-J07** | Igualdade de `Jogador`: dois objetos `Jogador` distintos em memória com o mesmo `id` são iguais (`j1 == j2` é `True` e `hash(j1) == hash(j2)`). Objetos com `id` diferente ou de outro tipo não são iguais (`__eq__` retorna `False` / `NotImplemented`). | — |

**Invariantes de `Jogador`:**
- `id` e `nome` nunca são vazios nem contêm espaços nas extremidades.
- `rating_fide` é sempre `None` ou inteiro em `[0, 3500]`.
- `data_nascimento` é sempre `datetime.date`.

---

### 3.2 `Torneio` (`src/torneio/dominio/torneio.py`)

Representa um evento/campeonato de xadrez e gerencia suas inscrições.

**Assinatura e atributos:**
```python
class Torneio:
    def __init__(
        self,
        id: str,
        nome: str,
        data_inicio: date,
        data_fim: date,
        data_referencia: date | None = None,
    ) -> None: ...

    @property
    def id(self) -> str: ...
    @property
    def nome(self) -> str: ...
    @property
    def data_inicio(self) -> date: ...
    @property
    def data_fim(self) -> date: ...
    @property
    def data_referencia(self) -> date: ...
    @property
    def inscricoes(self) -> tuple[Inscricao, ...]: ...
    @property
    def participantes(self) -> tuple[Jogador, ...]: ...

    def registrar_inscricao(self, inscricao: Inscricao) -> None: ...
    def esta_inscrito(self, jogador: Jogador) -> bool: ...
    def calcular_idade_jogador(self, jogador: Jogador) -> int: ...
    def __eq__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...
```

**Regras de negócio (`R-T`):**

| ID | Regra | Ação em violação |
|----|-------|------------------|
| **R-T01** | `id` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-T02** | `nome` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-T03** | `data_inicio` e `data_fim` devem ser `datetime.date` (não `datetime.datetime`) e respeitar `data_inicio <= data_fim` (intervalo inclusivo; torneio de 1 dia com `data_inicio == data_fim` é válido). | Levantar `ValueError`. |
| **R-T04** | `data_referencia`, se `None`, assume automaticamente `data_inicio`. Se informada, deve ser `datetime.date` (não `datetime.datetime`). | Levantar `ValueError`. |
| **R-T05** | `calcular_idade_jogador(jogador)` exige instância de `Jogador` e retorna `jogador.calcular_idade(self.data_referencia)`. | Levantar `ValueError`. |
| **R-T06** | `esta_inscrito(jogador)` exige instância de `Jogador` e verifica pertinência usando igualdade por `id` (retorna `True` mesmo para outro objeto `Jogador` com o mesmo `id`). | Levantar `ValueError` se não for `Jogador`. |
| **R-T07** | Igualdade de `Torneio`: dois objetos `Torneio` com o mesmo `id` são iguais (`t1 == t2` e `hash(t1) == hash(t2)`). | — |

**Invariantes de `Torneio`:**
- `data_inicio <= data_fim`.
- `data_referencia` nunca é `None` após a construção.
- `inscricoes` e `participantes` são expostos como tuplas imutáveis (evitando mutação externa indevida).
- Não existem duas inscrições com o mesmo `jogador` (mesmo `jogador.id`) nem com o mesmo `inscricao.id` no mesmo torneio.

---

### 3.3 `Inscricao` (`src/torneio/dominio/inscricao.py`)

Representa o vínculo formal de um `Jogador` em um `Torneio`.

**Assinatura e atributos:**
```python
class Inscricao:
    def __init__(
        self,
        id: str,
        jogador: Jogador,
        torneio: Torneio,
        data_inscricao: date,
    ) -> None: ...

    @property
    def id(self) -> str: ...
    @property
    def jogador(self) -> Jogador: ...
    @property
    def torneio(self) -> Torneio: ...
    @property
    def data_inscricao(self) -> date: ...

    def __eq__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...
```

**Regras de negócio (`R-I`):**

| ID | Regra | Ação em violação |
|----|-------|------------------|
| **R-I01** | `id` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-I02** | `jogador` deve ser instância de `Jogador`, `torneio` deve ser instância de `Torneio` e `data_inscricao` deve ser `datetime.date` (não `datetime.datetime`). | Levantar `ValueError`. |
| **R-I03** | A inscrição deve ser realizada até a data de início do torneio (inclusiva): `data_inscricao <= torneio.data_inicio`. | Levantar `ValueError`. |
| **R-I04** | Ao chamar `torneio.registrar_inscricao(inscricao)`: `inscricao` deve ser instância de `Inscricao` e `inscricao.torneio == torneio` (rejeita inscrição vinda de **outro torneio**). | Levantar `ValueError`. |
| **R-I05** | Ao chamar `torneio.registrar_inscricao(inscricao)`: o mesmo jogador (mesmo `jogador.id`, mesmo sendo outro objeto `Jogador`) não pode ser inscrito duas vezes no mesmo torneio; também não se aceita `inscricao.id` duplicado no mesmo torneio. | Levantar `ValueError`. |
| **R-I06** | Um mesmo `Jogador` pode se inscrever em múltiplos torneios distintos normalmente. | — |
| **R-I07** | Igualdade de `Inscricao`: dois objetos `Inscricao` com o mesmo `id` são iguais (`i1 == i2` e `hash(i1) == hash(i2)`). | — |

**Invariantes de `Inscricao`:**
- Toda `Inscricao` válida possui `jogador`, `torneio` e `data_inscricao <= torneio.data_inicio`.

---

### 3.4 `ResultadoPartida` e `Partida` (`src/torneio/dominio/partida.py`)

Representa o registro de uma partida disputada entre dois participantes inscritos em um torneio.

**Assinatura e atributos:**
```python
class ResultadoPartida(Enum):
    VITORIA_BRANCAS = "1-0"
    VITORIA_PRETAS = "0-1"
    EMPATE = "1/2-1/2"


class Partida:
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
    ) -> None: ...

    @property
    def id(self) -> str: ...
    @property
    def torneio(self) -> Torneio: ...
    @property
    def brancas(self) -> Jogador: ...
    @property
    def pretas(self) -> Jogador: ...
    @property
    def resultado(self) -> ResultadoPartida: ...
    @property
    def movimentos(self) -> tuple[str, ...]: ...
    @property
    def relogio_brancas_segundos(self) -> int | None: ...
    @property
    def relogio_pretas_segundos(self) -> int | None: ...

    def __eq__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...
```

**Regras de negócio (`R-P`):**

| ID | Regra | Ação em violação |
|----|-------|------------------|
| **R-P01** | `id` deve ser `str` não vazio (nem só espaços), armazenado com `strip()`. | Levantar `ValueError`. |
| **R-P02** | `torneio` deve ser instância de `Torneio`, e `brancas` e `pretas` devem ser instâncias de `Jogador`. | Levantar `ValueError`. |
| **R-P03** | `brancas` e `pretas` devem ser jogadores distintos (`brancas != pretas`, verificando por `id` — dois objetos diferentes com o mesmo `id` são rejeitados). | Levantar `ValueError`. |
| **R-P04** | Ambos `brancas` e `pretas` devem estar inscritos no `torneio` da partida (`torneio.esta_inscrito(brancas)` e `torneio.esta_inscrito(pretas)`). Jogador inscrito apenas em outro torneio é rejeitado. | Levantar `ValueError`. |
| **R-P05** | `resultado` é obrigatório e deve ser uma instância de `ResultadoPartida` (não aceita `None` nem string solta como `"1-0"`). | Levantar `ValueError`. |
| **R-P06** | `movimentos` deve ser uma sequência (`Sequence`) que não seja `str` nem `bytes`. Pode ser vazia `()`/`[]` (ex.: W.O. ou desistência). Cada elemento deve ser `str` não vazio (nem só espaços), armazenado como `tuple[str, ...]` com `strip()` em cada item. | Levantar `ValueError`. |
| **R-P07** | `relogio_brancas_segundos` e `relogio_pretas_segundos` devem ser **ambos `None`** (partida sem relógio) **ou ambos `int` (não `bool`) `>= 0`** (tempo restante em segundos). Informar apenas um preenchido e o outro `None`, ou qualquer valor negativo, é inválido. | Levantar `ValueError`. |
| **R-P08** | Igualdade de `Partida`: dois objetos `Partida` com o mesmo `id` são iguais (`p1 == p2` e `hash(p1) == hash(p2)`). | — |

**Invariantes de `Partida`:**
- `brancas != pretas`.
- `brancas` e `pretas` estão inscritos em `torneio`.
- `movimentos` é sempre uma tupla imutável de strings não vazias.
- Os dois relógios estão sempre ambos ausentes (`None`) ou ambos com inteiros `>= 0`.

---

## 4. Tabela de Casos de Fronteira — Cálculo de Idade (`R-J05`, `R-J06`)

Valores calculados manualmente para uso direto em `@pytest.mark.parametrize`:

| Cenário | `data_nascimento` | `data_referencia` | Resultado esperado |
|---------|-------------------|-------------------|--------------------|
| Véspera do aniversário | `2000-05-15` | `2026-05-14` | `25` |
| Dia exato do aniversário | `2000-05-15` | `2026-05-15` | `26` |
| Dia seguinte ao aniversário | `2000-05-15` | `2026-05-16` | `26` |
| Nascimento igual à referência | `2000-05-15` | `2000-05-15` | `0` |
| 29/02 em ano não bissexto (28/02 — ainda não completou) | `2000-02-29` | `2025-02-28` | `24` |
| 29/02 em ano não bissexto (01/03 — completou) | `2000-02-29` | `2025-03-01` | `25` |
| 29/02 em ano bissexto (véspera 28/02) | `2000-02-29` | `2024-02-28` | `23` |
| 29/02 em ano bissexto (dia exato 29/02) | `2000-02-29` | `2024-02-29` | `24` |
| Virada de ano (nascido em 01/01, ref. 31/12) | `2000-01-01` | `2025-12-31` | `25` |
| Virada de ano (nascido em 31/12, ref. 01/01) | `2000-12-31` | `2025-01-01` | `24` |
| Fim do ano exato (nascido em 31/12, ref. 31/12) | `2000-12-31` | `2025-12-31` | `25` |
| Referência 1 dia antes do nascimento (inválido) | `2000-05-15` | `2000-05-14` | `ValueError` |

---

## 5. Exemplos de Uso

```python
from datetime import date
from torneio.dominio import Inscricao, Jogador, Partida, ResultadoPartida, Torneio

# Jogadores (com e sem rating FIDE)
j1 = Jogador(id="J1", nome="Ana Silva", data_nascimento=date(2000, 5, 15), rating_fide=2150)
j2 = Jogador(id="J2", nome="Bruno Costa", data_nascimento=date(1998, 2, 28))

# Torneio (data_referencia padrão = data_inicio)
torneio = Torneio(
    id="T1",
    nome="Aberto do IFCE 2026",
    data_inicio=date(2026, 6, 10),
    data_fim=date(2026, 6, 12),
)

# Inscrições
i1 = Inscricao(id="I1", jogador=j1, torneio=torneio, data_inscricao=date(2026, 6, 10))
i2 = Inscricao(id="I2", jogador=j2, torneio=torneio, data_inscricao=date(2026, 6, 9))
torneio.registrar_inscricao(i1)
torneio.registrar_inscricao(i2)

# Cálculo de idade na data de referência do torneio (2026-06-10)
assert torneio.calcular_idade_jogador(j1) == 26

# Partida com movimentos e relógios
partida = Partida(
    id="P1",
    torneio=torneio,
    brancas=j1,
    pretas=j2,
    resultado=ResultadoPartida.VITORIA_BRANCAS,
    movimentos=["e4", "e5", "Cf3", "Cc6"],
    relogio_brancas_segundos=120,
    relogio_pretas_segundos=0,
)
```

---

## 6. Critérios de Aceitação Verificáveis

- **CA-01 (`Jogador`):** É possível criar jogador válido com ou sem `rating_fide`, verificar todos os atributos armazenados, rejeitar nome/`id` vazios ou só espaços, rejeitar rating fora de `[0, 3500]`, calcular idade corretamente em todos os casos da tabela de fronteiras e reconhecer dois objetos distintos com o mesmo `id` como iguais.
- **CA-02 (`Torneio`):** É possível criar torneio de vários dias ou de 1 único dia, usar `data_inicio` como `data_referencia` padrão ou definir `data_referencia` explícita, rejeitar `data_fim < data_inicio` e calcular a idade de um jogador na data de referência do torneio.
- **CA-03 (`Inscricao`):** É possível criar inscrição com `data_inscricao <= data_inicio`, registrá-la no torneio correspondente, rejeitar inscrição após `data_inicio`, rejeitar inscrição de outro torneio e rejeitar inscrição duplicada do mesmo jogador (mesmo quando passado outro objeto `Jogador` com o mesmo `id`).
- **CA-04 (`Partida`):** É possível registrar partida válida entre dois jogadores distintos inscritos no mesmo torneio com `ResultadoPartida`, movimentos (incluindo lista vazia) e relógios (ambos preenchidos `>= 0` ou ambos `None`); rejeita jogador contra si mesmo (inclusive dois objetos com mesmo `id`), jogador não inscrito ou inscrito apenas em outro torneio, resultado inválido, movimento vazio/só espaços e relógio preenchido apenas para um dos jogadores ou negativo.

---

## 7. Pressupostos Registrados

1. **`data_referencia` do torneio:** Em torneios de xadrez (ex.: regulamentos FIDE/CBX), a data de referência etária pode ser anterior ao início do torneio (como `01/01` do ano do campeonato). Por isso, quando informada explicitamente, `data_referencia` não é restrita ao intervalo `[data_inicio, data_fim]`.
2. **Sem motor de xadrez:** O campo `movimentos` guarda a transcrição textual dos lances sem validar regras de movimentação das peças.
3. **Sem persistência ou UI:** Repositórios, geração automática de IDs e interface ficam fora do núcleo de domínio (adaptadores da Arquitetura Hexagonal).
4. **Decisões fechadas pelo autor antes dos testes:** Todas as 12 ambiguidades levantadas a partir do `README.md` foram decididas explicitamente antes do início da etapa de testes (RED).
