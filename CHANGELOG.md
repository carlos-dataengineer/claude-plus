# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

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
