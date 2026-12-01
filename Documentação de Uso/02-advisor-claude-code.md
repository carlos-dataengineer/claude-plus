# Advisor no Claude Code
Fonte: https://code.claude.com/docs/en/advisor

Experimental. Requer a API da Anthropic. Não está disponível em Amazon Bedrock, Claude Platform on AWS, Google Cloud Agent Platform nem Microsoft Foundry. Comportamento, preço e disponibilidade podem mudar.

## O que é
O Claude consulta um segundo modelo, tipicamente mais forte, em momentos-chave: antes de se comprometer com uma abordagem, quando trava num erro recorrente ou antes de declarar a tarefa concluída. O advisor recebe a conversa inteira (todas as chamadas de ferramenta e resultados) e devolve orientação. Roda no servidor da Anthropic, disponível para contas de assinatura e de API. Você escolhe o modelo; o Claude decide quando chamar.

## Quando usar
Tarefas longas, de vários passos, onde a maioria dos turnos é rotina mas a qualidade do plano decide o resultado: grandes refatorações, depuração com erro recorrente, tarefas que você quer conferidas antes de darem como prontas. Pouco valor em tarefas curtas ou onde todo turno exige o modelo mais forte (nesse caso, troque o modelo principal).

## Como ativar
- `/advisor` (sem argumento abre seletor; `/advisor opus` define; `/advisor off` desliga). Salva em `advisorModel` nas configurações de usuário. Funciona também em modo não interativo (`-p`), Agent SDK, app desktop e Remote Control (v2.1.260+); nessas superfícies, sem argumento imprime o advisor atual.
- Configuração: `{"advisorModel": "opus"}`.
- Flag para uma sessão: `claude --advisor opus` (não aparece no `--help`). Sai com erro se o modelo principal não suporta advisor, se o modelo pedido não pode ser advisor (Haiku), se a allowlist `availableModels` da organização o exclui ou se pediu Fable sem o consentimento de créditos. Em sessões em segundo plano, inicia sem advisor.
- Um advisor salvo que o modelo principal atual não suporta só ativa depois que você trocar para um principal compatível. Se a API já recusou o advisor na conversa, fica desligado até `/clear` ou `/compact`.
- Desabilitar totalmente: `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` (`/advisor` some e `advisorModel` é ignorado).

## Tabela de pareamento (o advisor deve ter ranking ≥ o principal)
| Modelo principal | Advisors aceitos |
|---|---|
| Haiku 4.5 | Fable, Opus, Sonnet |
| Sonnet 4.6 | Fable, Opus, Sonnet |
| Opus 4.6 | Fable, Opus, Sonnet 5 ou superior |
| Sonnet 5 | Fable, Opus 4.7 ou superior, Sonnet 5 ou superior |
| Opus 4.7 ou 4.8 | Fable, Opus 4.7 ou superior, Sonnet 5.5 |
| Sonnet 5.5 | Fable, Opus 5 ou superior, Sonnet 5.5 |
| Opus 5 ou 5.5 | Fable, Opus 5 ou superior |
| Fable 5 | Fable 5.1 ou Fable 5 |
| Fable 5.1 | Fable 5.1 |

Aliases `fable`, `opus`, `sonnet` resolvem para a versão padrão embutida do Claude Code (muda com releases). Também aceita ID completo (`claude-opus-5-5`). Haiku pode chamar o advisor, mas não pode atuar como advisor. Subagentes herdam o advisor e aplicam a mesma checagem contra o modelo deles.

Validação: o Claude Code checa o par antes de enviar e a API checa de novo. Advisor abaixo do principal não é anexado (aviso no `/advisor`). Se a API recusar o par, o Claude Code reenvia sem advisor, sem erro visível. Se o modelo é desconhecido, não anexa.

## Fable e créditos de uso
Em alguns planos, Fable (inclusive como advisor) cobra em créditos de uso e exige consentimento único via `/model fable`. Antes disso, `/advisor fable` não salva e aponta para `/model fable`.

## Pareamentos comuns
- Sonnet + Opus: rotina no Sonnet, escala planejamento, falhas ambíguas e checagem final.
- Sonnet + Fable: orientação Fable nos pontos de decisão sem rodar Fable o tempo todo.
- Haiku + Opus: menor custo com bom planejamento; custa mais que Haiku sozinho, menos que trocar para Sonnet ou Opus.
- Opus + Opus: segundo Opus revisa o primeiro (alto risco).
- Fable + Fable: capacidade máxima.
- Sonnet + Sonnet: segunda opinião barata para descuidos de rotina.

## Quando o Claude consulta
O Claude decide. Tende a consultar antes de se comprometer, quando um erro se repete e antes de concluir, mas o momento é dirigido pelo modelo, não por regra. Você pode pedir no prompt (`consulte o advisor antes de continuar`). Não existe configuração para limitar ou forçar chamadas.

## O que você vê
Linha `Advising` durante a chamada; depois: Reviewed (Ctrl+O para ler a orientação quando legível), Declined (`Advisor declined to advise on this request`) ou Unavailable (`Advisor unavailable (<error_code>)`). O Claude geralmente segue a orientação, mas se um passo recomendado falha ou o conteúdo do arquivo contradiz o conselho, ele expõe o conflito.

## Custo
Cada chamada consome tokens do advisor na tarifa do advisor, além do uso do principal. API: tarifas de entrada e saída do advisor. Assinatura: conta nos limites do plano (exceto Fable, que cobra em créditos nos planos em que Fable cobra). Conta nos totais de `/usage`.

## Cache de prompt
Ligar/desligar `/advisor` no meio da sessão não invalida o cache do principal; a orientação devolvida fica cacheada como parte da transcrição. A leitura do advisor sobre a conversa não é cacheada: cada chamada reprocessa a transcrição.

## Requisitos
- Somente API da Anthropic (via gateway depende de repassar a requisição intacta).
- Modelo principal suportado: Fable, Opus 4.6+, Sonnet 4.6+ ou Haiku 4.5.
- Feature flag: o Claude Code liga o advisor por uma flag buscada da Anthropic. Variáveis que desligam essa busca (ex.: `DISABLE_TELEMETRY`) mantêm o advisor desligado.

## Comparação com recursos relacionados
| Abordagem | Quando o modelo forte roda | Como começa |
|---|---|---|
| Advisor | Em pontos de decisão no meio da tarefa | O Claude chama quando precisa |
| opusplan | No modo plano, depois troca para Sonnet | Você entra no modo plano |
| Subagente com `model` | A subtarefa delegada inteira | Claude delega ou você invoca |
| /model | Da próxima requisição em diante | Você troca |
