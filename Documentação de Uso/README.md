# Documentação de Uso

Resumo em português de cada página oficial da Anthropic que sustenta este projeto, consultado em 30/11/2026. São **resumos fiéis**, não cópias literais, e **não substituem** as páginas originais. Versões, aliases e pares de modelos mudam rápido: reconfira a fonte antes de citar um número de versão.

> Por que resumos e não cópias? O conteúdo das páginas pertence à Anthropic. Este repositório resume com palavras próprias e linka a fonte, o que também evita desatualização silenciosa.

## As 7 fontes

| Arquivo | Fonte oficial |
|---|---|
| [01-blog-advisor-strategy.md](01-blog-advisor-strategy.md) | [The advisor strategy](https://claude.com/blog/the-advisor-strategy) |
| [02-advisor-claude-code.md](02-advisor-claude-code.md) | [Advisor – Claude Code Docs](https://code.claude.com/docs/en/advisor) |
| [03-subagentes.md](03-subagentes.md) | [Subagents – Claude Code Docs](https://code.claude.com/docs/en/sub-agents) |
| [04-modelos-e-effort.md](04-modelos-e-effort.md) | [Model configuration – Claude Code Docs](https://code.claude.com/docs/en/model-config) |
| [05-custos-e-tokens.md](05-custos-e-tokens.md) | [Manage costs effectively – Claude Code Docs](https://code.claude.com/docs/en/costs) |
| [06-prompt-cache.md](06-prompt-cache.md) | [Prompt caching – Claude Code Docs](https://code.claude.com/docs/en/prompt-caching) |
| [07-advisor-api.md](07-advisor-api.md) | [Advisor tool – Claude API Docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool) |

## Pontos que costumam gerar engano

1. Subagentes **não** rodam em Haiku por padrão; o Explore usa o modelo da conversa principal.
2. Quem decide quando chamar o advisor é o executor. No Claude Code não há limite nem forçamento.
3. O advisor precisa ter ranking igual ou maior que o modelo principal. Haiku não pode ser advisor.
4. O advisor não existe em Bedrock, Google Cloud Agent Platform nem Microsoft Foundry.
5. Trocar de modelo no meio da tarefa custa um turno sem cache. Ligar e desligar o advisor, não.
