# Prompt caching no Claude Code
Fonte: https://code.claude.com/docs/en/prompt-caching

O cache evita reprocessar o histórico a cada turno e cobra a releitura na tarifa de cache. O Claude Code cuida disso sozinho, mas algumas ações invalidam o cache e tornam o turno seguinte mais lento e caro.

## Como o cache é organizado
O cache casa pelo prefixo exato da requisição. Mudança em qualquer ponto recomputa tudo depois. Ordem das camadas: (1) prompt de sistema e definições de ferramentas; (2) contexto do projeto (CLAUDE.md, memória automática, regras sem escopo), que só muda em sessão nova, `/clear` ou `/compact`; (3) a conversa, que muda a cada turno. Modo plano e carregamento de skills entram como mensagens de conversa e não quebram o prefixo. Cada modelo tem seu cache; cada nível de effort tem o seu na maioria dos modelos.

Dica oficial: escolha modelo e effort no começo da sessão e deixe `/compact` para pausas naturais entre tarefas.

## Ações que invalidam o cache
- Trocar de modelo com `/model` (recomputa tudo). Se o cache está quente, o Claude Code pede confirmação (um hook `PreModelSwitch` também pode exigir ou pular). `opusplan` troca de modelo a cada entrada e saída do modo plano. Fallback automático de modelo também. Skill ou comando com `model` diferente é troca naquele turno.
- Mudar effort (na maioria dos modelos). Em Opus 5.5, Sonnet 5.5, Haiku 5.5 e Fable 5.1 com API key ou assinatura, o cache é mantido (não vale em Bedrock, Google Cloud Agent Platform, gateway Claude apps, com `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` ou HIPAA).
- Ligar fast mode (uma vez por conversa; depois desligar e religar mantém o cache).
- Conectar ou remover servidor MCP quando as ferramentas são carregadas de início (sem tool search). Com tool search (padrão), a lista da primeira requisição é mantida. A ferramenta advisor é exceção: sua definição fica depois do ponto de cache.
- Habilitar ou desabilitar plugin com servidores MCP. Skills, comandos, agentes, hooks, monitores e temas de plugin nunca invalidam.
- Negar uma ferramenta inteira (regra deny com nome simples) quando tool search está desligado.
- Compactar: substitui o histórico por um resumo. Com cache quente custa uma fração do que o contexto sugere; após pausa longa reprocessa tudo como entrada sem cache (por isso `/compact` custa mais ao retomar sessão antiga).
- Acumular muitas imagens (remoção em lote das mais antigas causa um turno lento por lote).
- Atualizar o Claude Code (aplica no próximo início).

## Ações que mantêm o cache
Editar arquivos do repositório (entra como `<system-reminder>`), editar CLAUDE.md no meio da sessão (também não aplica até `/clear`, `/compact` ou reinício), mudar modo de permissão, mudar estilo de saída, invocar skills e comandos, `/recap`, `/rewind`, criar subagente. Prefira `/rewind` a `/compact` para abandonar um caminho: rebobinar volta a um prefixo já em cache.

## Retomar sessão
Reenvia a conversa inteira; lê do cache o que está inalterado e dentro do TTL. Por padrão a conversa retomada mantém o prompt de sistema original.

## Tempo de vida (TTL)
Dois valores: 5 minutos e 1 hora (escrita mais cara). Padrão: 1 hora só em assinatura dentro do uso incluído (conversa principal e alguns auxiliares); 5 minutos em créditos de uso, API key e nuvem. Demais requisições (subagentes, workflows, compactação, colegas, forks) usam 5 minutos. Controles: `promptCacheTtl` / `CLAUDE_CODE_PROMPT_CACHE_TTL` (principal), `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`, `experimental.cacheTtl` no subagente, `ENABLE_PROMPT_CACHING_1H=1`, `FORCE_PROMPT_CACHING_5M=1` (todos v2.1.242+; subagente v2.1.248+). Compactação ociosa pode ocorrer antes do cache expirar (`idleCompaction: false` desliga, v2.1.290+).

## Escopo
Na prática o cache vale para uma máquina e um diretório. Sessões paralelas no mesmo diretório compartilham; sequenciais só se o snapshot de git coincidir. Organizações são isoladas na API.

## Subagentes e cache
Subagente comum não lê o cache do pai (prefixo diferente) e aquece o seu próprio. Fork herda prompt, ferramentas e histórico idênticos, então lê o cache do pai. Subagentes retomados e fan-outs de workflow também podem reaproveitar prefixo.

## Verificar desempenho
Campos `cache_creation_input_tokens` e `cache_read_input_tokens` por resposta; razão leitura/criação alta indica cache funcionando. `/usage` mostra a linha `Prompt cache (main)` com a causa provável do último miss (v2.1.260+). Script de status line pode ler `prompt_cache`.

## Desabilitar (só para depurar)
`DISABLE_PROMPT_CACHING` (todos) ou por modelo: `_HAIKU`, `_SONNET`, `_OPUS`, `_FABLE`. Para uso normal, deixe ligado.
