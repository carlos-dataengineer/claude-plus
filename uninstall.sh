#!/usr/bin/env bash
# Remove o Claude+: as skills, o painel, os subagentes do Claude+, o bloco do CLAUDE.md
# e os ajustes do settings.json que ainda estiverem com o valor do Claude+.
#   curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.sh | bash
set -euo pipefail

NAME="eficiencia-plus"
AGENTS="explorador executor-testes revisor"
MARK="<!-- claude-plus -->"
END="<!-- claude-plus:fim -->"
HOME_DIR="${CLAUDE_PLUS_HOME:-$HOME}"
CLAUDE_DIR="$HOME_DIR/.claude"

for s in $NAME painel-plus; do
  target="$CLAUDE_DIR/skills/$s"
  if [ -f "$target/SKILL.md" ] && grep -Eq "^name:[[:space:]]*\"?${s}\"?[[:space:]]*$" "$target/SKILL.md"; then
    rm -rf "$target"
    printf '  ok Removido %s\n' "$target"
  fi
done

if [ -f "$CLAUDE_DIR/claude-plus/.claude-plus" ]; then
  # encerra o painel ao vivo, se estiver rodando
  for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys' >/dev/null 2>&1; then
      "$c" "$CLAUDE_DIR/claude-plus/painel_vivo.py" --parar >/dev/null 2>&1 || true
      break
    fi
  done
  rm -rf "$CLAUDE_DIR/claude-plus"
  printf '  ok Removido o painel em %s\n' "$CLAUDE_DIR/claude-plus"
fi

for a in $AGENTS; do
  f="$CLAUDE_DIR/agents/$a.md"
  if [ -f "$f" ] && grep -qF "$MARK" "$f"; then
    rm -f "$f"
    printf '  ok Removido %s\n' "$f"
  fi
done

file="$CLAUDE_DIR/CLAUDE.md"
if [ -f "$file" ] && grep -q "<!-- claude-plus:inicio" "$file"; then
  tmp="$(mktemp)"
  awk -v b="<!-- claude-plus:inicio" -v e="$END" '
    index($0, b) == 1 { skip = 1; next }
    skip && index($0, e) == 1 { skip = 0; next }
    !skip { print }
  ' "$file" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' > "$tmp"
  if [ -s "$tmp" ] && grep -q '[^[:space:]]' "$tmp"; then mv "$tmp" "$file"; else rm -f "$tmp" "$file"; fi
  printf '  ok Regra padrão retirada de %s\n' "$file"
fi

settings="$CLAUDE_DIR/settings.json"
if [ -f "$settings" ] && grep -q "CLAUDE_CODE_SUBAGENT_MODEL\|advisorModel\|\"model\"" "$settings"; then
  for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
      tmpdir="$(mktemp -d)"
      # chaves que o Claude+ grava ou já gravou (v2: model opus; v1: model sonnet, advisorModel opus, subagentes haiku)
      printf '[["model","opus"],["model","sonnet"],["advisorModel","opus"],["env.CLAUDE_CODE_SUBAGENT_MODEL","haiku"]]' > "$tmpdir/nosso.json"
      cat > "$tmpdir/tirar.py" <<'PY'
import json, sys
from pathlib import Path
alvo = Path(sys.argv[1]); pares = json.loads(Path(sys.argv[2]).read_text())
atual = json.loads(alvo.read_text(encoding="utf-8-sig") or "{}")
mudou = False
for k, v in pares:
    if k.startswith("env."):
        env = atual.get("env")
        if isinstance(env, dict) and env.get(k[4:]) == v:
            del env[k[4:]]; mudou = True
            if not env:
                del atual["env"]
    elif atual.get(k) == v:
        del atual[k]; mudou = True
if mudou:
    if atual:
        alvo.write_text(json.dumps(atual, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        alvo.unlink()
    print(f"  ok Ajustes do Claude+ retirados de {alvo}")
PY
      "$c" "$tmpdir/tirar.py" "$settings" "$tmpdir/nosso.json"
      rm -rf "$tmpdir"
      break
    fi
  done
fi

printf '\n  Claude+ removido. Os backups *.antes-claude-plus.bak, se existirem, ficaram onde estavam.\n\n'
