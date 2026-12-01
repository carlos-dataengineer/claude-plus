# Perguntas frequentes

### Isso funciona no Claude.ai (chat) ou só no Claude Code?
O advisor e os subagentes descritos aqui são recursos do **Claude Code** e da **API**. Os conceitos (modelo barato dirige, forte aconselha, leitura em modelo pequeno) valem em qualquer lugar, mas os comandos e arquivos deste projeto são do Claude Code.

### Posso usar no Amazon Bedrock, Google Cloud ou Foundry?
O advisor **não está disponível** nesses provedores. Os subagentes com `model` e os hábitos de contexto e cache continuam valendo.

### O Opus é chamado automaticamente em toda tarefa?
Não. Quem decide é o executor, e a regra do `CLAUDE.md` deste projeto o orienta a consultar em tarefas com mais de poucos passos. Em tarefa curta, onde a próxima ação vem direto da saída da ferramenta, o conselho rende pouco e não deve ser chamado.

### Como limito o número de consultas?
No Claude Code, não há configuração para limitar nem forçar. Você dá instruções no prompt. Na API existe `max_uses` (por turno) e `max_tokens` (por chamada).

### Por que os meus subagentes não estão em Haiku?
Por padrão eles herdam o modelo da conversa principal (o Explore também). Defina `model: haiku` no arquivo do subagente ou `CLAUDE_CODE_SUBAGENT_MODEL=haiku`. Confira com `/tasks` ou no painel (`/painel-plus`).

Cuidado: `CLAUDE_CODE_SUBAGENT_MODEL=haiku` vale para **todos** os subagentes sem `model:`, inclusive os seus e os de plugins. Se algum precisa de um modelo mais forte, declare `model:` nele. O painel mostra quem seria afetado.

### O que o painel de tokens lê?
Só números dos registros locais do Claude Code (`~/.claude/projects`): tokens de entrada, saída e cache, modelo, data e tipo de subagente, além da sua configuração. O texto das conversas e os nomes de projeto não entram. O artefato é privado; só fica visível para outras pessoas se você compartilhar.

### Posso trocar o Opus pelo Fable como conselheiro?
Se você tem acesso ao Fable, sim (`/advisor fable`). Em alguns planos o Fable cobra em créditos de uso e exige um consentimento único via `/model fable`.

### Quanto vou economizar?
Depende da sua carga. A Anthropic publicou resultados (veja o README) e recomenda medir. Compare `/usage` antes e depois, em tarefas parecidas.

### Mudei o `CLAUDE.md` e nada aconteceu.
O `CLAUDE.md` é lido no início da sessão. A edição só vale após `/clear`, `/compact` ou reiniciar.

### O instalador mexeu nos meus arquivos?
Só o que ele anuncia: copia as skills, os subagentes e o painel sem sobrescrever arquivos com o mesmo nome que não sejam do Claude+, grava a regra no bloco marcado do `CLAUDE.md` e, só com `--settings`, mescla 3 chaves no `settings.json`. Antes de alterar um arquivo seu, faz backup (`*.antes-claude-plus.bak`). Você pode ler o script antes de rodar.

### Posso ajustar os subagentes?
Claro: são arquivos Markdown simples. A [documentação oficial](https://code.claude.com/docs/en/sub-agents) lista todos os campos do frontmatter.

### Encontrei algo desatualizado.
Abra uma issue com o link da página oficial. A documentação muda rápido e as correções são muito bem-vindas.
