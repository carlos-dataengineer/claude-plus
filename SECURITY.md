# Política de segurança

## Versões suportadas

Só a versão mais recente (branch `main` e a última tag) recebe correções.

## Como relatar uma vulnerabilidade

**Não abra uma issue pública.** Use o [relato privado de vulnerabilidades](https://github.com/carlos-dataengineer/claude-plus/security/advisories/new) do GitHub, contando o que acontece, o impacto e como reproduzir.

## Escopo

- **Instaladores** (`install.*`, `uninstall.*`, `scripts/merge_settings.py`): apagar ou sobrescrever algo fora da pasta da skill, dos três subagentes do Claude+, do bloco marcado do `CLAUDE.md` ou das chaves do `settings.json` que o Claude+ grava (`model`) e retira (`advisorModel` e `CLAUDE_CODE_SUBAGENT_MODEL` da v1).
- **Skill, subagentes e ativação**: instruções que levem o agente a expor dados, executar algo não pedido ou ignorar regras de segurança.
- **Plugin** (`.claude-plugin/`, `hooks/`): o gancho só imprime um texto, nada mais.
- **Painel** (`painel/`): ler do registro local algo além de números, modelo, data e tipo de subagente (texto de conversa, nome de projeto, caminho), ou gravar fora de `~/.claude/claude-plus`.

## Para quem usa

Leia o script antes de rodar. Ele só copia arquivos deste repositório para `~/.claude` (skill, subagentes, bloco no `CLAUDE.md`) e, se você pedir com `--settings`, fixa o Opus no `settings.json` e retira as chaves antigas da v1. Faz backup antes de alterar arquivos seus e não baixa nem executa nada além do próprio repositório.
