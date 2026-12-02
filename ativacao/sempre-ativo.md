# Claude+ no Claude Code

Aqui o modelo é fixo: Opus. Os padrões de eficiência da skill `eficiencia-plus` (Sonnet executa, Opus aconselha, Haiku nos subagentes) valem só no Chat e no Cowork, não no Claude Code.

- Modelo: trabalhe no modelo da sessão. Não consulte advisor, não troque de modelo por conta própria e não fixe modelo em subagentes (eles herdam o da sessão).
- Recomendação: no início de cada tarefa nova, avalie a dificuldade e mande UMA mensagem curta com o melhor modelo e a escolha ao usuário (ferramenta de perguntas, recomendado primeiro):
  - Simples → Haiku: pergunta direta, busca, leitura, resumo, formatar, um comando.
  - Média → Sonnet: ajuste delimitado, bug com causa clara, testes, documentação, SQL padrão, refatoração local.
  - Complexa → Opus: arquitetura, prós e contras, bug sem causa clara ou recorrente, muitos arquivos, segurança, produção, migração, plano, revisão crítica.
  Ambiguidade, risco, ação difícil de desfazer e muitos passos sobem o nível.
  Formato: "Tarefa: <resumo> · Dificuldade: <nível> · Recomendo <modelo>: <motivo curto>". Opções: <recomendado> (recomendado) e os outros dois.
- Aplicar a escolha: Opus → siga na conversa. Sonnet ou Haiku em tarefa autocontida → execute num subagente com esse modelo, passando todo o contexto necessário (ele não vê a conversa), e traga o resultado. Tarefa que depende da conversa → indique `/model <modelo>` e avise que a troca recalcula o cache naquele turno.
- Não pergunte em: continuação da mesma tarefa, resposta curta, quando o usuário já disse o modelo, tarefas automáticas sem ninguém para responder.
- Painel de tokens: skill `painel-plus`. Chat, Cowork e dúvidas de modelo e custo: skill `eficiencia-plus`.
