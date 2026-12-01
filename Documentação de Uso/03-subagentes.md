# Subagentes no Claude Code
Fonte: https://code.claude.com/docs/en/sub-agents

Subagentes são assistentes especializados, cada um com sua janela de contexto, prompt, acesso a ferramentas e permissões próprios. Servem para: preservar contexto (exploração fica fora da conversa principal; só o resumo volta), impor restrições de ferramentas, reutilizar configurações, especializar comportamento e controlar custo roteando tarefas para modelos mais baratos como Haiku. Contam no mesmo limite de uso da conversa principal.

## Subagentes embutidos
| Agente | Modelo | Ferramentas | Uso |
|---|---|---|---|
| Explore | Modelo da conversa principal (se o principal é Fable, usa o Opus do alias `opus` em assinatura, Console ou gateway; em Bedrock/Google/Foundry fica no principal) | Somente leitura | Busca e análise rápida de código (profundidade quick, medium ou very thorough) |
| Plan | Herda o principal | Somente leitura | Pesquisa de código no modo plano |
| general-purpose | `CLAUDE_CODE_SUBAGENT_MODEL` se definido, senão o principal | Todas | Tarefas de vários passos com exploração e ação |
| claude | Segue a ordem de modelo | Todas | Coringa |
| statusline-setup | Sonnet | — | `/statusline` |
| claude-code-guide | Haiku | — | Perguntas sobre recursos do Claude Code |

Um subagente de usuário ou projeto chamado `Explore` substitui o embutido e pode ter `model: haiku`. Desabilitar: `permissions.deny: ["Agent(Explore)"]`; todos: negar a ferramenta `Agent`; só Explore e Plan: `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1`.

## Onde ficam (prioridade, do maior para o menor)
1. Configurações gerenciadas (organização)
2. Flag `--agents` (só a sessão)
3. `.claude/agents/` (projeto, versionável)
4. `~/.claude/agents/` (todos os seus projetos)
5. Pasta `agents/` de plugin

Em colisão de nome, vence o de maior prioridade. A busca é recursiva; só o campo `name` define a identidade.

## Formato do arquivo
```markdown
---
name: code-reviewer
description: Reviews code for quality and best practices
tools: Read, Glob, Grep
model: sonnet
---
Prompt de sistema do subagente...
```
O corpo é o prompt. O subagente recebe esse prompt mais detalhes básicos de ambiente, não o prompt de sistema do Claude Code.

## Campos do frontmatter
Só `name` e `description` são obrigatórios. Campos desconhecidos são ignorados em silêncio.
`name`, `description`, `tools`, `disallowedTools`, `model` (sonnet, opus, haiku, fable, ID completo ou inherit), `permissionMode`, `maxTurns`, `autoCompactWindow` (100000 a 1000000, inteiro simples), `skills` (até 32), `mcpServers`, `hooks`, `memory` (user, project, local), `background`, `omitClaudeMd`, `effort`, `isolation: worktree`, `color`, `initialPrompt`, `experimental.cacheTtl` (5m ou 1h).
Subagentes de plugin ignoram `hooks`, `mcpServers` e `permissionMode`.

## Resolução do modelo
1. Parâmetro `model` que o Claude passa na chamada
2. `model` do frontmatter (`inherit` = principal)
3. `CLAUDE_CODE_SUBAGENT_MODEL` (alias ou ID)
4. Modelo da conversa principal
Antes da v2.1.251 a variável vinha primeiro e sobrepunha o frontmatter. Modelos bloqueados por `availableModels` são substituídos. Subagentes herdam a configuração de extended thinking (v2.1.198+). Confira o modelo real com `/tasks`.

Forçar um modelo em todos: além de `CLAUDE_CODE_SUBAGENT_MODEL`, defina `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+):
```json
{ "env": { "CLAUDE_CODE_SUBAGENT_MODEL": "haiku", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1" } }
```
Forçado ignora o `model` de definições. Só com `_FORCE` e sem a primeira, subagentes usam o principal (Explore mantém o seu).

## Ferramentas e permissões
Subagentes herdam as ferramentas da conversa, sempre sem `AskUserQuestion`, `EnterPlanMode`, `ExitPlanMode` (salvo `permissionMode: plan`), `ScheduleWakeup`, `WaitForMcpServers`, `Workflow`, `EndConversation` e `Agent` no limite de profundidade. Em segundo plano há conjunto reduzido de ferramentas nativas, mas mantêm todas as MCP.
- Somente leitura: `tools: Read, Grep, Glob, Bash`.
- Denylist: `disallowedTools: Write, Edit`.
- MCP: `mcp__github__*` em `tools`; `mcp__*` em `disallowedTools` retira todas.
- `disallowedTools` com especificador (ex.: `Bash(git push *)`) remove a ferramenta inteira; use regra `permissions.deny` para bloquear comandos.
- Se nenhuma entrada de `tools` resolver, o subagente falha ao iniciar.
- Restringir quais subagentes podem ser criados só vale para o agente da thread principal (`claude --agent`): `tools: Agent(worker, researcher), Read, Bash`.
- Modos de permissão: default, acceptEdits, auto, dontAsk, bypassPermissions (só se o principal usa), plan.
- Memória persistente (`memory: user|project|local`): primeiras 200 linhas ou 25 KB do `MEMORY.md`.
- Hooks no frontmatter rodam só enquanto o subagente está ativo (`Stop` vira `SubagentStop`). Exemplo oficial de validação de SQL somente leitura via `PreToolUse` com script que bloqueia INSERT, UPDATE, DELETE, DROP, CREATE, ALTER e TRUNCATE.

## Invocação
- Delegação automática pela `description` ("use proactively" estimula).
- Linguagem natural ou @-menção (`@"code-reviewer (agent)"`, `@agent-<nome>`).
- Sessão inteira como subagente: `claude --agent code-reviewer` ou `"agent"` no settings.
- Primeiro plano bloqueia e repassa permissões; segundo plano roda em paralelo (padrão para subagentes criados pelo Claude; `CLAUDE_CODE_FORK_SUBAGENT=0` faz o Claude esperar).

## Subagente x conversa principal
Use a principal quando há vai e vem frequente, fases com muito contexto compartilhado, mudança rápida e pontual, ou latência importa. Use subagentes quando a saída é verbosa e dispensável, quando quer impor restrições de ferramentas, ou o trabalho é autocontido e devolve resumo. Para prompts reutilizáveis no contexto principal, use skills; para pergunta rápida sobre a conversa, `/btw`.

Padrões: isolar operações de alto volume; pesquisa paralela (funciona melhor com caminhos independentes); encadeamento (revisor, depois otimizador).

## Contexto do subagente
Subagente comum começa limpo: seu prompt + ambiente, a mensagem de delegação, CLAUDE.md (menos Explore, Plan e `omitClaudeMd`), snapshot de git (exceto Explore e Plan), skills pré-carregadas. Não recebe histórico, skills invocadas nem arquivos já lidos. Para passar uma regra, repita na mensagem de delegação.

## Retomar
Cada invocação cria uma instância nova, a menos que se retome via `SendMessage` (nome ou ID). Explore e Plan são de uma só vez. Transcrições em `~/.claude/projects/{projeto}/{sessao}/subagents/` por 30 dias (`cleanupPeriodDays`). Subagentes têm auto-compactação própria (`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` vale também).

## Fork
Subagente que herda a conversa inteira (mesmo prompt de sistema, ferramentas, modelo e histórico). Inicie com `/subtask <tarefa>`. Como o prefixo é idêntico, a primeira requisição reutiliza o cache do principal, custando menos que subagente novo quando precisa do mesmo contexto. Não pode criar forks. Fork mode vem ligado por padrão (v2.1.302; terminal interativo desde v2.1.232); desligar com `Agent(fork)` em deny ou `CLAUDE_CODE_FORK_SUBAGENT=0`.

## Boas práticas oficiais
Subagentes focados em uma tarefa; descrições que o distingam dos demais (orçamento de 15.000 tokens para todas); só as ferramentas necessárias; versionar os do projeto.

## Limites
Aninhamento até 3 níveis (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); 20 simultâneos (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, v2.1.217+); sem limite de total. Nomes não podem conter `:`. Resultados voltam ao contexto principal. A saída do subagente é escaneada antes de o Claude ler (pode inserir barras invertidas ou linha de marcação, sem remover conteúdo).

## Exemplos oficiais
code-reviewer (somente leitura, `model: inherit`), debugger (com Edit), data-scientist (`model: sonnet`, SQL/BigQuery), db-reader (Bash com hook que só permite SELECT), code-improver (`model: sonnet`, Read/Grep/Glob).
