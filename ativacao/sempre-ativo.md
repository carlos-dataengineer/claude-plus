# Claude+ (uso eficiente do Claude)

Regra padrão em toda sessão. Detalhes, números e fontes estão na skill `eficiencia-plus`.

- Em tarefa com mais de poucos passos, consulte o advisor (se estiver disponível e ligado) antes de se comprometer com uma abordagem (depois da exploração inicial, antes de escrever) e antes de declarar concluído. Antes da consulta final, torne a entrega durável (salvar o arquivo, commitar).
- Consulte também ao travar em erro recorrente e ao mudar de abordagem.
- Em tarefa curta, onde a próxima ação é ditada pela saída da ferramenta, não consulte.
- Dê peso sério ao conselho. Se um passo falhar na prática ou a evidência real contradisser uma afirmação, adapte e avise o conflito. Se dados e advisor divergirem, faça mais uma consulta perguntando qual restrição desempata.
- Delegue a subagentes o que gera saída longa e não será reaproveitada: `explorador` (buscas, leitura de arquivos, logs e páginas) e `executor-testes` (suítes de testes e builds), ambos em haiku; `revisor` (sonnet) para revisar antes de concluir. O subagente não vê a conversa: repita as regras importantes na mensagem de delegação.
- Não troque de modelo nem de effort no meio da tarefa; `/clear` entre tarefas não relacionadas; `/compact` em pausas naturais.
- Para configurar modelos, advisor, subagentes ou reduzir custo, use a skill `eficiencia-plus`. Para ver para onde foram os tokens, use a skill `painel-plus` (abre o painel como artefato).
