# Torneio — Demonstração de TDD com IA

## Contexto

Desenvolver incrementalmente o núcleo de domínio de um sistema para gerenciamento de torneios de xadrez e registro de partidas.

O objetivo desta atividade é demonstrar a aplicação do Desenvolvimento Orientado a Testes (TDD), utilizando uma IA generativa como assistente de desenvolvimento.

## Requisitos iniciais

O sistema deverá permitir:

- Representar jogadores com nome, data de nascimento e rating FIDE.
- Representar torneios com nome e datas de realização.
- Inscrever jogadores em torneios.
- Calcular a idade de um jogador na data de referência do torneio.
- Registrar partidas entre participantes, resultados, movimentos e estado final dos relógios.

As regras de negócio devem ser identificadas e especificadas antes da implementação.

## Requisitos técnicos

- Linguagem: Python.
- Gerenciador de projetos e dependências: uv.
- Framework de testes: pytest.
- Arquitetura: hexagonal, mantendo entidades e regras de negócio independentes da persistência e da interface de usuário.
- Documentação: arquivos Markdown no diretório `docs/`.

## Processo de desenvolvimento

### Etapa 1 — Especificação

Identifique as entidades, os relacionamentos, as regras de negócio e suas invariantes. Documente as especificações em `docs/`, incluindo exemplos e critérios de aceitação. Não implemente código nesta etapa.

### Etapa 2 — Testes (Red)

Selecione uma regra de negócio simples. Implemente testes automatizados utilizando pytest, contemplando cenários válidos, inválidos e casos de fronteira. Execute os testes e confirme que falham pela ausência do comportamento esperado.

### Etapa 3 — Implementação (Green)

Implemente apenas o código necessário para satisfazer os testes. Execute novamente a suíte e confirme que os testes passam.

### Etapa 4 — Refatoração (Refactor)

Avalie oportunidades de melhoria no código, mantendo o comportamento especificado. Execute novamente os testes para verificar a ausência de regressões.

### Etapa 5 — Evolução

Repita o ciclo para outra regra de negócio, preservando os testes existentes.

## Restrições para a IA

- Não antecipar a implementação de funcionalidades ainda não especificadas.
- Não implementar regras de negócio sem testes correspondentes.
- Não modificar testes apenas para acomodar implementações incorretas.
- Explicitar ambiguidades e pressupostos identificados.
- Priorizar soluções simples e verificáveis.
- Manter o núcleo de domínio independente de frameworks externos.
