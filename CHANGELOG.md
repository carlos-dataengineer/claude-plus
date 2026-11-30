# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-11-30

### Adicionado
- Skill `eficiencia-plus`: advisor (quando consultar, pares de modelos, como tratar o conselho), subagentes com Haiku, modelo e effort, prompt cache, checklist de redução de tokens e uso do advisor tool na API, com as fontes oficiais.
- Subagentes `explorador` e `executor-testes` (haiku) e `revisor` (sonnet).
- Regra padrão sempre ativa (`ativacao/sempre-ativo.md`) gravada como bloco marcado no `~/.claude/CLAUDE.md`.
- Ajuste opcional do `settings.json` (`model: sonnet`, `advisorModel: opus`, `CLAUDE_CODE_SUBAGENT_MODEL=haiku`) com backup.
- Instaladores e desinstaladores para Windows (PowerShell 5.1+) e macOS/Linux.
- Plugin e marketplace do Claude Code com gancho `SessionStart`.
- Validação do repositório e CI com testes de instalação em Ubuntu, macOS e Windows.
