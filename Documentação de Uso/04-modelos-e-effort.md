# Modelos, effort e thinking no Claude Code
Fonte: https://code.claude.com/docs/en/model-config
(A página é longa; o texto lido cobre a maior parte. As seções finais sobre cache ao trocar de modelo e padrões por plano estão em 06-prompt-cache.md e na página original.)

## Aliases
| Alias | Comportamento |
|---|---|
| default | Limpa a escolha e volta ao padrão da conta |
| best | O que `fable` resolve (onde há Fable), senão `opus` |
| fable | Fable do seu provedor; tarefas mais difíceis e longas (resolve para Fable 5.1 salvo `ANTHROPIC_DEFAULT_FABLE_MODEL`) |
| sonnet | Sonnet mais recente para código do dia a dia |
| opus | Opus mais recente para raciocínio complexo |
| haiku | Rápido e eficiente para tarefas simples |
| sonnet[1m], opus[1m] | Janela de 1M tokens (sem efeito se o alias já resolve para modelo com 1M nativo) |
| opusplan | `opus` no modo plano, `sonnet` na execução |

Alvos na API da Anthropic: opus = Opus 5.5, sonnet = Sonnet 5.5, haiku = Haiku 5.5. Em Bedrock e Google Cloud Agent Platform: Opus 5.5, Sonnet 4.5, Haiku 4.5. Em Foundry: Opus 4.6, Sonnet 4.5, Haiku 4.5. Aliases se movem com o tempo; para fixar versão use ID completo (ex.: `claude-opus-5-5`) ou `ANTHROPIC_DEFAULT_*_MODEL`. Versões mínimas do Claude Code: Sonnet 5.5 v2.1.284, Opus 5.5 v2.1.280, Haiku 5.5 v2.1.293, Fable 5.1 v2.1.257.

## Como definir o modelo (ordem de prioridade)
1. Na sessão: `/model <alias|nome>` ou `/model` (seletor: Enter troca e salva como padrão; `s` só a sessão)
2. Na inicialização: `claude --model <alias|nome>`
3. Ambiente: `ANTHROPIC_MODEL`
4. Campo `model` no settings
5. Padrão para novas sessões: `ANTHROPIC_DEFAULT_MODEL` (v2.1.236+)
Subagentes que herdam o modelo seguem o da sessão quando iniciam; defina `model` na definição do subagente para mantê-lo em outro. Configurações de projeto e gerenciadas têm precedência sobre o seu `/model`. Erro de digitação só aparece na primeira requisição.

## Fable
Fable 5.1 é o mais novo e capaz; Fable 5 também por ID (`claude-fable-5`). Nenhum é padrão em plano algum. Pode cobrar em créditos de uso (seletor mostra "Requires usage credits"; sessões interativas pedem consentimento; execuções `-p` cobram sem perguntar). Requisições sinalizadas por classificadores de segurança (sobretudo cibersegurança e biologia) caem automaticamente em outro modelo.

## Effort
| Modelo | Níveis |
|---|---|
| Fable 5.1, Fable 5, Opus 5.5, Sonnet 5.5, Haiku 5.5, Opus 5, Sonnet 5, Opus 4.8, Opus 4.7 | low, medium, high, xhigh, max |
| Opus 4.6, Sonnet 4.6 | low, medium, high, max |

Ordem de resolução: (1) `CLAUDE_CODE_EFFORT_LEVEL`, `--effort` ou `/effort`; (2) settings salvos (`modelSettings` por modelo ou `effortLevel`); (3) padrão do modelo: high na maioria; Opus 5.5, Sonnet 5.5 e Haiku 5.5 usam medium; Opus 4.7 usa xhigh. `/effort auto` limpa. `max` vale só para a sessão salvo via variável. Frontmatter de skill e subagente pode definir `effort`. Administradores podem limitar (`maxEffortLevel`).
Ultracode é uma configuração separada (workflows dinâmicos): `/effort ultracode`. `ultrathink` no prompt pede raciocínio mais profundo só naquele turno.

## opusplan
Modo plano usa `opus`; execução usa `sonnet`. Ambos usam 1M se os modelos já usam por padrão; `opusplan[1m]` pede 1M nos dois. Se `availableModels` exclui o Opus mais novo mas permite um anterior, o plano usa o mais novo permitido (na API e Claude Platform on AWS).

## Variáveis de ambiente
`ANTHROPIC_MODEL`, `ANTHROPIC_DEFAULT_MODEL`, `ANTHROPIC_DEFAULT_OPUS_MODEL`/`_SONNET_`/`_HAIKU_`/`_FABLE_MODEL`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_SUBAGENT_MODEL`, `CLAUDE_CODE_AUTO_MODE_MODEL`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (100K a 1M), `CLAUDE_CODE_DISABLE_1M_CONTEXT=1`, `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING`, `MAX_THINKING_TOKENS` (0 desliga onde permitido).

## Thinking
Alternar com Option+T (Mac) ou Alt+T (Windows/Linux); padrão em `/config` (`alwaysThinkingEnabled`). Não dá para desligar em Opus 5.5, Sonnet 5.5, Haiku 5.5 nem Fable. Sessões interativas na API recebem thinking redigido; `showThinkingSummaries: true` mostra resumos. Tokens de thinking são cobrados mesmo recolhidos.

## Contexto de 1M
Fable 5.1, Fable 5, Sonnet 5+, Haiku 5.5 e Opus 4.7+ usam 1M por padrão. Opus 4.6 e Sonnet 4.6 só via `[1m]` (Opus 4.6 [1m] incluso em Max, Team e Enterprise, créditos de uso no Pro; Sonnet 4.6 [1m] exige créditos em todos os planos). Na API, 1M sem prêmio de contexto longo, exceto Haiku 5.5 acima de 100K tokens.

## Auto-compactação
`/autocompact <tamanho>` (salva em `modelSettings`), `/autocompact auto`, `autoCompactWindow` no settings, `--autocompact` numa execução, `CLAUDE_CODE_AUTO_COMPACT_WINDOW` sobrepõe tudo. Haiku 5.5 compacta por volta de 967K tokens por padrão.

## Ressalvas
`default` depende de conta e provedor. `availableModels` e `enforceAvailableModels` podem bloquear ou substituir modelos. Fallback automático é por requisição e por categoria; requisições de biologia em Sonnet 5.5 e Opus 5 terminam em recusa por não terem fallback. Cadeias de fallback (`fallbackModel`, `--fallback-model`) valem só para o turno atual. Preços no seletor são rótulos; quem cobra é o provedor.
