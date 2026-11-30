"""Valida a estrutura do repositório Claude+.

Uso:
    python tests/validate_repo.py

Termos que nunca podem aparecer (dados privados) vão na variável
CLAUDE_PLUS_PROIBIDOS, separados por vírgula.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOME = "eficiencia-plus"
SKILL = ROOT / "skills" / NOME
AGENTES = {"explorador": "haiku", "executor-testes": "haiku", "revisor": "sonnet"}
MARCA = "<!-- claude-plus -->"
erros: list[str] = []


def falha(msg: str) -> None:
    erros.append(msg)


def ler(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def frontmatter(texto: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return {}
    dados: dict[str, str] = {}
    for linha in m.group(1).splitlines():
        if linha and not linha.startswith(" ") and ":" in linha:
            chave, valor = linha.split(":", 1)
            dados[chave.strip()] = valor.strip().strip('"')
    return dados


# 1. Arquivos obrigatórios ---------------------------------------------------
obrigatorios = [
    "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md",
    "VERSION", ".gitattributes", ".gitignore",
    "install.ps1", "install.sh", "uninstall.ps1", "uninstall.sh",
    "scripts/merge_settings.py", "config/settings.json", "ativacao/sempre-ativo.md",
    ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "hooks/hooks.json",
    f"skills/{NOME}/SKILL.md",
] + [f"agents/{a}.md" for a in AGENTES]
for rel in obrigatorios:
    if not (ROOT / rel).is_file():
        falha(f"Falta o arquivo {rel}")

# 2. SKILL.md ----------------------------------------------------------------
skill_md = ler(SKILL / "SKILL.md")
fm = frontmatter(skill_md)
nome = fm.get("name", "")
if nome != NOME:
    falha(f"SKILL.md: 'name' precisa ser {NOME} (igual ao nome da pasta)")
if not re.fullmatch(r"[a-z0-9-]{1,64}", nome):
    falha("SKILL.md: 'name' só com minúsculas, números e hífen (até 64)")
if "claude" in nome or "anthropic" in nome:
    falha("SKILL.md: 'name' não pode conter palavras reservadas (claude, anthropic)")
desc = fm.get("description", "")
if not desc:
    falha("SKILL.md: falta 'description'")
if len(desc) > 1024:
    falha(f"SKILL.md: 'description' tem {len(desc)} caracteres (máximo 1024)")
if "<" in desc or ">" in desc:
    falha("SKILL.md: 'description' não pode ter < ou >")
if len(skill_md.splitlines()) >= 500:
    falha("SKILL.md: precisa ter menos de 500 linhas")

# 3. Subagentes --------------------------------------------------------------
for agente, modelo in AGENTES.items():
    p = ROOT / "agents" / f"{agente}.md"
    if not p.is_file():
        continue
    texto = ler(p)
    afm = frontmatter(texto)
    if afm.get("name") != agente:
        falha(f"agents/{agente}.md: 'name' precisa ser {agente}")
    if not afm.get("description"):
        falha(f"agents/{agente}.md: falta 'description'")
    if afm.get("model") != modelo:
        falha(f"agents/{agente}.md: 'model' precisa ser {modelo}")
    if MARCA not in texto:
        falha(f"agents/{agente}.md: falta a marca {MARCA} (o instalador usa para reconhecer o arquivo)")
    if agente in ("explorador", "executor-testes") and re.search(r"^tools:.*\b(Edit|Write)\b", texto, re.M):
        falha(f"agents/{agente}.md: subagente de leitura não pode ter Edit ou Write")

# 4. Versões coerentes -------------------------------------------------------
versao = ler(ROOT / "VERSION").strip()
if not re.fullmatch(r"\d+\.\d+\.\d+", versao):
    falha(f"VERSION inválida: {versao!r}")
m = re.search(r"^\s+version:\s*\"?([\d.]+)\"?\s*$", skill_md, re.M)
if not m or m.group(1) != versao:
    falha("SKILL.md: metadata.version difere de VERSION")
if f"## [{versao}]" not in ler(ROOT / "CHANGELOG.md"):
    falha(f"CHANGELOG.md não tem a seção [{versao}]")

# 5. JSON: plugin, marketplace, gancho e settings ----------------------------
try:
    plugin = json.loads(ler(ROOT / ".claude-plugin/plugin.json"))
    market = json.loads(ler(ROOT / ".claude-plugin/marketplace.json"))
    hooks = json.loads(ler(ROOT / "hooks/hooks.json"))
    settings = json.loads(ler(ROOT / "config/settings.json"))
except json.JSONDecodeError as e:
    falha(f"JSON inválido: {e}")
else:
    if plugin.get("name") != "claude-plus":
        falha("plugin.json: name precisa ser claude-plus")
    if plugin.get("version") != versao:
        falha("plugin.json: version difere de VERSION")
    plugins = market.get("plugins", [])
    if not plugins or plugins[0].get("name") != "claude-plus":
        falha("marketplace.json: precisa listar o plugin claude-plus")
    elif plugins[0].get("version") != versao or market.get("metadata", {}).get("version") != versao:
        falha("marketplace.json: versões diferem de VERSION")
    comandos = [
        h.get("command", "")
        for grupo in hooks.get("hooks", {}).get("SessionStart", [])
        for h in grupo.get("hooks", [])
    ]
    if not any("ativacao/sempre-ativo.md" in c for c in comandos):
        falha("hooks.json: o SessionStart precisa imprimir ativacao/sempre-ativo.md")
    esperado = {"model": "sonnet", "advisorModel": "opus", "env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku"}}
    if settings != esperado:
        falha("config/settings.json mudou: atualize também uninstall.sh e uninstall.ps1, que retiram essas chaves")
    if "CLAUDE_CODE_SUBAGENT_MODEL_FORCE" in json.dumps(settings):
        falha("config/settings.json: não use FORCE (derrubaria o revisor sonnet para haiku)")

# 6. Instaladores ------------------------------------------------------------
for nome_arq in ("install.ps1", "uninstall.ps1"):
    dados = (ROOT / nome_arq).read_bytes()
    if dados.startswith(b"\xef\xbb\xbf"):
        falha(f"{nome_arq}: não pode ter BOM")
    try:
        dados.decode("ascii")
    except UnicodeDecodeError:
        falha(f"{nome_arq}: precisa ser ASCII puro (PowerShell 5.1 e irm | iex)")

inicio = "<!-- claude-plus:inicio"
fim = "<!-- claude-plus:fim -->"
for nome_arq in ("install.ps1", "install.sh", "uninstall.ps1", "uninstall.sh"):
    texto = ler(ROOT / nome_arq)
    if fim not in texto or inicio not in texto and "claude-plus:inicio" not in texto:
        falha(f"{nome_arq}: marcadores do bloco sempre ativo ausentes")
    if MARCA not in texto:
        falha(f"{nome_arq}: precisa usar a marca {MARCA} dos subagentes")
marcador_ps1 = re.search(r"\$Begin = '([^']+)'", ler(ROOT / "install.ps1"))
marcador_sh = re.search(r'BEGIN="([^"]+)"', ler(ROOT / "install.sh"))
if not (marcador_ps1 and marcador_sh and marcador_ps1.group(1) == marcador_sh.group(1)):
    falha("install.ps1 e install.sh precisam usar o mesmo marcador de início")

# 7. Ativação curta e coerente -----------------------------------------------
bloco = ler(ROOT / "ativacao/sempre-ativo.md")
if len(bloco) > 2500:
    falha(f"sempre-ativo.md tem {len(bloco)} caracteres; mantenha abaixo de 2500")
if NOME not in bloco:
    falha(f"sempre-ativo.md precisa citar a skill {NOME}")
for agente in AGENTES:
    if agente not in bloco:
        falha(f"sempre-ativo.md precisa citar o subagente {agente}")

# 8. Links locais do README e docs -------------------------------------------
for doc in ("README.md", "CONTRIBUTING.md", "SECURITY.md"):
    base = (ROOT / doc).parent
    for alvo in re.findall(r"\]\(([^)#\s]+)\)", ler(ROOT / doc)):
        if re.match(r"[a-z]+:", alvo):
            continue
        if not (base / alvo).exists():
            falha(f"{doc}: link quebrado {alvo}")

# 9. Termos privados ---------------------------------------------------------
proibidos = [t.strip().lower() for t in os.environ.get("CLAUDE_PLUS_PROIBIDOS", "").split(",") if t.strip()]
if proibidos:
    for arq in ROOT.rglob("*"):
        if not arq.is_file() or ".git" in arq.parts or arq.suffix in {".png", ".zip"}:
            continue
        try:
            texto = arq.read_text(encoding="utf-8").lower()
        except UnicodeDecodeError:
            continue
        for termo in proibidos:
            if re.search(rf"\b{re.escape(termo)}\b", texto):
                falha(f"{arq.relative_to(ROOT)}: contém termo privado '{termo}'")

if erros:
    print("Problemas encontrados:")
    for e in erros:
        print(f"  - {e}")
    sys.exit(1)
print(f"Tudo certo: Claude+ {versao} validado.")
