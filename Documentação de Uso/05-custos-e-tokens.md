# Gerenciar custos e reduzir tokens
Fonte: https://code.claude.com/docs/en/costs

O Claude Code cobra por consumo de tokens. Média em implantações empresariais: cerca de US$13 por desenvolvedor por dia ativo e US$150 a 250 por mês; 90% dos usuários ficam abaixo de US$30 por dia.

## Acompanhar
- `/usage`: bloco Session (custo estimado a preço de tabela, duração, linhas alteradas, uso por modelo) e, em planos Pro/Max/Team/Enterprise, quebra de uso por skills, subagentes, plugins e servidores MCP, com recomendações. Pressione `f` para aplicar as que o Claude Code consegue (v2.1.305+). `d` e `w` alternam 24 h e 7 dias.
- Linha `Prompt cache (main)` (v2.1.251+): taxa de acerto, misses, reconstruções esperadas, quente ou frio.
- `/insights`: relatório HTML de como você trabalha, até 200 sessões, em `~/.claude/usage-data/report.html`.
- Contador de tokens ao lado do spinner (saída do turno atual).
- Créditos de uso: `/usage-credits`.
Os totais reiniciam com `/clear`.

## Organização
- Teams e Enterprise: franquia por assento em janelas de 5 horas e semanal, compartilhada com chat e Cowork; créditos de uso e limites de gasto por organização, grupo ou membro.
- Console (API): limites de gasto por workspace; workspace "Claude Code" criado automaticamente.
- Nuvem (Bedrock, Google, Foundry): controles no console do provedor; atribuição por usuário via OpenTelemetry, gateway Claude apps ou gateway LLM.
- `modelPricing` em configurações gerenciadas faz os valores exibidos refletirem tarifas contratadas.
- Recomendação de TPM/RPM por usuário cai com o tamanho da equipe (1 a 5 usuários: 200k a 300k TPM e 5 a 7 RPM; 500+ usuários: 10k a 15k TPM e 0,25 a 0,35 RPM).
- Times de agentes: ~7x mais tokens em modo plano; use Sonnet nos colegas, mantenha times pequenos, prompts de criação curtos e encerre quem terminou. Desligados por padrão (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`).

## Reduzir tokens (checklist oficial)
1. Gerenciar contexto: `/clear` entre tarefas não relacionadas (`/rename` antes, `/resume` para voltar); `/compact Foque em ...` com instruções, ou `# Compact instructions` no CLAUDE.md.
2. Escolher o modelo certo: Sonnet resolve a maioria das tarefas; Opus para decisões de arquitetura e raciocínio em várias etapas. Uma troca para Opus também vale para subagentes que herdam o modelo. Para subagentes simples, `model: haiku`.
3. MCP: `/context` mostra o que ocupa espaço; definições de ferramentas MCP já são adiadas por padrão; prefira CLIs (`gh`, `aws`, `gcloud`, `sentry-cli`); desabilite servidores sem uso com `/mcp`.
4. Plugins de inteligência de código para linguagens tipadas: navegação por símbolo evita leituras desnecessárias e reporta erros de tipo após edições.
5. Hooks e skills para pré-processar: um hook `PreToolUse` que filtra só falhas de teste (de dezenas de milhares de tokens para centenas); uma skill de visão geral do código evita exploração.
6. Mover instruções do CLAUDE.md para skills (carregam sob demanda); CLAUDE.md abaixo de 200 linhas.
7. Thinking: baixar o effort com `/effort` ou desabilitar em `/config` em tarefas simples; `MAX_THINKING_TOKENS=8000` em modelos de orçamento fixo (modelos adaptativos ignoram).
8. Delegar operações verbosas (testes, documentação, logs) a subagentes; escolher modelo menor ou `CLAUDE_CODE_SUBAGENT_MODEL`.
9. Prompts específicos em vez de vagos ("adicione validação de entrada na função de login em auth.ts").
10. Tarefas complexas: modo plano (Shift+Tab) antes de implementar; corrigir o rumo cedo (Esc, `/rewind` ou Esc duas vezes); dar alvos de verificação; testar incrementalmente.

## Uso em segundo plano
Resumos de conversas para `--resume` e comandos como `/usage` consomem pouco (normalmente abaixo de US$0,04 por sessão). Sugestões de prompt reaproveitam o cache.

## Por que o uso sobe em sessão longa
Histórico inteiro reenviado a cada requisição; cache miss após pausa maior que o TTL; tarefas agendadas (`/loop`) disparam mesmo ociosas; mensagens entre sessões; check-ins de goal (no máximo 3 por goal; `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` desliga); subagentes e workflows; colegas de time ativos; compactação de contexto grande é ela mesma uma requisição grande (`/clear` não custa nada).

## Limites que o desenvolvedor encontra
- "session limit" ou "weekly limit": janela da assinatura, compartilhada entre modelos; trocar de modelo não resolve (exceto os avisos "Opus limit" ou "Sonnet limit", que permitem trocar de família). Opções: `/usage-credits`, ou esperar o reset e continuar automaticamente (v2.1.234+).
- "individual spend limit", "org's monthly spend limit": limites de créditos de uso.
- Aviso de auto-compactação: não é limite de uso; a conversa está perto da janela.
- Gasto alto inesperado em API/nuvem: normalmente sessões longas nunca limpas ou Opus como padrão.
