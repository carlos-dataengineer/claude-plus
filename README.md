# Claude+

**Use o Claude com eficiência: o Sonnet executa, o Opus aconselha e o Haiku faz o trabalho braçal nos subagentes.**

Claude+ é uma skill em português para o Claude Code (e para o app e o site do Claude). Ela junta, num lugar só, o que a documentação oficial da Anthropic diz sobre advisor, subagentes, escolha de modelo, effort, prompt cache e redução de tokens. E transforma isso numa rotina que já vem ligada.

> Projeto independente da comunidade, sem vínculo com a Anthropic. Os números citados são dos benchmarks publicados pela Anthropic, variam conforme a tarefa e devem ser validados no seu próprio uso.

## A ideia em uma frase

O modelo barato conduz a tarefa do começo ao fim. O modelo forte só entra nos momentos que decidem o resultado: o plano, uma trava, a revisão final. Ler e buscar vai para um modelo pequeno em subagentes, para não encher o contexto principal.

| Camada | Modelo | Faz |
|---|---|---|
| Executor (principal) | Sonnet | Escreve, roda código, itera com as ferramentas |
| Conselheiro (advisor) | Opus | Lê a conversa e devolve plano, correção ou sinal de parar |
| Subagentes de leitura | Haiku | Buscam, leem e rodam testes e devolvem só o resumo |

Exemplo do dia a dia: você pede uma migração grande. O Sonnet explora o código, consulta o Opus antes de começar a escrever, manda o `executor-testes` rodar a suíte e trazer só o que falhou, e consulta o Opus de novo antes de dizer que terminou. Você paga Opus em duas respostas curtas, não na sessão inteira.

## O que vem no pacote

| Item | Onde fica depois de instalado | Para quê |
|---|---|---|
| Skill `eficiencia-plus` | `~/.claude/skills/eficiencia-plus` | O guia completo, com fontes: advisor, pares de modelos, subagentes, effort, cache, checklist de tokens e API |
| Subagente `explorador` (haiku) | `~/.claude/agents/explorador.md` | Busca e lê arquivos, logs e páginas e devolve um resumo curto |
| Subagente `executor-testes` (haiku) | `~/.claude/agents/executor-testes.md` | Roda testes e builds e devolve só as falhas |
| Subagente `revisor` (sonnet) | `~/.claude/agents/revisor.md` | Revisa o diff antes de concluir |
| Regra padrão sempre ativa | bloco marcado no `~/.claude/CLAUDE.md` | Quando consultar o advisor, o que delegar, higiene de contexto |
| Ajuste de settings (opcional) | `~/.claude/settings.json` | `model: sonnet`, `advisorModel: opus`, subagentes em haiku |

A regra padrão está em [ativacao/sempre-ativo.md](ativacao/sempre-ativo.md) e o ajuste de settings em [config/settings.json](config/settings.json).

## Instalar

**Windows (PowerShell):**

```powershell
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

**macOS e Linux:**

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash
```

Isso instala a skill, os três subagentes e a regra padrão. O instalador **não mexe** no seu `settings.json` a menos que você peça:

```powershell
$env:CLAUDE_PLUS_SETTINGS = '1'; irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash -s -- --settings
```

Outras opções (no bash como `--opcao`, no PowerShell como variável de ambiente):

| bash | PowerShell | Efeito |
|---|---|---|
| `--settings` | `CLAUDE_PLUS_SETTINGS=1` | Grava `model`, `advisorModel` e `CLAUDE_CODE_SUBAGENT_MODEL` (backup antes) |
| `--no-agents` | `CLAUDE_PLUS_NO_AGENTS=1` | Não instala os subagentes |
| `--no-always-on` | `CLAUDE_PLUS_NO_ALWAYS_ON=1` | Não escreve a regra no `CLAUDE.md` (a skill só age quando chamada) |
| `--ref v1.0.0` | `CLAUDE_PLUS_REF=v1.0.0` | Instala uma versão específica |

Cuidados do instalador:
- faz backup do `CLAUDE.md` e do `settings.json` (`*.antes-claude-plus.bak`) antes da primeira alteração;
- no `CLAUDE.md`, só mexe dentro do bloco `<!-- claude-plus:inicio ... -->` / `<!-- claude-plus:fim -->`;
- não sobrescreve uma skill ou um subagente com o mesmo nome que não seja do Claude+;
- pode rodar de novo para atualizar, sem duplicar nada.

### Como plugin do Claude Code

```text
/plugin marketplace add carlos-dataengineer/claude-plus
/plugin install claude-plus@claude-plus
```

O plugin traz a skill, os subagentes e um gancho que liga a regra padrão no início de cada sessão. Ele não altera o `settings.json`; para isso, use o instalador com `--settings` ou digite `/advisor opus` numa sessão.

### No app ou no site do Claude (claude.ai, Cowork)

Baixe `eficiencia-plus-skill.zip` na [página de releases](https://github.com/carlos-dataengineer/claude-plus/releases/latest) e envie em **Configurações > Capacidades > Skills**. Ali o advisor não existe como ferramenta, então a skill aplica só a parte de subagentes e de higiene de contexto.

## Depois de instalar

1. Abra uma sessão nova do Claude Code.
2. Se não usou `--settings`, ligue o conselheiro: `/advisor opus`.
3. Meça: `/usage` antes e depois de uma semana de uso (gasto por modelo, taxa de acerto do cache, quanto vai para subagentes).
4. Para ajustar algo, peça em linguagem natural: "use o Claude+ para reduzir o custo desta sessão" ou "configure os subagentes em haiku".

## Limites honestos

- O advisor é experimental. Funciona com a API da Anthropic ou com assinatura; não existe no Bedrock, no Google Cloud Agent Platform nem no Microsoft Foundry. `DISABLE_TELEMETRY` e flags parecidas deixam o advisor desligado.
- Um par de modelos inválido faz o Claude Code seguir **sem** advisor, sem erro. Confira em `/advisor`.
- A regra no `CLAUDE.md` ocupa um pouco de contexto em toda sessão; por isso ela é curta. Os detalhes ficam na skill, que só carrega quando é preciso.
- Versões, aliases e pares aceitos mudam rápido. A skill cita as páginas oficiais; reconfira antes de afirmar um número de versão.

## Desinstalar

```powershell
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.sh | bash
```

Remove a skill, os subagentes do Claude+, o bloco do `CLAUDE.md` e os ajustes do `settings.json` que ainda estiverem com o valor do Claude+. Os backups ficam onde estão.

## Fontes oficiais

- [The advisor strategy](https://claude.com/blog/the-advisor-strategy)
- [Advisor no Claude Code](https://code.claude.com/docs/en/advisor)
- [Subagentes](https://code.claude.com/docs/en/sub-agents)
- [Modelos e effort](https://code.claude.com/docs/en/model-config)
- [Custos](https://code.claude.com/docs/en/costs)
- [Prompt caching](https://code.claude.com/docs/en/prompt-caching)
- [Advisor tool na API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool)

## Contribuir e licença

Veja [CONTRIBUTING.md](CONTRIBUTING.md) e [SECURITY.md](SECURITY.md). Licença [MIT](LICENSE).
