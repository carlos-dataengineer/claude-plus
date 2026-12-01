# Advisor tool na API Claude (beta)
Fonte: https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool

Permite que um modelo executor mais rápido e barato consulte um modelo advisor de maior inteligência no meio da geração. O advisor lê a conversa inteira e devolve um plano ou correção; o executor continua. A maior parte dos tokens é gerada na tarifa do executor. Requer o header `advisor-tool-2026-03-01`.

## Quando usar
- Sonnet em tarefas complexas: adicione advisor tier Opus (custo parecido ou menor; tier Fable maximiza qualidade).
- Haiku que precisa de mais inteligência: advisor Opus ou Fable (custo maior que Haiku sozinho, menor que trocar o executor).
- Bom encaixe: trabalho agêntico de longo horizonte (agentes de código, uso de computador, pesquisa em várias etapas), onde a maioria dos turnos é mecânica mas o plano importa.
- Mau encaixe: Q&A de um turno, seletores de modelo repassados ao usuário, cargas em que todo turno exige a capacidade total do advisor.
Resultados dependem da tarefa; avalie na sua carga.

## Início rápido
```python
response = client.beta.messages.create(
    model="claude-sonnet-5",
    max_tokens=16000,
    betas=["advisor-tool-2026-03-01"],
    tools=[{"type": "advisor_20260301", "name": "advisor", "model": "claude-opus-5-5"}],
    messages=[{"role": "user", "content": "..."}],
)
```
Com `claude-opus-5-5` como advisor o conselho vem criptografado; para ler o texto use `claude-opus-4-8` (texto simples).

## Fluxo
1. O executor emite `server_tool_use` com `name: "advisor"` e `input` vazio (o executor controla o momento; o servidor fornece o contexto).
2. O servidor roda uma inferência separada no advisor com um prompt de sistema fornecido pela Anthropic; o advisor recebe a transcrição completa (prompt de sistema, ferramentas, turnos, resultados, texto do executor até ali).
3. O conselho volta como `advisor_tool_result`.
4. O executor continua. Tudo numa única requisição `/v1/messages`. O advisor roda sem ferramentas nem gestão de contexto, e seus blocos de thinking são descartados.

## Parâmetros da ferramenta
| Parâmetro | Padrão | Descrição |
|---|---|---|
| `type` | obrigatório | `advisor_20260301` |
| `name` | obrigatório | `advisor` |
| `model` | obrigatório | ID do advisor; cobrado na tarifa dele |
| `max_uses` | ilimitado | Máximo de chamadas por turno; excedeu devolve `max_uses_exceeded` e o executor segue sem conselho. Chamadas anteriores no mesmo turno contam. |
| `max_tokens` | teto do advisor | Limita a saída do advisor (thinking + texto) por chamada; mínimo 1024 |
| `caching` | desligado | `{"type":"ephemeral","ttl":"5m"|"1h"}`; liga o cache do lado do advisor |
Aceita também `cache_control`, `allowed_callers`, `defer_loading`, `strict`.

## Resultados
`advisor_result` (texto, advisors de texto simples) ou `advisor_redacted_result` (criptografado: Opus 5 e 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.x, Mythos 5.x). Executores Fable 5.2, Mythos 5.2, Sonnet 5.5, Fable 5.1, Mythos 5.1, Opus 5.5, Opus 5, Fable 5, Mythos 5 e Haiku 5.5 só pareiam com advisors de resultado criptografado. `stop_reason: "max_tokens"` aparece só quando você define `max_tokens`. Devolva os blocos intactos; se trocar de advisor no meio, ramifique por `content.type`.

Erros (a requisição não falha; o executor segue sem conselho): `max_uses_exceeded`, `too_many_requests`, `overloaded`, `prompt_too_long`, `execution_time_exceeded`, `model_not_found`, `unavailable`. Limites de taxa do advisor compartilham o balde do modelo; limite do executor derruba a requisição com 429.

## Multi-turno
Acrescente o conteúdo completo do assistente (incluindo `advisor_tool_result`) às requisições seguintes. Você pode remover a ferramenta mantendo o histórico (mantenha o header; não faça enquanto uma chamada está pendente). Remover ou alterar `model`, `max_uses`, `max_tokens` ou `caching` edita `tools` e invalida blocos de thinking do histórico (pode gerar 400); solução: `thinking.block_binding.prefix_mismatch_behavior: "drop_block"` com o header `thinking-binding-controls-2026-08-01`. Não há limite global de chamadas: conte no cliente e remova a ferramenta no teto.
`pause_turn`: reenvie a mensagem do assistente sem alterações, com a mesma ferramenta e header. Se o executor também chamou ferramenta sua, a resposta termina em `tool_use` e a chamada pendente do advisor roda no início da requisição seguinte.

## Lembrete para executores que chamam pouco
Se um Haiku não consultou o advisor no primeiro turno, uma mensagem de usuário separada lembrando antes do turno seguinte subiu ~7 pontos no Haiku 4.5; sem efeito mensurável em Sonnet e levemente pior em Opus (não use). Meça o turno da primeira chamada e defina `NUDGE_TURN` depois dele. Pule se o prompt já manda chamar com parcimônia. Forçar com `tool_choice` não combina com extended thinking manual, e executores Fable 5.x, Mythos 5.x, Opus 5.5 e Sonnet 5.5 rejeitam `tool_choice` do tipo `tool` ou `any`.

## Streaming
A inferência do advisor não faz streaming: o stream pausa após o fechamento do `server_tool_use`, emite `ping` a cada ~30 s e entrega o `advisor_tool_result` completo num evento `content_block_start`. `message_delta` traz `usage.iterations`.

## Uso e cobrança
Chamadas do advisor são cobradas na tarifa do advisor e reportadas em `usage.iterations[]` (tipo `advisor_message` com modelo e tokens). O `usage` de topo cobre só o executor. Conselho típico: 400 a 700 tokens de texto, ou 1.400 a 1.800 com thinking. O `max_tokens` de topo não limita o advisor. Tokens do advisor não saem do orçamento de tarefa do executor. Priority Tier vale por modelo.

## Cache
Do lado do executor, `advisor_tool_result` é cacheável como qualquer bloco. Do lado do advisor, `caching` escreve uma entrada de cache em cada chamada; leituras do prefixo estável começam na segunda chamada. Compensa a partir de cerca de 3 chamadas por conversa; para tarefas curtas, deixe desligado. Defina uma vez por conversa (alternar conta como edição de `tools`). `clear_thinking` com `keep` diferente de `"all"` desloca a transcrição do advisor e causa cache miss (custo, não qualidade).

## Combinação com outras ferramentas
Pode dividir o array `tools` com ferramentas de servidor (busca web) e suas ferramentas. Lotes (batch) são suportados. Contagem de tokens devolve só a primeira iteração do executor. `clear_tool_uses` não é totalmente compatível.

## Boas práticas
Código e agentes: a descrição embutida da ferramenta já induz consulta no início de tarefas complexas e em dificuldade. Melhores resultados vêm de duas chamadas: uma cedo (após algumas leituras exploratórias) e, em tarefas difíceis, uma final (depois de escritas de arquivo e saída de testes). Se há ferramenta de planejamento (lista de tarefas), mande consultar o advisor antes de usá-la.

Prompt de sistema sugerido para código (em substância): colocar no início do prompt do executor. Diz que o advisor não recebe parâmetros e vê o histórico inteiro; chamar antes do trabalho substancial (escrever, fechar interpretação, construir sobre suposição), depois de passos de orientação (achar arquivos, que não contam como substancial); antes de declarar concluído, tornando a entrega durável primeiro (salvar arquivo, commitar); ao travar (erros recorrentes, sem convergência, resultados que não encaixam); ao considerar mudar de abordagem. Em tarefas com mais de poucos passos, pelo menos uma chamada antes de se comprometer e outra antes de terminar; em tarefas curtas e reativas, mais chamadas rendem pouco, e a maior parte do valor está na primeira.

Como tratar o conselho (logo após o bloco de timing): dê peso sério; se um passo seguido falha empiricamente ou evidência primária contradiz uma afirmação específica, adapte. Um autoteste que passa não prova que o conselho está errado, só que o teste não checa o que o conselho checa. Se os dados recuperados apontam um lado e o advisor outro, não troque em silêncio: faça mais uma chamada perguntando qual restrição desempata (custa menos que seguir o ramo errado).

Bloco alternativo para Haiku em cargas de código: a variante mais rígida deu cerca de +7,5 pontos em benchmark interno; acrescenta ao timing e ao tratamento do conselho duas regras: chamar para questões de design, arquitetura e risco sem tocar arquivo, e fazer a primeira escrita ou comando que muda estado (`write_file`, `edit_file`, bash que altera estado) precedida de uma chamada (ls, cat, grep, find não contam). Em benchmark de navegação e leitura custou cerca de 4 pontos; use o padrão em cargas mistas.

Executores Opus: costumam chamar no ritmo certo. Se subchamar, um checkpoint (design, arquitetura e risco sem mudança de arquivo, mais a regra da primeira escrita) acrescentou 7 a 10 pontos em tarefas com subchamada, mas chamou demais onde não havia o que planejar; líquido ~neutro em cargas mistas. Adicione só depois de observar Opus pulando consultas úteis.

## Aparar a saída do advisor (maior fator de custo)
Dirija-se ao advisor na mensagem do usuário (posicionamento mais eficaz testado):
`(Advisor: please keep your guidance under 80 words. I need a focused starting point, not a comprehensive plan.)`
É limite suave; peça cerca de 80% do teto real. Aumentou a frequência de consultas, mas o custo total caiu.

## Limitar a saída do advisor
`"max_tokens": 2048` (mínimo 1024; acima do teto do advisor devolve 400). Aplica-se por chamada, e o servidor informa ao advisor o orçamento restante. Ponto de partida recomendado: 2048. Em benchmark difícil de raciocínio, a saída média do advisor caiu de cerca de 4.200 a 5.900 para 630 a 840 tokens com ~0% de truncamento; com 1024, 370 a 480 com ~10% de truncamento; diferenças de acurácia dentro do ruído. Em truncamento, o resultado traz `stop_reason: "max_tokens"` e a API acrescenta `[Advisor output truncated at max_tokens=2048.]` ao conselho. Use `max_tokens` para limite rígido e o prompt para viés suave; pode usar os dois.

## Effort
Para código, Sonnet em effort médio + advisor Opus iguala Sonnet em effort padrão com menor custo. Para inteligência máxima, mantenha o executor no padrão.

## Compatibilidade de modelos
O advisor deve ser Claude Sonnet 4.6 ou mais novo e pelo menos tão capaz quanto o executor (equivalentes podem aconselhar-se). Destaques: executor Fable 5.2 ou Mythos 5.2 aceitam Mythos 5.2 e Fable 5.2; Opus 5.5 aceita Mythos e Fable 5.x, Opus 5.5 e Opus 5; Sonnet 5.5 acrescenta Sonnet 5.5; Haiku 5.5 acrescenta Opus 4.8, 4.7, Sonnet 5, 5.5 e Haiku 5.5; executores Opus 4.6 a 4.8, Sonnet 5, 4.6 e Haiku 4.5 têm listas amplas. Par inválido devolve `400 invalid_request_error` nomeando a combinação. Matriz completa na página original.
Plataformas: Claude API, Claude Platform on AWS e Claude Models no Google Cloud (gerenciado pela Anthropic).

## Claude Managed Agents
Configura o advisor no bloco `multiagent` do agente (`"advisor": {"type": "enabled", "model": ...}`), sem `max_uses`, `max_tokens` ou `caching`. O conselho chega como eventos de thread no stream da sessão, não como blocos `advisor_tool_result`.

## Dados
Elegível a retenção zero de dados (exceto modelos cobertos). A saída do advisor vem na resposta da API e nada é guardado no servidor depois. Não elegível a HIPAA.
