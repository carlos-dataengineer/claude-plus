---
name: painel-plus
description: "Painel Claude+: gera e abre como artefato o painel vivo de tokens do Claude Code (fluxo executor, advisor, subagentes e cache; distribuição por papel e modelo; linha do tempo; alertas de configuração; checklist de economia). Use quando pedirem o painel do Claude+, painel de tokens, para onde foram os tokens, gasto por modelo, uso de cache ou do advisor."
license: MIT
metadata:
  version: 1.1.0
---

# Painel Claude+

Mostra, com os números reais do Claude Code desta máquina, para onde foram os tokens e o que ajustar. Faz parte do Claude+ (skill `eficiencia-plus`).

## Como abrir

1. Ache o gerador, nesta ordem:
   - `~/.claude/claude-plus/gerar_painel.py` (instalado pelo `install.sh` / `install.ps1`);
   - `${CLAUDE_PLUGIN_ROOT}/painel/gerar_painel.py` (instalado como plugin);
   - `painel/gerar_painel.py` no clone do repositório.
2. Rode com Python 3.8+ e a opção de artefato (no Windows, `python`; `python3` pode ser o atalho da Store, que não roda):
   ```
   python "<gerador>" --artefato
   ```
   Opções: `--dias 7` (padrão 30) e `--saida <arquivo>`. Sem `--saida`, grava `~/.claude/claude-plus/painel-artefato.html`.
3. Publique o arquivo gerado como artefato (ferramenta Artifact, ícone `chart`). Se já houver um artefato do painel nesta conversa, publique o mesmo caminho para manter o link. Se a ferramenta de artefato não existir nesta sessão, rode sem `--artefato` e abra `~/.claude/claude-plus/painel.html` no navegador.
4. Responda em poucas linhas com o que o painel mostra de mais importante: a maior fonte de gasto, a taxa de cache, se a leitura e os testes estão em Haiku e os alertas em vermelho. Sugira a ação concreta de cada alerta (os detalhes estão na skill `eficiencia-plus`).

## O que o painel lê

- `~/.claude/projects/*/*.jsonl` e `.../subagents/*.jsonl`: só os campos de uso (tokens de entrada, saída, cache lido e cache gravado), o modelo, a data e o tipo de subagente. Chamadas do advisor aparecem como `advisor_message`.
- `~/.claude/settings.json` (`model`, `advisorModel`, `CLAUDE_CODE_SUBAGENT_MODEL`, `..._FORCE`), o `model:` de cada arquivo em `~/.claude/agents` e se o bloco do Claude+ está no `CLAUDE.md`.

Nunca entram no painel: texto das conversas, nomes de projeto, caminhos ou descrições de tarefa. O artefato é privado por padrão; avise isso se a pessoa quiser compartilhar.

## Limites

- Os números são de volume de tokens, não de dinheiro. Para custo, use `/usage`.
- Mostra o que está registrado nesta máquina; sessões na nuvem ou em outro computador não entram.
- É uma foto do momento: para atualizar, rode de novo.
