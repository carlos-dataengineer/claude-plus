---
name: eficiencia-plus
description: "Claude+: no Chat e no Cowork, método Sonnet executa, Opus aconselha, Haiku nos subagentes; no Claude Code, Opus fixo com recomendação de modelo por dificuldade. Use ao escolher modelo, configurar advisor ou subagentes, controlar custo, contexto e cache."
license: MIT
metadata:
  version: 2.0.0
---

# Claude+ — uso eficiente do Claude (base: documentação oficial da Anthropic)

Fontes (consultadas em 30/11/2026; versões e aliases mudam, então reconfira antes de afirmar números de versão):
- Blog: https://claude.com/blog/the-advisor-strategy
- Advisor no Claude Code: https://code.claude.com/docs/en/advisor
- Subagentes: https://code.claude.com/docs/en/sub-agents
- Modelos e effort: https://code.claude.com/docs/en/model-config
- Custos: https://code.claude.com/docs/en/costs
- Prompt cache: https://code.claude.com/docs/en/prompt-caching
- API do advisor: https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool

Idioma: responda em português, linguagem simples, com exemplo prático concreto. Não invente: se algo não está nesta skill, confira a doc oficial.

## 0. Onde cada regra vale (leia primeiro)

Descubra o ambiente antes de aplicar qualquer coisa desta skill.

### Claude Code: Opus fixo, sem os padrões desta skill
- O modelo é o da sessão (Opus, fixado em `settings.json`). Não use advisor, não troque de modelo por conta própria e não fixe modelo em subagentes (eles herdam).
- No início de cada tarefa nova, mande UMA mensagem curta recomendando o modelo pela dificuldade e dê a escolha ao usuário:
  - Simples → Haiku (pergunta direta, busca, leitura, resumo, formatar, um comando).
  - Média → Sonnet (ajuste delimitado, bug com causa clara, testes, documentação, SQL padrão, refatoração local).
  - Complexa → Opus (arquitetura, prós e contras, bug sem causa clara, muitos arquivos, segurança, produção, migração, plano, revisão crítica).
  - Ambiguidade, risco, ação difícil de desfazer e muitos passos sobem o nível.
- Escolha Opus → segue na conversa. Sonnet ou Haiku em tarefa autocontida → execute num subagente com esse modelo, passando todo o contexto. Tarefa que depende da conversa → indique `/model <modelo>` (a troca recalcula o cache naquele turno).
- Não pergunte em continuação da mesma tarefa, resposta curta, modelo já dito pelo usuário ou tarefa automática.
- As seções 1 a 12 servem só de referência no Claude Code (por exemplo, para explicar custo e cache), não como regra.

### Chat (claude.ai) e Cowork: método desta skill
Estrutura fixa: Sonnet executa, Opus aconselha, Haiku nos subagentes. Aqui o advisor não existe e o Claude não troca de modelo sozinho, então o método é guiado:
- Rotina em Sonnet. Se a conversa estiver em outro modelo, recomende trocar no seletor.
- Momentos do Opus: antes de se comprometer com uma abordagem, ao travar em erro recorrente, ao mudar de abordagem e antes de concluir. Nesses pontos, diga em uma linha: "Este é um ponto para o Opus: troque o modelo no seletor (ou abra uma conversa em Opus com este resumo)" e entregue o resumo pronto para colar.
- Leitura, buscas e testes longos: no Cowork, delegue a subagentes e peça só o resumo, no modelo mais leve que o ambiente permitir. No Chat, que não tem subagentes, peça ao usuário o trecho relevante em vez de material inteiro.
- Higiene de contexto e o checklist de tokens (seção 9): nova conversa para assunto novo, resumos em pausas naturais, prompts específicos.
- Dê peso sério ao conselho do Opus; se a evidência real contradisser, adapte e avise o conflito.

## 1. A ideia central em uma frase
O modelo barato dirige o trabalho de ponta a ponta; o modelo forte só é chamado nos momentos que decidem o resultado (plano, trava, revisão final); tarefas de ler e buscar vão para modelo pequeno em subagentes, para não encher o contexto principal. Resultado documentado: qualidade perto do Opus com custo perto do Sonnet.

Números da Anthropic (benchmarks, dependem da tarefa, valide no seu caso):
- Sonnet + conselheiro Opus: +2,7 pontos no SWE-bench Multilingual e 11,9% menos custo por tarefa que Sonnet sozinho; também melhorou BrowseComp e Terminal-Bench 2.0 gastando menos.
- Haiku + conselheiro Opus: 41,2% no BrowseComp contra 19,7% do Haiku sozinho; fica 29% abaixo do Sonnet sozinho em nota, mas custa 85% menos por tarefa.
- Cliente Eve Legal (extração de documentos): Haiku 4.5 consultando Opus 4.6 igualou qualidade de modelo de fronteira com custo 5x menor.

## 2. As 3 camadas (o modelo mental)

| Camada | Modelo | Faz | Não faz |
|---|---|---|---|
| Executor (principal) | Sonnet | Escreve, roda código, itera com as ferramentas | Não gasta Opus em passos rotineiros |
| Conselheiro (advisor) | Opus | Lê a conversa inteira e devolve plano, correção ou sinal de parar | Não chama ferramentas nem escreve para o usuário |
| Subagentes de leitura | Haiku (ou o que você definir) | Buscar arquivos, ler páginas, rodar testes e devolver só o resumo | Não recebem o histórico da conversa |

Diferença importante: no padrão do conselheiro o modelo pequeno dirige e escala; não existe orquestrador grande dividindo trabalho. O advisor vê tudo (system prompt, ferramentas, turnos, resultados) e quem decide QUANDO chamar é o executor.

## 3. Como ativar (Claude Code)

Advisor (precisa de v2.1.260+ para funcionar fora do terminal interativo):
- Na sessão: `/advisor opus` (salva como padrão). Sem argumento abre seletor ou mostra o atual. `/advisor off` desliga.
- Fixo: `"advisorModel": "opus"` no settings.
- Só uma sessão: `claude --advisor opus` (não aparece no --help; se o pareamento for inválido, o Claude Code sai com erro).
- Desligar tudo: variável `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`.
- Aceita aliases `fable`, `opus`, `sonnet` ou ID completo (ex.: `claude-opus-5-5`).

Planejamento com troca automática: `/model opusplan` (Opus no modo plano, Sonnet na execução). Variante `opusplan[1m]` pede janela de 1M nos dois.

Troca manual de modelo: `/model sonnet`, `claude --model sonnet`, `ANTHROPIC_MODEL`, campo `model` no settings. No seletor, Enter salva como padrão e `s` vale só para a sessão.

Regras de pareamento do advisor (o conselheiro precisa ter ranking igual ou maior que o principal):
- Principal Sonnet 5.5: aceita Fable, Opus 5 ou superior, Sonnet 5.5.
- Principal Sonnet 5: Fable, Opus 4.7+, Sonnet 5+.
- Principal Sonnet 4.6 ou Haiku 4.5: Fable, Opus, Sonnet.
- Principal Opus 5/5.5: Fable, Opus 5+.
- Haiku PODE chamar advisor, mas NÃO pode ser advisor.
- Advisor menor que o principal é simplesmente não anexado (sem erro, só aviso). Se a API recusar o par, o Claude Code reenvia sem advisor em silêncio.
- Subagentes herdam o advisor e a mesma checagem de par contra o modelo deles.

Requisitos e limites: só API da Anthropic ou assinatura (não existe no Bedrock, Google Cloud Agent Platform nem Microsoft Foundry; via gateway depende de ele repassar a requisição intacta). Depende de feature flag, então `DISABLE_TELEMETRY` e similares deixam o advisor desligado. É experimental. Fable como advisor pode cobrar em créditos de uso e exige consentimento único via `/model fable`.

Pares recomendados:
- Sonnet + Opus: padrão para quase tudo (rotina no Sonnet, escala o difícil).
- Haiku + Opus: custo mínimo com bom planejamento; custa mais que Haiku sozinho, menos que Sonnet.
- Opus + Opus: segundo Opus revisa o primeiro (alto risco, onde checagem independente vale mais que custo).
- Sonnet + Sonnet: segunda opinião barata para pegar descuidos de rotina.
- Sonnet + Fable: orientação máxima nos pontos de decisão, exige acesso Fable.

## 4. Quando consultar o advisor (a parte que mais rende)

Bom encaixe: tarefas longas e de vários passos onde a maioria dos turnos é rotina mas a qualidade do plano decide (refatoração grande, bug que se repete, trabalho que você quer conferido antes de dar por pronto). Mau encaixe: pergunta de um turno, tarefa curta onde a próxima ação é ditada pela saída da ferramenta, ou trabalho em que todo turno exige o modelo mais forte (nesse caso troque o modelo principal).

Momentos certos (documentado):
1. Cedo, depois de poucas leituras exploratórias e ANTES do trabalho substancial (escrever, fechar uma interpretação, construir sobre uma suposição). Orientar-se (achar arquivos) não conta como trabalho substancial. A maior parte do valor está na primeira chamada.
2. Quando travar: erro recorrente, sem convergência, resultado que não encaixa.
3. Quando for mudar de abordagem.
4. ANTES de declarar concluído, e só depois de tornar a entrega durável (salvar o arquivo, commitar), porque a chamada demora.
5. Se houver ferramenta de planejamento (lista de tarefas), consulte antes de usá-la.
Em tarefa com mais de poucos passos: pelo menos uma chamada antes de se comprometer e uma antes de terminar.

No Claude Code não há configuração para limitar ou forçar o número de chamadas. Para mais ou menos consultas, diga no prompt, como com qualquer ferramenta. Exemplo: `consulte o advisor antes de começar a migração e antes de dizer que terminou`.

Como tratar o conselho (regra oficial, em substância): dê peso sério ao conselho. Se um passo recomendado falha na prática, ou a evidência primária (conteúdo do arquivo, saída real) contradiz uma afirmação específica, adapte e avise o conflito em vez de seguir cegamente. Um teste que passa não prova que o conselho estava errado; talvez o teste não cheque o que o conselho checa. Se os dados recuperados apontam para um lado e o advisor para outro, não troque em silêncio: faça mais uma chamada pedindo qual restrição desempata (custa menos que seguir o ramo errado).

Variações por executor:
- Haiku executor: aplica a regra de forma conservadora. Variante mais rígida deu cerca de +7,5 pontos em benchmark de código: além do acima, chamar o advisor para perguntas de design, arquitetura e risco mesmo sem tocar arquivo, e exigir uma chamada antes da PRIMEIRA escrita ou comando que muda estado (ls, cat, grep, find não contam). Em tarefa de navegar e ler custou cerca de 4 pontos, então use só em carga de código e mantenha a regra padrão em trabalho misto. Se um Haiku não chamou o advisor no primeiro turno, lembrar com uma mensagem separada subiu cerca de 7 pontos no Haiku 4.5; no Sonnet não mudou e no Opus piorou um pouco (não use). Pule o lembrete se o prompt já manda chamar com parcimônia.
- Opus executor: costuma chamar no ritmo certo. Só adicione checkpoint se observar que ele pulou consultas úteis.

Encurtar a resposta do advisor (é o maior fator de custo): peça direto ao advisor numa linha da mensagem do usuário, que foi o posicionamento mais eficaz:
`(Advisor: please keep your guidance under 80 words. I need a focused starting point, not a comprehensive plan.)`
É limite suave; peça ~80% do teto real. A frequência de consultas pode subir, mas o custo total cai porque cada uma fica curta.

## 5. Subagentes (o terceiro degrau)

Quando usar: a tarefa produz saída longa que você não vai reusar (logs, resultados de busca, conteúdo de arquivos, saída de testes), é autocontida e pode devolver um resumo, ou você quer restringir ferramentas. Quando NÃO usar: precisa de vai e vem frequente, as fases dividem muito contexto (planejar, implementar, testar), mudança rápida e pontual, ou latência importa (subagente comum começa do zero e leva tempo juntando contexto).

Padrões: isolar operação de alto volume (`use um subagente para rodar a suíte de testes e relatar só os que falharam`); pesquisa em paralelo de módulos independentes; encadeamento (revisor acha, otimizador corrige). Bifurcação (`/subtask`, fork): herda a conversa inteira, divide o cache do principal e por isso custa menos que subagente novo quando precisa do mesmo contexto.

IMPORTANTE sobre Haiku: segundo a doc atual, o Explore usa o modelo da conversa principal (se o principal for Fable, usa o Opus). Plan herda o principal. general-purpose herda o principal (ou `CLAUDE_CODE_SUBAGENT_MODEL`). Só claude-code-guide roda em Haiku e statusline-setup em Sonnet. Ou seja: subagentes NÃO rodam em Haiku por padrão. Para fazê-los rodar em Haiku você precisa configurar. Guias de terceiros que dizem que o Explore já é Haiku estão desatualizados.

Como pôr Haiku nos subagentes simples:
1. Subagente próprio, `.claude/agents/explorador.md` (projeto) ou `~/.claude/agents/` (todos os projetos):
```
---
name: explorador
description: Busca e lê arquivos e documentação e devolve só um resumo curto. Use proativamente para localizar código, ler logs e páginas.
tools: Read, Grep, Glob, Bash
model: haiku
---
Você é um explorador. Localize o que foi pedido, leia o mínimo necessário e responda com resumo curto, caminhos e trechos essenciais. Não edite nada.
```
   Um subagente chamado `Explore` no projeto ou usuário substitui o embutido e pode ter `model: haiku`.
2. Padrão global: `CLAUDE_CODE_SUBAGENT_MODEL=haiku`. Isso é só padrão. Para sobrepor definições e escolha por chamada, adicione `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+): `{"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}}`. Cuidado: forçado ignora o `model` de todas as definições, então um revisor que deveria ser Sonnet também cai para Haiku. Só com FORCE ligado e sem a primeira variável, subagentes usam o principal (exceto Explore).

Ordem de resolução do modelo do subagente: (1) parâmetro `model` passado na chamada, (2) `model` do frontmatter (`inherit` = principal), (3) `CLAUDE_CODE_SUBAGENT_MODEL`, (4) modelo da conversa principal. Modelos bloqueados por `availableModels` são substituídos. Confira o modelo real com `/tasks`.

Mapa de modelo por tipo de subagente (regra prática desta skill, derivada das orientações oficiais de usar modelo menor para tarefa simples):
- Ler, buscar, listar, resumir arquivos e páginas: haiku.
- Rodar testes e reportar falhas, filtrar logs: haiku.
- Revisão de código, depuração, análise de dados com SQL: sonnet (o exemplo oficial do cientista de dados usa `model: sonnet`).
- Decisão difícil: não delegue a subagente, use o advisor.

Frontmatter (só `name` e `description` são obrigatórios; campos errados são ignorados em silêncio): `tools` (allowlist), `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills` (pré-carrega), `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `effort`, `isolation: worktree`, `autoCompactWindow` (inteiro 100000 a 1000000, não escreva `200k`), `experimental.cacheTtl`. Subagentes de plugin ignoram `hooks`, `mcpServers` e `permissionMode`.

Contexto do subagente: começa limpo. Recebe só o prompt dele, a mensagem de delegação, CLAUDE.md (menos Explore, Plan e `omitClaudeMd`) e skills pré-carregadas. Não recebe histórico, arquivos já lidos nem regras da conversa: repita a regra importante na mensagem de delegação (ex.: `ignore a pasta vendor/`).

Boas práticas oficiais: subagente focado em UMA tarefa; descrição que o distingue dos outros (o conjunto das descrições tem orçamento de 15.000 tokens); dar só as ferramentas necessárias; versionar subagentes do projeto.

Limites: aninhamento até 3 níveis (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`), 20 simultâneos (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`). Subagentes consomem tokens próprios e contam no mesmo limite de uso. Times de agentes (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`, desligado por padrão) gastam cerca de 7x mais tokens em modo plano; use Sonnet nos colegas, times pequenos, prompts de criação curtos e encerre quem terminou.

## 6. Qual ferramenta usar quando

| Abordagem | Quando o modelo forte roda | Como começa |
|---|---|---|
| Advisor | Em pontos de decisão no meio da tarefa | O Claude chama quando precisa |
| opusplan | Durante o modo plano, depois troca para Sonnet | Você entra no modo plano |
| Subagente com `model` | A subtarefa delegada inteira | Claude delega ou você invoca |
| `/model` | Da próxima requisição em diante | Você troca |

Regra de bolso: tarefa longa com plano crítico e rotina no meio: advisor. Projeto novo onde o plano é a fase pesada e a execução é mecânica: opusplan. Trabalho barulhento e isolável: subagente. Tarefa em que todo turno precisa do forte: `/model opus`.

## 7. Modelo, effort e thinking

- Sonnet para o dia a dia; Opus reservado para decisão de arquitetura e raciocínio em várias etapas. Uso inesperadamente alto costuma ser sessão longa nunca limpa ou Opus deixado como padrão.
- Aliases: `sonnet`, `opus`, `haiku`, `fable`, `best`, `opusplan`, variantes `[1m]`. Aliases mudam de versão com o tempo; para fixar, use ID completo (ex.: `claude-opus-5-5`) ou `ANTHROPIC_DEFAULT_*_MODEL`. Erro de digitação no nome só aparece na primeira requisição.
- Effort: `/effort` (low, medium, high, xhigh, max conforme o modelo). Padrão do Sonnet 5.5, Opus 5.5 e Haiku 5.5 é medium. Na API, Sonnet em effort médio + advisor Opus iguala Sonnet em effort padrão com menor custo; para inteligência máxima mantenha o padrão. Thinking gera tokens de saída cobrados; em tarefa simples baixe o effort. Em Opus 5.5, Sonnet 5.5, Haiku 5.5 e Fable o thinking não desliga. `MAX_THINKING_TOKENS` só vale em modelos de orçamento fixo; os adaptativos ignoram. `ultrathink` no prompt pede raciocínio mais fundo só naquele turno.
- Janela de 1M: Sonnet 5+, Haiku 5.5, Opus 4.7+ e Fable já usam por padrão. Auto-compactação ajustável com `/autocompact`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW` ou `autoCompactWindow`.

## 8. Cache de prompt (o que NÃO fazer no meio da tarefa)

O cache casa pelo início exato da requisição. Cada modelo tem o seu cache. Consequências:
- Trocar de modelo com `/model` recomputa tudo na próxima requisição (turno mais lento e caro). Escolha modelo e effort no começo da sessão. Com cache quente o Claude Code pede confirmação.
- `opusplan` troca de modelo a cada entrada e saída do modo plano, então cada alternância reinicia o cache. Skill ou comando com `model` diferente também é troca de modelo naquele turno. Fallback automático de modelo também.
- Ligar ou desligar `/advisor` NÃO invalida o cache do principal (a definição fica depois do ponto de cache). Mas a leitura do advisor sobre a conversa não é cacheada: cada chamada reprocessa tudo.
- Mudar effort mantém o cache em Opus 5.5, Sonnet 5.5, Haiku 5.5 e Fable 5.1 (API ou assinatura); nos outros invalida.
- Invalidam: conectar ou remover servidor MCP sem tool search, negar uma ferramenta inteira sem tool search, ligar fast mode (uma vez), `/compact`, acumular muitas imagens, atualizar o Claude Code. Não invalidam: editar arquivos, editar CLAUDE.md (também não aplica até `/clear`, `/compact` ou reinício), mudar modo de permissão, mudar estilo de saída, invocar skills, `/recap`, `/rewind`, criar subagente.
- Prefira `/rewind` a `/compact` para abandonar um caminho: rebobinar volta a um prefixo que já está em cache.
- Faça `/compact` em pausas naturais entre tarefas, não no meio. Compactar depois de pausa longa custa caro (cache expirado).
- TTL: 5 minutos por padrão; 1 hora na assinatura dentro do plano. Ajustes: `promptCacheTtl`, `CLAUDE_CODE_PROMPT_CACHE_TTL`, `subagentPromptCacheTtl`, `experimental.cacheTtl` no subagente. Hora longa custa mais na escrita do cache, só compensa com pausas. Subagentes têm cache próprio e TTL de 5 minutos por padrão.
- Cache fica restrito à máquina e ao diretório. Sessões paralelas no mesmo diretório se beneficiam.
- Diagnóstico: `/usage` mostra a linha `Prompt cache (main)` com taxa de acerto, misses e causa provável. Alta criação de cache turno após turno significa que algo muda no prefixo.

## 9. Reduzir tokens (checklist oficial)

1. `/clear` entre tarefas não relacionadas (use `/rename` antes e `/resume` para voltar). O custo da sessão zera.
2. `/compact Foque em ...` com instruções, ou seção `# Compact instructions` no CLAUDE.md.
3. Escolher o modelo certo (seção 7) e `model: haiku` em subagente simples.
4. MCP: `/context` mostra o que ocupa espaço; `/mcp` desabilita o que não usa; prefira CLIs (`gh`, `aws`, `gcloud`, `sentry-cli`) porque não adicionam listagem por ferramenta; definições de MCP já são adiadas por padrão (tool search).
5. Plugins de inteligência de código em linguagens tipadas: navegação por símbolo evita ler vários arquivos e reporta erros de tipo após edições.
6. Hooks que pré-processam: em vez de o Claude ler um log de 10.000 linhas, um hook de PreToolUse filtra só `ERROR` ou falhas de teste (de dezenas de milhares de tokens para centenas).
7. Mover instruções específicas de fluxo do CLAUDE.md para skills (carregam sob demanda). CLAUDE.md com menos de 200 linhas, só o essencial.
8. Ajustar thinking e effort conforme a dificuldade.
9. Delegar operações verbosas a subagentes (só o resumo volta).
10. Prompts específicos: `adicione validação de entrada na função de login em auth.ts` em vez de `melhore o código`.
11. Modo plano (Shift+Tab) antes de implementar tarefa complexa; corrigir o rumo cedo (Esc, `/rewind` ou Esc duas vezes); dar alvos de verificação (testes, saída esperada, screenshots); testar incrementalmente.
12. Sessão longa gasta mais do que parece: o histórico inteiro é reenviado a cada requisição; cache miss depois de pausa maior que o TTL; tarefas agendadas, mensagens entre sessões, check-ins de goal, subagentes e colegas de time consomem mesmo com a sessão parada.

Monitoramento: `/usage` (sessão, uso por modelo, atribuição por skill, subagente, plugin e MCP, e recomendações; pressione `f` para aplicar as que o Claude Code consegue), `/insights` (relatório HTML de como você trabalha, até 200 sessões), linha de status com contexto. Custo exibido é estimativa em preço de tabela. Referência da Anthropic: média de cerca de US$13 por desenvolvedor por dia ativo, US$150 a 250 por mês, e 90% dos usuários abaixo de US$30 por dia.

## 10. Uso direto da API (advisor tool)

- Beta: header `anthropic-beta: advisor-tool-2026-03-01`; ferramenta `{"type": "advisor_20260301", "name": "advisor", "model": "<advisor>"}` junto das suas outras ferramentas, na mesma chamada `/v1/messages` (sem viagens extras).
- Parâmetros: `max_uses` (por turno; excedeu devolve `max_uses_exceeded` e o executor segue sem conselho), `max_tokens` (mínimo 1024, por chamada; ponto de partida recomendado 2048: a saída média do advisor caiu de cerca de 4.200 a 5.900 para 630 a 840 tokens com ~0% de truncamento; com 1024, ~370 a 480 com ~10% de truncamento), `caching` (`{"type": "ephemeral", "ttl": "5m"|"1h"}`; só compensa a partir de cerca de 3 chamadas por conversa; defina uma vez, pois alterar conta como edição de `tools`).
- Custo: tokens do advisor cobrados na tarifa do advisor, reportados em `usage.iterations[]` (tipo `advisor_message`); o `usage` de topo é só do executor. Conselho típico: 400 a 700 tokens de texto (1.400 a 1.800 com thinking).
- Resposta: `server_tool_use` (input sempre vazio) seguido de `advisor_tool_result`. Advisors novos (Opus 5/5.5, Sonnet 5.5, Haiku 5.5, Fable 5.x) devolvem conteúdo criptografado (`advisor_redacted_result`); para ler o texto use um advisor que devolve texto simples como `claude-opus-4-8`. Devolva os blocos intactos nos turnos seguintes. Erros do advisor não derrubam a requisição (`overloaded`, `too_many_requests`, `prompt_too_long`, `execution_time_exceeded`, `model_not_found`, `unavailable`).
- Não faz streaming do advisor (pausa com pings de ~30 s). `pause_turn`: reenvie a mensagem do assistente igual, com a mesma ferramenta e header.
- Limite global de chamadas: não existe; conte no cliente e remova a ferramenta no teto. Remover ou alterar a ferramenta invalida blocos de thinking no histórico (pode dar 400; solução: `thinking.block_binding.prefix_mismatch_behavior: "drop_block"` com o header `thinking-binding-controls-2026-08-01`).
- `clear_thinking` com `keep` diferente de `"all"` desloca a transcrição e causa cache miss; `clear_tool_uses` não é totalmente compatível.
- Validade do par: advisor Sonnet 4.6 ou mais novo e pelo menos tão capaz quanto o executor; par inválido devolve 400 nomeando a combinação. Executores Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.x só pareiam com advisors de resultado criptografado, e rejeitam `tool_choice` do tipo `tool` ou `any` (use o lembrete no prompt).
- Prompt de sistema sugerido para código: coloque no início do prompt do executor a regra de timing e a regra de como tratar o conselho (seção 4). Rode sua suíte de avaliação em três configurações: Sonnet sozinho, Sonnet + advisor Opus e Opus sozinho.
- Disponível na API Claude, Claude Platform na AWS e Claude Models no Google Cloud (gerenciado pela Anthropic). Elegível a retenção zero de dados; não elegível a HIPAA. Priority Tier vale por modelo (o advisor só roda em Priority Tier se sua organização tiver compromisso nele também). Em Managed Agents o advisor é configurado no bloco `multiagent` (sem `max_uses`, `max_tokens` ou `caching`).

## 11. Protocolo ao ser invocada

Quando o usuário pedir ajuda para usar Claude com eficiência, configurar modelos, advisor, subagentes ou reduzir custo (no Claude Code, siga a seção 0; as receitas abaixo servem para Chat, Cowork e para quem pedir explicitamente):
1. Descubra o cenário em uma pergunta objetiva se for necessário: onde roda (Claude Code, Cowork, API, Agent SDK, Bedrock/Foundry), plano (assinatura ou API), principal dor (custo, limite de uso, qualidade, lentidão).
2. Cheque restrições antes de recomendar: advisor indisponível em Bedrock, Google Cloud Agent Platform e Foundry; pareamento de modelos; versão mínima do Claude Code; `availableModels` da organização; flag bloqueada por `DISABLE_TELEMETRY`.
3. Entregue a receita mínima na ordem de maior retorno: (a) Sonnet como principal; (b) `/advisor opus` com o hábito dos momentos certos; (c) subagentes de leitura com `model: haiku`; (d) higiene de contexto (`/clear`, `/compact` em pausas, hooks, MCP enxuto, CLAUDE.md curto); (e) effort adequado.
4. Gere os arquivos prontos (subagentes `.md`, trecho de settings.json com `advisorModel` e `env`, e o `CLAUDE.md` com a regra padrão da seção 0) em vez de só descrever.
5. Explique em linguagem simples com um exemplo concreto e diga o que medir: `/usage` antes e depois, taxa de cache, quanto do gasto é de subagente.
6. Avise que benchmarks são dependentes da tarefa e que a recomendação oficial é validar na própria carga.

## 12. Armadilhas e limites (resumo)

- Não existe controle de quantas vezes o advisor é chamado no Claude Code; só o prompt.
- Advisor menor que o principal é descartado sem erro.
- Pareamento recusado pela API vira sessão sem advisor, silenciosamente.
- Trocar de modelo, de effort (em modelos antigos) ou alternar `opusplan` no meio da tarefa custa um turno sem cache.
- Forçar Haiku em todos os subagentes derruba também os que precisam de Sonnet.
- Subagente não vê a conversa: o que importa precisa ir na mensagem de delegação.
- Resultados de subagentes voltam ao contexto principal e muitos resultados detalhados podem encher a janela.
- Prompt vago gera varredura ampla e gasto.
- A doc muda rápido (aliases, versões, pares aceitos); reconfira a página oficial antes de citar versão específica.