# The advisor strategy: Give agents an intelligence boost
Fonte: https://claude.com/blog/the-advisor-strategy (publicado em 9/4/2026)

## Resumo
Pareie o Opus como conselheiro (advisor) com Sonnet ou Haiku como executor e obtenha inteligência próxima à do Opus a custo próximo ao do executor. A Anthropic lançou a ferramenta advisor na Claude Platform para tornar isso uma mudança de uma linha na chamada da API.

## Como funciona

Veja a ilustração original deste repositório em [`assets/arquitetura.svg`](../assets/arquitetura.svg).

- O executor (Sonnet ou Haiku) roda a tarefa de ponta a ponta: chama ferramentas, lê resultados, itera.
- Ao chegar numa decisão que não consegue resolver, consulta o Opus.
- O Opus vê o contexto compartilhado e devolve um plano, uma correção ou um sinal de parar. O executor retoma.
- O advisor nunca chama ferramentas nem produz saída para o usuário; só orienta.
- Inverte o padrão comum de sub-agentes (orquestrador grande dividindo trabalho para workers pequenos): aqui o modelo pequeno dirige e escala. Sem decomposição, pool de workers ou lógica de orquestração.

## Benchmarks
- SWE-bench Multilingual: Sonnet + advisor Opus ficou 2,7 pontos percentuais acima do Sonnet sozinho, e o custo por tarefa caiu 11,9%.
- BrowseComp e Terminal-Bench 2.0: Sonnet + advisor Opus melhorou a nota e custou menos por tarefa que o Sonnet sozinho.
- BrowseComp com Haiku: Haiku + advisor Opus fez 41,2% contra 19,7% do Haiku sozinho. Fica 29% abaixo do Sonnet sozinho em nota, mas custa 85% menos por tarefa.

## A ferramenta
- Ferramenta de servidor `advisor_20260301` na Messages API. Sonnet e Haiku sabem invocá-la quando precisam de orientação.
- A passagem de contexto acontece dentro de uma única requisição `/v1/messages`, sem viagens extras.
- Preço: tokens do advisor na tarifa do advisor; tokens do executor na tarifa do executor. O conselho típico tem 400 a 700 tokens de texto.
- Controles: `max_uses` limita chamadas por requisição; os tokens do advisor aparecem separados no bloco `usage`.
- Compatível com outras ferramentas (busca web, execução de código) no mesmo loop.

## Depoimentos de clientes
- Bolt: melhores decisões de arquitetura em tarefas complexas, sem custo extra nas simples.
- Genspark: melhorias claras em turnos do agente, chamadas de ferramentas e nota geral, melhor que uma ferramenta de planejamento interna.
- Eve Legal: em extração estruturada de documentos, Haiku 4.5 consultando Opus 4.6 igualou a qualidade de modelo de fronteira com custo 5x menor.

## Como começar (beta na Claude Platform)
1. Adicione o header `anthropic-beta: advisor-tool-2026-03-01`.
2. Adicione `advisor_20260301` à requisição.
3. Ajuste o prompt de sistema ao seu caso (há sugestão para código na doc da API).
Recomendação da Anthropic: rodar sua suíte de avaliação em Sonnet sozinho, Sonnet + advisor Opus e Opus sozinho.

## Exemplo
```python
response = client.messages.create(
    model="claude-sonnet-4-6",  # executor
    tools=[
        {
            "type": "advisor_20260301",
            "name": "advisor",
            "model": "claude-opus-4-6",
            "max_uses": 3,
        },
        # ... outras ferramentas
    ],
    messages=[...]
)
```

## Metodologia dos benchmarks (notas de rodapé)
- SWE-bench Multilingual: Sonnet 4.6 sozinho com thinking adaptativo; com advisor, prompt de código sugerido e thinking desligado; ambos em effort alto com bash e edição de arquivos; média de 5 tentativas em 300 problemas de 9 linguagens; advisor Opus 4.6.
- BrowseComp: thinking desligado, busca e fetch web; Sonnet em effort médio; Haiku + advisor sem o prompt sugerido; 1.266 problemas, 1 tentativa cada.
- Terminal-Bench 2.0: thinking desligado, bash e edição de arquivos; Sonnet em effort médio; sem o prompt sugerido; 89 tarefas, média de 5 tentativas.
