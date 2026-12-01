# Como funciona, com calma

## O padrão do conselheiro

Em sistemas com vários modelos, o desenho mais comum é um orquestrador grande que divide o trabalho entre workers pequenos. A estratégia do conselheiro **inverte isso**: o modelo pequeno dirige e o grande é chamado como consultor.

1. O executor (Sonnet) roda a tarefa de ponta a ponta.
2. Ao chegar numa decisão que ele não resolve com segurança, consulta o advisor (Opus).
3. O advisor recebe a **conversa inteira** (prompt de sistema, ferramentas, turnos, resultados) e devolve um plano, uma correção ou um sinal de parar.
4. O executor segue, já informado.

O advisor roda no servidor da Anthropic, sem ferramentas, e só o texto do conselho volta. Quem decide **quando** chamar é o executor.

## Por que sai mais barato

Os tokens do advisor são cobrados na tarifa do advisor, e os do executor na tarifa do executor. Como o conselho típico é curto (400 a 700 tokens de texto) e o executor gera o resto, o custo total fica bem abaixo de rodar o Opus do começo ao fim. Em assinatura, os tokens do advisor contam nos limites do plano.

## Os subagentes: o terceiro degrau

Um subagente tem janela de contexto própria. Tudo que ele lê (resultados de busca, logs, saída de testes) fica lá; **só o resumo volta** para a conversa principal. Isso protege o contexto, que é o que encarece cada turno seguinte, porque o histórico inteiro é reenviado a cada requisição.

Quando **não** usar subagente: vai e vem frequente, fases que dividem muito contexto (planejar, implementar, testar), mudança rápida e pontual, ou quando latência importa, já que o subagente começa do zero.

### Qual modelo cada subagente usa

A ordem de resolução documentada:

1. o parâmetro `model` que o Claude passa na chamada;
2. o `model` do frontmatter do subagente (`inherit` = modelo principal);
3. `CLAUDE_CODE_SUBAGENT_MODEL`;
4. o modelo da conversa principal.

Por isso este projeto define `model: haiku` nos arquivos dos subagentes simples e, com `--settings`, `CLAUDE_CODE_SUBAGENT_MODEL=haiku` como padrão. Ele **não** usa `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, que sobrepõe todas as definições e derrubaria o revisor para Haiku.

Atenção: pelo item 3 da ordem acima, a variável também vale para os **seus** subagentes que não declaram `model:`. Se algum precisa de Sonnet ou Opus, declare no arquivo dele.

## O painel de tokens

O painel (`/painel-plus`) lê os registros locais do Claude Code e mostra o que esta página descreve, com os seus números: quanto passou pelo executor, quanto veio do cache, quanto os subagentes e o advisor consumiram, em que modelo cada subagente rodou e quais ajustes de configuração estão faltando. Use-o para medir antes e depois de mudar um hábito.

## Advisor, opusplan, subagente e /model

| Abordagem | Quando o modelo forte roda | Como começa |
|---|---|---|
| Advisor | Em pontos de decisão no meio da tarefa | O Claude chama quando precisa |
| `opusplan` | No modo plano; depois troca para Sonnet | Você entra no modo plano |
| Subagente com `model` | A subtarefa delegada inteira | O Claude delega ou você invoca |
| `/model` | Da próxima requisição em diante | Você troca |

## O cache de prompt

O cache casa pelo **início exato** da requisição, e cada modelo tem o seu. Trocar de modelo, e também alternar o modo plano com `opusplan`, recomputa o histórico inteiro no turno seguinte. Ligar ou desligar o `/advisor` não invalida o cache do modelo principal, mas cada chamada do advisor reprocessa a transcrição, sem reaproveitar cache.

A dica oficial: escolha modelo e effort no começo da sessão e deixe o `/compact` para pausas naturais entre tarefas.

## Parear modelos: as regras

O advisor precisa ter ranking igual ou maior que o modelo principal. Exemplos (resumo; a tabela completa está em [`Documentação de Uso/02-advisor-claude-code.md`](../Documenta%C3%A7%C3%A3o%20de%20Uso/02-advisor-claude-code.md)):

| Principal | Advisors aceitos |
|---|---|
| Sonnet 5.5 | Fable, Opus 5 ou superior, Sonnet 5.5 |
| Sonnet 5 | Fable, Opus 4.7 ou superior, Sonnet 5 ou superior |
| Haiku 4.5 e Sonnet 4.6 | Fable, Opus, Sonnet |
| Opus 5 e 5.5 | Fable, Opus 5 ou superior |

Haiku pode **chamar** o advisor, mas não pode ser advisor. Um advisor abaixo do principal simplesmente não é anexado; se a API recusar o par, o Claude Code reenvia sem advisor, em silêncio.

## Limites e honestidade

- O advisor é **experimental** e a doc avisa que comportamento, preço e disponibilidade podem mudar.
- Os benchmarks são da Anthropic e dependem da tarefa.
- Este repositório organiza e resume a documentação oficial. Em caso de divergência, vale a página original.
