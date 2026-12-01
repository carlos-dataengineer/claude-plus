# Como contribuir

As contribuições mais valiosas aqui são **correções com fonte oficial** (a documentação do Claude muda rápido) e **medições reais** de antes e depois com `/usage`.

## Fluxo

1. Faça um fork e crie uma branch.
2. Edite o que precisar:
   - guia completo: `skills/eficiencia-plus/SKILL.md` (cite a página oficial de onde veio a informação);
   - regra sempre ativa: `ativacao/sempre-ativo.md` (curta, porque ocupa contexto em toda sessão);
   - subagentes: `agents/` (mantenha a linha `<!-- claude-plus -->`, que o instalador usa para reconhecer o arquivo);
   - settings: `config/settings.json`;
   - painel: `painel/gerar_painel.py` (dados) e `painel/painel_modelo.html` (página);
   - documentação: `docs/` e `Documentação de Uso/` (resumos com palavras próprias e link para a fonte, nunca cópia).
3. Rode a validação e o teste do painel:
   ```bash
   python tests/validate_repo.py
   python tests/test_painel.py
   ```
4. Registre a mudança em `CHANGELOG.md`.
5. Abra o Pull Request.

## Regras do projeto

- Não invente números nem versões: tudo o que a skill afirma precisa ter fonte oficial.
- `SKILL.md` com menos de 500 linhas.
- O nome da skill não pode conter "claude" (palavra reservada), por isso ela se chama `eficiencia-plus`.
- `install.ps1` e `uninstall.ps1` precisam ser **ASCII puro, sem BOM** (Windows PowerShell 5.1 e `irm | iex`).
- O painel só pode ler números (tokens, modelo, data, tipo de subagente). Nada de texto de conversa, nome de projeto ou caminho. O teste confere.
- Ao mudar a versão, atualize juntos: `VERSION`, os dois `SKILL.md` (metadata), `painel/gerar_painel.py` (`VERSAO`), `.claude-plugin/plugin.json` e `marketplace.json`. O teste confere.
