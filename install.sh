#!/usr/bin/env bash
# Instala o Claude+ (uso eficiente do Claude) no Claude Code.
#
#   curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash
#
# Opções: --settings  --no-agents  --no-always-on  --no-painel  --ref <branch|tag>
# Variáveis equivalentes: CLAUDE_PLUS_SETTINGS=1 CLAUDE_PLUS_NO_AGENTS=1 CLAUDE_PLUS_NO_PAINEL=1
#   CLAUDE_PLUS_NO_ALWAYS_ON=1 CLAUDE_PLUS_REF=v1.1.0 CLAUDE_PLUS_HOME=/outra/home (testes)
set -euo pipefail

REPO="carlos-dataengineer/claude-plus"
NAME="eficiencia-plus"
SKILLS="eficiencia-plus painel-plus"
AGENTS="explorador executor-testes revisor"
MARK="<!-- claude-plus -->"
BEGIN="<!-- claude-plus:inicio (gerenciado pelo instalador do Claude+; nao edite dentro deste bloco) -->"
END="<!-- claude-plus:fim -->"

SETTINGS="${CLAUDE_PLUS_SETTINGS:-0}"
NO_AGENTS="${CLAUDE_PLUS_NO_AGENTS:-0}"
NO_ALWAYS_ON="${CLAUDE_PLUS_NO_ALWAYS_ON:-0}"
NO_PAINEL="${CLAUDE_PLUS_NO_PAINEL:-0}"
REF="${CLAUDE_PLUS_REF:-main}"

while [ $# -gt 0 ]; do
  case "$1" in
    --settings) SETTINGS=1 ;;
    --no-agents) NO_AGENTS=1 ;;
    --no-always-on) NO_ALWAYS_ON=1 ;;
    --no-painel) NO_PAINEL=1 ;;
    --ref) shift; REF="${1:?--ref precisa de um valor}" ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

HOME_DIR="${CLAUDE_PLUS_HOME:-$HOME}"
CLAUDE_DIR="$HOME_DIR/.claude"

step() { printf '  \033[36m>\033[0m %s\n' "$1"; }
ok() { printf '  \033[32mok\033[0m %s\n' "$1"; }
warn() { printf '  \033[33m!\033[0m %s\n' "$1" >&2; }

printf '\n  Claude+ - Sonnet executa, Opus aconselha, Haiku nos subagentes\n\n'

# 1. Origem dos arquivos
TEMP=""
cleanup() { if [ -n "$TEMP" ]; then rm -rf "$TEMP"; fi; }
trap cleanup EXIT

SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/skills/$NAME/SKILL.md" ]; then
  ROOT="$SCRIPT_DIR"
  step "Usando os arquivos locais em $ROOT"
else
  TEMP="$(mktemp -d)"
  case "$REF" in v[0-9]*) KIND=tags ;; *) KIND=heads ;; esac
  step "Baixando $REPO ($REF)"
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/$KIND/$REF" | tar -xz -C "$TEMP"
  ROOT="$(find "$TEMP" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  [ -f "$ROOT/skills/$NAME/SKILL.md" ] || { echo "O pacote baixado não tem skills/$NAME/SKILL.md." >&2; exit 1; }
fi

# 2. Skills (eficiencia-plus e painel-plus)
for s in $SKILLS; do
  target="$CLAUDE_DIR/skills/$s"
  if [ -e "$target" ]; then
    if [ -f "$target/SKILL.md" ] && grep -Eq "^name:[[:space:]]*\"?${s}\"?[[:space:]]*$" "$target/SKILL.md"; then
      rm -rf "$target"
    else
      warn "$target já existe e não parece ser do Claude+. Pulei a skill $s para não apagar nada."
      continue
    fi
  fi
  mkdir -p "$(dirname "$target")"
  cp -R "$ROOT/skills/$s" "$target"
  ok "Skill $s instalada em $target"
done

# 3. Subagentes (só substitui arquivos que já são do Claude+)
if [ "$NO_AGENTS" != "1" ]; then
  mkdir -p "$CLAUDE_DIR/agents"
  for a in $AGENTS; do
    dest="$CLAUDE_DIR/agents/$a.md"
    if [ -f "$dest" ] && ! grep -qF "$MARK" "$dest"; then
      warn "$dest já existe e não é do Claude+. Pulei o subagente $a."
      continue
    fi
    cp "$ROOT/agents/$a.md" "$dest"
    ok "Subagente $a em $dest"
  done
fi

# 4. Regra padrão sempre ativa (bloco marcado no CLAUDE.md, idempotente)
strip_block() {
  awk -v b="<!-- claude-plus:inicio" -v e="$END" '
    index($0, b) == 1 { skip = 1; next }
    skip && index($0, e) == 1 { skip = 0; next }
    !skip { print }
  ' "$1"
}

if [ "$NO_ALWAYS_ON" != "1" ]; then
  file="$CLAUDE_DIR/CLAUDE.md"
  mkdir -p "$CLAUDE_DIR"
  tmp="$(mktemp)"
  if [ -f "$file" ]; then
    if [ ! -f "$file.antes-claude-plus.bak" ] && ! grep -q "<!-- claude-plus:inicio" "$file"; then
      cp "$file" "$file.antes-claude-plus.bak"
    fi
    strip_block "$file" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' > "$tmp"
  fi
  {
    if [ -s "$tmp" ]; then cat "$tmp"; printf '\n'; fi
    printf '%s\n' "$BEGIN"
    cat "$ROOT/ativacao/sempre-ativo.md"
    printf '%s\n' "$END"
  } > "$file"
  rm -f "$tmp"
  ok "Regra padrão ativa em $file"
fi

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then PY="$c"; break; fi
done

# 5. settings.json (opcional)
if [ "$SETTINGS" = "1" ]; then
  if [ -n "$PY" ]; then
    "$PY" "$ROOT/scripts/merge_settings.py" "$CLAUDE_DIR/settings.json" "$ROOT/config/settings.json"
  else
    warn "Python 3 não encontrado. Copie à mão para $CLAUDE_DIR/settings.json:"
    cat "$ROOT/config/settings.json" >&2
  fi
fi

# 6. Painel de tokens (gerador em ~/.claude/claude-plus e primeira geração)
if [ "$NO_PAINEL" != "1" ]; then
  PDIR="$CLAUDE_DIR/claude-plus"
  if [ -e "$PDIR" ] && [ ! -f "$PDIR/.claude-plus" ]; then
    warn "$PDIR já existe e não é do Claude+. Pulei o painel."
  else
    mkdir -p "$PDIR"
    cp "$ROOT/painel/gerar_painel.py" "$ROOT/painel/painel_vivo.py" "$ROOT/painel/painel_modelo.html" "$PDIR/"
    printf 'claude-plus\n' > "$PDIR/.claude-plus"
    if [ -n "$PY" ]; then
      CLAUDE_PLUS_HOME="$HOME_DIR" "$PY" "$PDIR/gerar_painel.py" || warn "Não consegui gerar o painel agora; rode /painel-plus depois."
    else
      warn "Python 3 não encontrado: o painel foi copiado, mas só é gerado com Python (/painel-plus)."
    fi
  fi
fi

printf '\n  Pronto! Abra uma sessão nova do Claude Code.\n'
if [ "$SETTINGS" != "1" ]; then
  printf '  Para usar Sonnet como principal, Opus como advisor e Haiku nos subagentes,\n'
  printf '  rode de novo com --settings ou digite /advisor opus numa sessão.\n'
fi
printf '  Painel de tokens: digite /painel-plus no Claude Code (abre o artefato e o modo ao vivo).\n'
printf '  Painel ao vivo direto: python ~/.claude/claude-plus/painel_vivo.py  ->  http://127.0.0.1:47850\n'
printf '  Confira o efeito com /usage e com o painel antes e depois.\n\n'
