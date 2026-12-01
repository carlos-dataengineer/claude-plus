---
name: painel-plus
description: "Painel Claude+: abre o painel de tokens do Claude Code em abas (ao vivo, consumo diário e semanal com metas, monitor, distribuição, advisor e subagentes, configuração, sessões). Gera o artefato e liga o painel ao vivo local, que reage em tempo real. Use quando pedirem o painel do Claude+, painel de tokens, consumo do dia ou da semana, metas de tokens, para onde foram os tokens, gasto por modelo, cache ou advisor."
license: MIT
metadata:
  version: 1.3.0
---

# Painel Claude+

Mostra, com os números reais do Claude Code desta máquina, para onde foram os tokens, quanto foi gasto hoje e na semana, e o que ajustar. Faz parte do Claude+ (skill `eficiencia-plus`).

Há dois modos, com a mesma página em abas:
- **Artefato**: foto do momento, publicada no claude.ai, com o período em reprodução. Abre em qualquer lugar.
- **Ao vivo**: servidor local em `http://127.0.0.1:47850`. Cada resposta do Claude Code aparece na hora (rajadas no fluxo, contadores de hoje e da semana, log real). Só funciona nesta máquina.

## Como abrir

1. Ache a pasta do painel, nesta ordem:
   - `~/.claude/claude-plus/` (instalado pelo `install.sh` / `install.ps1`);
   - `${CLAUDE_PLUGIN_ROOT}/painel/` (instalado como plugin);
   - `painel/` no clone do repositório.
   Use Python 3.8+ (no Windows, `python`; `python3` pode ser o atalho da Store, que não roda).
2. **Artefato**: rode `python "<pasta>/gerar_painel.py" --artefato` (opções: `--dias 7`, `--saida <arquivo>`; sem `--saida`, grava `~/.claude/claude-plus/painel-artefato.html`) e publique o arquivo com a ferramenta Artifact (ícone `chart`). Se já houver um artefato do painel nesta conversa, publique o mesmo caminho para manter o link.
3. **Ao vivo**: verifique `http://127.0.0.1:47850/api/saude`. Se não responder, inicie `python "<pasta>/painel_vivo.py"` em segundo plano (é um servidor que fica rodando; use a forma de iniciar servidores da sua sessão, por exemplo `preview_start` com uma entrada no `.claude/launch.json`, e nunca espere ele terminar). Abra `http://127.0.0.1:47850` no navegador embutido, se houver, ou passe o link. Para encerrar: `python "<pasta>/painel_vivo.py" --parar`.
4. Se a ferramenta de artefato não existir, faça só o passo 3 (ou abra `~/.claude/claude-plus/painel.html`).
5. Responda em poucas linhas: consumo de hoje e da semana contra as metas, a maior fonte de gasto, a taxa de cache, se leitura e testes estão em Haiku e os alertas em vermelho, com a ação concreta de cada um (detalhes na skill `eficiencia-plus`).

## Metas

Na aba Configuração a pessoa define meta diária e semanal (em milhões de tokens), o que conta na meta (padrão: sem cache lido, porque leitura de cache é barata e domina o volume) e o percentual de aviso. No modo ao vivo as metas vão para `~/.claude/claude-plus/orcamento.json` e o artefato também as usa na próxima geração; no artefato puro ficam só no navegador.

## O que o painel lê

- `~/.claude/projects/*/*.jsonl` e `.../subagents/*.jsonl`: só os campos de uso (entrada, saída, cache lido, cache gravado), o modelo, a data e hora e o tipo de subagente. Chamadas do advisor aparecem como `advisor_message`. Cada resposta é contada uma vez.
- `~/.claude/settings.json` (`model`, `advisorModel`, `CLAUDE_CODE_SUBAGENT_MODEL`, `..._FORCE`), o `model:` de cada arquivo em `~/.claude/agents`, o bloco do Claude+ no `CLAUDE.md` e as metas.

Nunca entram no painel: texto das conversas, nomes de projeto, caminhos ou descrições de tarefa. O artefato é privado por padrão. O servidor ao vivo escuta só em 127.0.0.1, recusa outros Host e só grava `orcamento.json`.

## Limites

- Volume de tokens, não dinheiro nem limite do plano. Para custo, use `/usage`.
- Só o que está registrado nesta máquina; sessões na nuvem ou em outro computador não entram.
- O artefato não lê dados em tempo real; o tempo real é o modo ao vivo local.
- Dias e horas no fuso local; semana de segunda a domingo.
