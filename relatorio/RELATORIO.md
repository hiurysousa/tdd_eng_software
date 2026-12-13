# Relatório da Atividade — Spec-Driven Development + TDD com IA (Gestão de Torneio de Xadrez)

**Instituição:** IFCE — Semestre 5  
**Disciplina:** Engenharia de Software  
**Aluno:** Hiury Sousa  
**Assistente de IA utilizado:** Gemini (via Google Antigravity)  
**Stack técnica:** Python 3.12 (`uv` 0.13.15 + `pytest` 9.2.0), Arquitetura Hexagonal (núcleo puro sem dependências externas)  
**Repositório local:** `IFCE/s5/Engenharia de Software/tdd_resolucao`

---

## 1. Objetivo da Atividade e Critérios de Adequação

O objetivo desta atividade foi reproduzir o primeiro ciclo de **Desenvolvimento Orientado a Testes (TDD)** — passando pelas fases **RED** e **GREEN** a partir de uma especificação prévia (*Spec-Driven Development*) — para o núcleo de domínio de um sistema de gestão de torneios de xadrez e registro de partidas, documentando os passos, artefatos e interações realizadas com a IA.

De acordo com o enunciado, o resultado é considerado adequado quando:
1. **Todas as entidades implementadas passam nos testes** (`Jogador`, `Torneio`, `Inscricao` e `Partida`, além do enum `ResultadoPartida`);
2. **Os testes verificam de fato várias direções** em que o código deve se comportar como esperado (**casos válidos**, **casos inválidos** e **casos de fronteira**).

---

## 2. Estratégia de Condução e Governança da IA

Antes de iniciar a codificação, foi analisado o registro do experimento realizado pelo professor com o modelo local **Qwen 3.5 4B** (em modo automático, com prompt único). A análise evidenciou falhas típicas de uso não supervisionado de IA em TDD: antecipação de etapas, cobertura de apenas uma entidade (`Jogador`), contradições entre especificação e código (`@property` com parâmetro e `datetime` vs. `date`), cálculos incorretos de idade nos próprios testes, uso de `pytest.raises(Exception)` genérico e alteração de testes durante a fase GREEN.

Para evitar essas armadilhas, adotou-se um fluxo disciplinado:
- **Execução estritamente etapa por etapa**, com aprovação explícita do autor antes de avançar;
- **Arquivo de governança** (`.github/copilot-instructions.md`) reforçando as restrições do `README.md`: proibir antecipação de etapas, exigir explicitação de ambiguidades sem decisão autônoma da IA, proibir alteração de testes na fase GREEN, padronizar `ValueError` para violações de domínio e manter o núcleo puro (apenas biblioteca padrão do Python);
- **Commits isolados por etapa**, permitindo auditar com `git diff` a integridade de `tests/` e `docs/` entre RED e GREEN.

---

## 3. Passo a Passo Executado e Histórico de Commits

| Etapa | Descrição | Commit | Resultado principal |
|------:|-----------|--------|---------------------|
| **0** | Setup inicial (`uv init --lib`, `uv add --dev pytest`, pastas `docs/`, `src/`, `tests/`, `relatorio/evidencias/`, `README.md` original e `.github/copilot-instructions.md`) | `603cecb` | Ambiente limpo, `dependencies = []` no núcleo e `pytest` apenas em `dev`. |
| **1** | Especificação do domínio (`docs/especificacao-dominio.md`) após fechamento das 12 ambiguidades do `README.md` | `f4a381c` | Regras numeradas (`R-G`, `R-J`, `R-T`, `R-I`, `R-P`), invariantes, critérios de aceitação e tabela de fronteiras de idade sem nenhuma linha de código. |
| **2A** | Esqueleto das entidades em `src/torneio/dominio/` (assinaturas, type hints e `raise NotImplementedError`) | `643bf91` | 4 entidades + enum `ResultadoPartida` importáveis sem erros de coleta. |
| **2B** | Escrita da suíte de testes (`tests/`) + captura da evidência **RED** (`relatorio/evidencias/red.txt`) | `d7fe768` | **0 passed, 91 failed** (todas as 91 falhas por `NotImplementedError`, zero erros de coleta). |
| **3** | Implementação mínima do domínio (`src/torneio/dominio/`) + captura da evidência **GREEN** (`relatorio/evidencias/green.txt`) | `f5ec2e8` | **91 passed in 0.15s**, com `git diff d7fe768 f5ec2e8 --stat -- tests docs` **vazio**. |
| **4** | Revisão crítica de cobertura e adição de testes complementares (`tests/`) + evidência `green_revisado.txt` | `8b5934f` | **116 passed in 0.22s** (+25 novos casos de teste, sem alterar `src/` nem `docs/`). |
| **5** | Consolidação do relatório final (`relatorio/RELATORIO.md`) | *(commit final)* | Documentação completa dos passos, interações, evidências e comparação com o Qwen 4B. |

---

## 4. Descrição das Interações com o Modelo

A condução do assistente de IA (Gemini via Antigravity) ocorreu de forma iterativa e supervisionada, com destaque para seis momentos-chave:

1. **Nivelamento de domínio e entendimento do enunciado:** Como não havia conhecimento prévio sobre xadrez, a primeira interação solicitou a tradução dos termos de domínio (`rating FIDE`, `brancas`/`pretas`, `resultado`, `movimentos`, `relógios`) sob a ótica de um sistema administrativo de torneios, além da análise completa dos PDFs do professor (`README.md` e log de 18 páginas do Qwen 3.5 4B) e dos conceitos de casos **válidos**, **inválidos** e **de fronteira**.
2. **Alinhamento metodológico e escolha do diretório:** Antes de iniciar, discutiu-se o risco de um modelo mais forte "não errar" como o Qwen 4B e como o valor de Engenharia de Software continua presente na governança do processo, na tomada de decisões de domínio e na auditoria crítica dos testes. Em seguida, o workspace foi direcionado para a pasta local `tdd_resolucao`, instalando-se o `uv` via `pip` e configurando `pytest` como dependência de desenvolvimento.
3. **Resolução explícita de 12 ambiguidades antes da especificação (Etapa 1):** A IA leu o `README.md` e, em vez de assumir regras por conta própria, listou **12 decisões em aberto** para validação humana:
   - Identidade e igualdade de entidades baseada em `id: str` (dois objetos distintos com o mesmo `id` representam a mesma entidade; unicidade global fica fora do domínio, na persistência);
   - Rejeição de nomes/IDs vazios ou só com espaços, com normalização por `strip()`;
   - Uso estrito de `datetime.date` (rejeitando `datetime.datetime`);
   - `rating_fide: int | None`, aceitando `None` ou inteiros no intervalo inclusivo `[0, 3500]` (rejeitando `bool`);
   - Intervalo inclusivo de torneio (`data_inicio <= data_fim`), permitindo torneio de 1 dia;
   - `data_referencia` padrão igual a `data_inicio` (com opção explícita), rejeição de referência anterior ao nascimento e regra explícita para nascidos em `29/02` (aniversário em ano não bissexto considerado completo a partir de `01/03`);
   - `Inscricao` exigindo `data_inscricao <= torneio.data_inicio`, registrada via `Torneio.registrar_inscricao()` que barra duplicidade do mesmo jogador (mesmo `id`), duplicidade de `inscricao.id` e inscrição de outro torneio;
   - `Partida` com `brancas` e `pretas` distintos e inscritos no mesmo torneio, `resultado` obrigatório via enum `ResultadoPartida`, `movimentos` como sequência de strings não vazias (aceitando lista vazia para W.O., sem engine de xadrez) e relógios em segundos `>= 0` (ambos preenchidos ou ambos `None`);
   - Contrato uniforme de `ValueError` para toda violação de regra ou tipo inválido em tempo de execução.
4. **Revisão conceitual durante o Esqueleto (Etapa 2A):** Após a geração das classes vazias com `NotImplementedError`, houve uma pausa interativa para esclarecer conceitos de POO em Python presentes no esqueleto: o papel de `@property` na proteção de invariantes (impedindo mutação externa de atributos validados no `__init__`), a diferença para métodos comuns com parâmetros e o funcionamento dos métodos especiais `__init__`, `__eq__` e `__hash__`.
5. **Execução disciplinada do ciclo RED → GREEN (Etapas 2B e 3):** A suíte inicial foi derivada diretamente das regras numeradas da especificação (`91` testes) e executada contra o esqueleto, produzindo exatamente **91 falhas por `NotImplementedError`**. Na etapa seguinte, a implementação mínima fez os **91 testes passarem na primeira execução**, sem qualquer modificação em `tests/` ou `docs/`.
6. **Auditoria de cobertura pós-GREEN (Etapa 4):** Mesmo com 100% dos 91 testes passando, foi realizada uma revisão sistemática de cada regra da especificação contra os arquivos de teste, identificando lacunas reais (como `float`/`str` em `rating_fide` e relógios, `id`/`nome` não-string, `data_fim` como `datetime`, `esta_inscrito` retornando `False`, propagação de erro em `calcular_idade_jogador`, `movimentos` como `bytes`, isolamento contra mutação da lista de movimentos e imutabilidade das `@property`). A adição de **25 novos testes** elevou a suíte para **116 testes passando**, sem necessidade de alterar `src/` nem `docs/`.

---

## 5. Artefatos Desenvolvidos

```text
tdd_resolucao/
├── .github/
│   └── copilot-instructions.md       # Regras de governança para a IA
├── docs/
│   └── especificacao-dominio.md      # Especificação completa (regras R-G/J/T/I/P, invariantes e fronteiras)
├── src/
│   └── torneio/
│       ├── __init__.py
│       └── dominio/
│           ├── __init__.py           # Exportações públicas do núcleo
│           ├── _validacoes.py        # Validações internas de texto, date estrito e int estrito
│           ├── jogador.py            # Entidade Jogador
│           ├── torneio.py            # Entidade Torneio
│           ├── inscricao.py          # Entidade Inscricao
│           └── partida.py            # Enum ResultadoPartida e entidade Partida
├── tests/
│   ├── test_jogador.py               # 40 testes (35 iniciais + 5 adicionais)
│   ├── test_torneio.py               # 20 testes (16 iniciais + 4 adicionais)
│   ├── test_inscricao.py             # 18 testes (15 iniciais + 3 adicionais)
│   └── test_partida.py               # 38 testes (25 iniciais + 13 adicionais)
├── relatorio/
│   ├── RELATORIO.md                  # Este relatório
│   └── evidencias/
│       ├── red.txt                   # Saída completa do pytest na fase RED (91 failed)
│       ├── green.txt                 # Saída completa do pytest na fase GREEN (91 passed)
│       └── green_revisado.txt        # Saída completa após testes adicionais (116 passed)
├── pyproject.toml                    # Configuração do projeto uv + pytest (dev)
├── README.md                         # Descrição original do professor
└── uv.lock
```

---

## 6. Evidências do Ciclo TDD e Cobertura em Várias Direções

### 6.1 Distribuição de testes por entidade

| Entidade / Arquivo | RED (`red.txt`) | GREEN (`green.txt`) | Pós-revisão (`green_revisado.txt`) |
|--------------------|-----------------|---------------------|------------------------------------|
| `Jogador` (`tests/test_jogador.py`) | 35 failed (`NotImplementedError`) | 35 passed | 40 passed |
| `Torneio` (`tests/test_torneio.py`) | 16 failed (`NotImplementedError`) | 16 passed | 20 passed |
| `Inscricao` (`tests/test_inscricao.py`) | 15 failed (`NotImplementedError`) | 15 passed | 18 passed |
| `Partida` (`tests/test_partida.py`) | 25 failed (`NotImplementedError`) | 25 passed | 38 passed |
| **Total** | **0 passed / 91 failed** | **91 passed / 0 failed** | **116 passed / 0 failed** |

### 6.2 Prova de integridade entre RED e GREEN

Comando executado entre o commit de RED (`d7fe768`) e o commit de GREEN (`f5ec2e8`):

```bash
git diff d7fe768 f5ec2e8 --stat -- tests docs
```

**Saída obtida:** *(vazia)* — comprovando que nenhum teste nem arquivo de especificação foi alterado durante a fase de implementação.

### 6.3 Exemplos de verificação nas três direções (Válidos, Inválidos e Fronteiras)

- **Casos válidos:** criação de cada entidade com verificação explícita de todos os atributos salvos (incluindo `strip()` em `id`/`nome`/lances, `rating_fide=None`, múltiplos torneios por jogador, todos os 3 valores de `ResultadoPartida` e igualdade entre dois objetos distintos em memória com o mesmo `id`).
- **Casos inválidos (`pytest.raises(ValueError)`):** textos vazios ou só espaços (`""`, `"   "`, `"\t\n"`), tipos inválidos (`bool` no lugar de `int`, `datetime` no lugar de `date`, `float`/`str` em campos numéricos, `bytes` em movimentos), jogador contra si mesmo (inclusive dois objetos diferentes com o mesmo `id`), inscrição duplicada, inscrição de outro torneio, participante não inscrito ou inscrito apenas em outro torneio, resultado fora do enum e relógio informado apenas para um dos jogadores.
- **Casos de fronteira:**
  - `rating_fide`: `0` e `3500` (válidos) vs. `-1` e `3501` (inválidos);
  - Nome: 1 caractere `"A"` (válido) vs. `""` / `"   "` (inválido);
  - Cálculo de idade (`@pytest.mark.parametrize` com 11 fronteiras válidas + 1 inválida): véspera do aniversário, dia exato, dia seguinte, nascimento igual à referência (`0` anos), 1 dia antes do nascimento (`ValueError`), nascido em `29/02` consultado em `28/02` e `01/03` de ano não bissexto e em `28/02`/`29/02` de ano bissexto, além de viradas de ano (`01/01` e `31/12`);
  - `Torneio`: duração de 1 dia (`data_inicio == data_fim`, válido) vs. `data_fim` 1 dia antes de `data_inicio` (inválido);
  - `Inscricao`: `data_inscricao == data_inicio` (válido) vs. 1 dia após `data_inicio` (inválido);
  - `Partida`: `movimentos=[]` (válido), relógios em `0` segundos (válido) vs. `-1` segundo (inválido).

---

## 7. Comparação com o Experimento do Professor (Qwen 3.5 4B)

| Critério | Experimento do Professor (Qwen 3.5 4B) | Esta Atividade (Gemini + Condução Etapa a Etapa) |
|----------|----------------------------------------|--------------------------------------------------|
| **Modo de operação** | Prompt único em modo `auto`; IA atropelou etapas sem perguntar | Interativo etapa por etapa, com aprovação humana e arquivo de governança |
| **Entidades trabalhadas** | Apenas 1 (`Jogador`); `Torneio`, `Inscricao` e `Partida` ficaram de fora | Todas as 4 entidades (`Jogador`, `Torneio`, `Inscricao`, `Partida`) + `ResultadoPartida` |
| **Especificação** | Contradições (`datetime` vs. `date`, `@property` com argumento) e escopo inflado (ex.: regras de xadrez) | 12 ambiguidades fechadas antes dos testes, tipos e contratos consistentes |
| **Fase RED** | `ImportError` na coleta (`0 items collected`) | Esqueleto prévio: **91 testes coletados e 91 falhas por `NotImplementedError`** |
| **Integridade do TDD no GREEN** | Quebrada: IA alterou os testes várias vezes (incluindo contas erradas de idade e renomeação de método) | Preservada: `git diff` vazio em `tests/` e `docs/` entre RED e GREEN |
| **Qualidade dos testes** | 10 testes apenas para `Jogador`, usando `pytest.raises(Exception)` genérico e sem fronteiras críticas | **116 testes** nas 4 entidades, `pytest.raises(ValueError)`, fronteiras parametrizadas e revisão de lacunas |
| **Empacotamento (`uv`)** | `pytest` instalado como dependência principal (`dependencies`) | `pytest` isolado em `[dependency-groups] dev`; núcleo sem dependências externas |

---

## 8. Conclusão

A reprodução controlada do ciclo **Spec-Driven + TDD (RED → GREEN)** demonstrou que o resultado obtido com IA generativa depende tanto da capacidade do modelo quanto da **disciplina de engenharia aplicada na condução**: especificar e resolver ambiguidades antes do código, separar o esqueleto para garantir um RED legítimo, proibir alterações nos testes durante o GREEN e auditar a cobertura de forma crítica após os testes passarem. Todas as quatro entidades alvo foram implementadas com arquitetura hexagonal pura e validadas por **116 testes automatizados** cobrindo cenários válidos, inválidos e de fronteira.
