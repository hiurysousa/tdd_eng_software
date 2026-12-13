# Instruções de Governança para IA — Projeto Torneio de Xadrez (Spec-Driven + TDD)

Estas diretrizes complementam as restrições do `README.md` e devem ser seguidas em todas as interações:

1. **Executar apenas a etapa solicitada:** Nunca antecipar código, testes ou funcionalidades de etapas futuras.
2. **Explicitar ambiguidades sem decidir sozinho:** Sempre que um requisito estiver em aberto ou ambíguo, listar as perguntas e aguardar a decisão humana antes de prosseguir.
3. **Integridade dos testes (regra de ouro do TDD):** Nunca modificar testes apenas para acomodar uma implementação incorreta ou fazê-los passar. Caso um teste pareça incorreto, parar, explicar o motivo e pedir aprovação explícita antes de qualquer alteração.
4. **Exceções específicas de domínio:** Violações de regras de negócio e invariantes devem levantar `ValueError`. Nunca usar `pytest.raises(Exception)` genérico nos testes.
5. **Implementação mínima (YAGNI):** Na fase GREEN, implementar apenas o código necessário para satisfazer os testes e a especificação. Não implementar regras sem testes correspondentes.
6. **Arquitetura hexagonal:** Manter o núcleo de domínio (`src/torneio/dominio`) puro, usando apenas a biblioteca padrão do Python, sem dependências de frameworks externos, persistência ou interface de usuário.
7. **Soluções simples e verificáveis:** Priorizar clareza, previsibilidade e facilidade de auditoria.
