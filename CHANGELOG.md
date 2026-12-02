# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [2.0.1] - 2026-12-02

### Alterado
- Mapa Chat e Cowork volta à estrutura original do fluxo (Você, Cache, Executor Sonnet, Advisor Opus, Subagentes Haiku), com pesos ilustrativos mais leves.

## [2.0.0] - 2026-12-02

### Mudança de comportamento
- **Claude Code: Opus fixo.** O instalador (`--settings`) grava `"model": "opus"` e retira `advisorModel` e `CLAUDE_CODE_SUBAGENT_MODEL` da v1 (backup em `settings.json.antes-claude-plus-2.0.bak`). Os subagentes do Claude+ passam a herdar o modelo da sessão.
- **Recomendação de modelo por dificuldade** no Claude Code: uma mensagem curta no início de cada tarefa nova (simples → Haiku, média → Sonnet, complexa → Opus) e o usuário escolhe; Sonnet ou Haiku rodam em subagente.
- **Os padrões da documentação (Sonnet executa, Opus aconselha, Haiku nos subagentes) valem só no Chat e no Cowork**, como método guiado pela skill.

### Alterado
- Painel: o fluxo mostra o modelo de agentes (Você → Recomendação → Opus; Sonnet e Haiku em subagente; resultados voltam ao Opus). Alertas conferem as regras novas (Opus fixo, advisor desligado, sem variável de subagentes).
- Seletor de mapa no fluxo: Claude Code (dados reais) ou Chat e Cowork (método, ilustrativo).
- Skill `eficiencia-plus` com a seção 0 por ambiente; documentação atualizada.

## [1.4.1] - 2026-12-01

### Alterado
- Executor, subagentes e advisor mostram a mistura de modelos de **hoje** (por número de respostas), com o total do período em segundo plano; no modo ao vivo a cor do nó segue o modelo da última resposta e a contagem zera à meia-noite.
- O cartão Hoje mostra a mistura do executor, e o alerta da Configuração compara a configuração com o que rodou hoje (e não mais com os 30 dias).

## [1.4.0] - 2026-12-01

### Adicionado
- **Vida em todas as abas**: um barramento leva cada resposta (real no modo ao vivo, da reprodução no artefato) a todas as abas. Os números deslizam até o valor novo; "+X" sobe em Hoje, Esta semana e nas metas; as linhas do papel e do modelo acendem; a hora atual pulsa no mapa de calor; a barra de hoje brilha; a ponta da curva do cache pulsa.
- Ritmo global (`--vel`): listras nas barras e feixe na borda dos módulos aceleram com a atividade e desaceleram quando o Claude Code fica ocioso.
- **Constelação de agentes** (aba Advisor e subagentes): executor no centro, advisor e cada tipo de subagente em órbita, com tamanho pelo gasto; partículas até o subagente que rodou e feixe a cada chamada do advisor.
- **Saúde da configuração** (aba Configuração): nota de 0 a 100 num anel animado; alertas críticos pulsam.
- **Linha "agora"** (aba Sessões): o que chegou desde que o painel abriu, crescendo ao vivo.
- Cada aba se redesenha com os dados mais novos ao ser aberta.

## [1.3.1] - 2026-12-01

### Corrigido
- O modelo da página agora se chama `painel/painel_modelo.html`. Antes ele tinha o mesmo nome do painel gerado (`painel.html`) na pasta instalada, e a primeira geração o sobrescrevia: dali em diante o servidor ao vivo e novas gerações repetiam a foto da instalação. Teste de regressão incluído.

## [1.3.0] - 2026-12-01

### Adicionado
- **Painel ao vivo** (`painel/painel_vivo.py`): servidor local em `127.0.0.1:47850` que acompanha os registros do Claude Code enquanto são escritos e entrega só os tokens novos (cada resposta contada uma vez, linha incompleta guardada, arquivos novos de sessão e de subagente detectados). Cada resposta vira uma rajada no fluxo, sobe os contadores e entra no log real; sem atividade, o fluxo desacelera.
- **Painel em abas**, cada uma ocupando a tela: Ao vivo, Consumo, Monitor, Distribuição, Advisor e subagentes, Configuração e Sessões.
- **Consumo e gestão**: hoje, esta semana, semana passada e média; metas diária e semanal com projeção e alerta (padrão: sem cache lido); consumo diário, por semana, composição de hoje e mapa de calor dia da semana × hora.
- Metas salvas em `~/.claude/claude-plus/orcamento.json` (modo ao vivo) ou no navegador (artefato).
- Teste do rastreador e da segurança do servidor (`tests/test_vivo.py`).

### Corrigido
- Dias e horas agora no fuso local (antes, em UTC: depois das 21h em Brasília o uso caía no dia seguinte).
- Números que sobem no fluxo não se amontoam mais sobre o executor.

### Segurança
- O servidor ao vivo escuta só em 127.0.0.1, recusa outro `Host`, não envia CORS e só aceita gravar as metas com `Origin` da própria página.

## [1.2.0] - 2026-12-01

### Adicionado
- Painel com movimento de monitoramento: partículas com rastro e brilho, tracejado correndo no sentido do fluxo, ondas ao chegar em cada nó, números subindo, anéis orbitais, varredura de radar a partir do executor e ritmo do dia sobre ele.
- Monitor do período: reprodução dos dias reais (um dia a cada 2 s) com osciloscópio de tokens por segundo e leituras de dia, ritmo, modelo e média; cursor do dia na linha do tempo.
- Log de eventos no ritmo do dia em reprodução (simulação identificada) e relógio no topo.
- Botão "ativar movimento" que sobrepõe a opção do sistema de reduzir animações (guardado só no navegador).
- Entrada animada dos módulos, barras crescendo, curva do cache se desenhando e brilho de varredura nos indicadores.

### Alterado
- O laço de animação pausa quando a aba fica oculta e usa sprites de brilho pré-desenhados para não pesar.

## [1.1.0] - 2026-12-01

### Adicionado
- **Painel de tokens** (`painel/`): gerado com os registros locais do Claude Code (só números, sem texto de conversa nem nome de projeto). Mostra o fluxo vivo entre você, executor, advisor, subagentes e cache; distribuição por papel e modelo; linha do tempo; taxa de cache por dia; chamadas do advisor; modelo real de cada subagente; alertas de configuração; e checklist de economia.
- Skill `painel-plus`: atualiza o painel e o abre como artefato (`/painel-plus`).
- O instalador copia o gerador para `~/.claude/claude-plus` e já gera o painel (`--no-painel` pula); o desinstalador remove.
- Documentação nova: README com ilustrações e diagramas, `README.en.md`, `docs/` (guia rápido, como funciona, FAQ) e `Documentação de Uso/` com o resumo das 7 páginas oficiais.
- Modelos de issue e de pull request, `CODE_OF_CONDUCT.md` e `.editorconfig`.
- Teste do painel com dados fictícios (`tests/test_painel.py`).

### Alterado
- Subagentes com instruções mais completas (passo a passo e formato da resposta).
- Aviso explícito: `CLAUDE_CODE_SUBAGENT_MODEL` vale para todo subagente sem `model:`, inclusive os do usuário.

## [1.0.0] - 2026-11-30

### Adicionado
- Skill `eficiencia-plus`: advisor (quando consultar, pares de modelos, como tratar o conselho), subagentes com Haiku, modelo e effort, prompt cache, checklist de redução de tokens e uso do advisor tool na API, com as fontes oficiais.
- Subagentes `explorador` e `executor-testes` (haiku) e `revisor` (sonnet).
- Regra padrão sempre ativa (`ativacao/sempre-ativo.md`) gravada como bloco marcado no `~/.claude/CLAUDE.md`.
- Ajuste opcional do `settings.json` (`model: sonnet`, `advisorModel: opus`, `CLAUDE_CODE_SUBAGENT_MODEL=haiku`) com backup.
- Instaladores e desinstaladores para Windows (PowerShell 5.1+) e macOS/Linux.
- Plugin e marketplace do Claude Code com gancho `SessionStart`.
- Validação do repositório e CI com testes de instalação em Ubuntu, macOS e Windows.
