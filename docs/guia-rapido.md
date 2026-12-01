# Guia rápido

Instale, ligue o advisor e confira que tudo funciona. Leva uns 3 minutos.

## Pré-requisitos

- Claude Code conectado à **API da Anthropic** ou a uma **assinatura**. O advisor não existe no Amazon Bedrock, no Google Cloud Agent Platform nem no Microsoft Foundry.
- Claude Code atualizado. O `/advisor` fora do terminal interativo (modo `-p`, Agent SDK, app desktop) pede a v2.1.260 ou mais nova; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` pede a v2.1.257.
- O advisor é ligado por uma feature flag que o Claude Code busca da Anthropic. Se você desliga essa busca (por exemplo com `DISABLE_TELEMETRY`), o advisor fica desligado.
- Python 3.8+ para o painel de tokens e, no macOS/Linux, para o ajuste opcional do `settings.json`. Sem Python, o resto instala normalmente.

## Opção A: instalador (um comando)

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash
```

Para também gravar `model`, `advisorModel` e `CLAUDE_CODE_SUBAGENT_MODEL` no `settings.json`, rode `$env:CLAUDE_PLUS_SETTINGS = '1'` antes do comando no Windows, ou troque o final por `bash -s -- --settings` no macOS/Linux.

O que o instalador faz:

| Item | Comportamento |
|---|---|
| `~/.claude/skills/eficiencia-plus/` e `~/.claude/skills/painel-plus/` | Copia; se já existe uma pasta com o mesmo nome que não é do Claude+, pula e avisa |
| `~/.claude/agents/*.md` | Copia os 3 subagentes; um arquivo com o mesmo nome que não é do Claude+ fica intacto |
| `~/.claude/CLAUDE.md` | Grava a regra padrão no bloco `claude-plus:inicio` / `claude-plus:fim` (backup antes; rodar de novo não duplica) |
| `~/.claude/settings.json` | Só com `--settings`: mescla as 3 chaves e mantém o resto (backup antes) |
| `~/.claude/claude-plus/` | Copia o gerador do painel e já gera `painel.html` com o seu uso real |

> **Atenção ao `CLAUDE_CODE_SUBAGENT_MODEL=haiku`.** Ele vale para **todo** subagente que não declara `model:` no próprio arquivo, inclusive os seus e os de plugins. Se você tem agentes que precisam de um modelo mais forte, declare `model:` neles ou deixe essa variável de fora. Os subagentes do Claude+ já declaram o modelo e funcionam sem ela. O painel lista quem seria afetado.

## Opção B: manual

1. Copie `agents/*.md` para `~/.claude/agents/`.
2. Acrescente o conteúdo de [`ativacao/sempre-ativo.md`](../ativacao/sempre-ativo.md) ao seu `~/.claude/CLAUDE.md`.
3. Mescle [`config/settings.json`](../config/settings.json) no seu `~/.claude/settings.json` (leia o aviso acima):

   ```json
   {
     "model": "sonnet",
     "advisorModel": "opus",
     "env": { "CLAUDE_CODE_SUBAGENT_MODEL": "haiku" }
   }
   ```

4. Copie `skills/eficiencia-plus/` e `skills/painel-plus/` para `~/.claude/skills/`.
5. Copie `painel/gerar_painel.py`, `painel/painel_vivo.py` e `painel/painel_modelo.html` para `~/.claude/claude-plus/`.

No Windows, `~` é a sua pasta de usuário (por exemplo `C:\Users\seu-nome`).

## Ligue e confira

Reinicie a sessão (o `CLAUDE.md` só vale a partir de `/clear`, `/compact` ou reinício) e rode:

| Comando | Esperado |
|---|---|
| `/advisor opus` | `Advisor set to` seguido do modelo, e depois a notificação "Advisor Tool (experimental) is on" |
| `/advisor` | Mostra o advisor atual |
| `/tasks` | Depois de um subagente rodar, mostra o modelo real dele |
| `/usage` | Uso por modelo e a linha `Prompt cache (main)` |
| `/painel-plus` | Atualiza o painel de tokens e abre como artefato |

Para ver o conselho que o Opus deu, pressione `Ctrl+O` na linha `Advising`.

## Quer mais ou menos consultas?

Não há configuração para isso: diga no prompt. Exemplos:

- Mais: `consulte o advisor antes de começar a migração e antes de dizer que terminou`
- Mais curto (a saída do advisor é o maior fator de custo): `(Advisor: please keep your guidance under 80 words. I need a focused starting point, not a comprehensive plan.)`

## Desfazer

- `/advisor off` desliga só o advisor.
- `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` desabilita a ferramenta por completo.
- Para tirar tudo o que o Claude+ instalou (skills, painel, subagentes, bloco do `CLAUDE.md` e as chaves do `settings.json` que ainda tiverem o valor do Claude+), rode o desinstalador:

```powershell
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.sh | bash
```

## Como medir se valeu a pena

Antes e depois, em tarefas parecidas, compare em `/usage` e no painel (`/painel-plus`): custo por modelo, taxa de cache e a parcela de subagentes. A Anthropic recomenda validar na sua própria carga, rodando três cenários: Sonnet sozinho, Sonnet com advisor Opus e Opus sozinho.
