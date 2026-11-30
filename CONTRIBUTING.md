# Como contribuir

As contribuições mais valiosas aqui são **correções com fonte oficial** (a documentação do Claude muda rápido) e **medições reais** de antes e depois com `/usage`.

## Fluxo

1. Faça um fork e crie uma branch.
2. Edite o que precisar:
   - guia completo: `skills/eficiencia-plus/SKILL.md` (cite a página oficial de onde veio a informação);
   - regra sempre ativa: `ativacao/sempre-ativo.md` (curta, porque ocupa contexto em toda sessão);
   - subagentes: `agents/` (mantenha a linha `<!-- claude-plus -->`, que o instalador usa para reconhecer o arquivo);
   - settings: `config/settings.json`.
3. Rode a validação:
   ```bash
   python tests/validate_repo.py
   ```
4. Registre a mudança em `CHANGELOG.md`.
5. Abra o Pull Request.

## Regras do projeto

- Não invente números nem versões: tudo o que a skill afirma precisa ter fonte oficial.
- `SKILL.md` com menos de 500 linhas.
- O nome da skill não pode conter "claude" (palavra reservada), por isso ela se chama `eficiencia-plus`.
- `install.ps1` e `uninstall.ps1` precisam ser **ASCII puro, sem BOM** (Windows PowerShell 5.1 e `irm | iex`).
- Ao mudar a versão, atualize juntos: `VERSION`, `SKILL.md` (metadata), `.claude-plugin/plugin.json` e `marketplace.json`. O teste confere.
