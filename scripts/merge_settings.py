"""Aplica (ou retira) os ajustes do Claude+ num settings.json do Claude Code.

Uso:
    python3 merge_settings.py <settings.json> <config/settings.json>            # aplica
    python3 merge_settings.py <settings.json> <config/settings.json> --remove   # retira

Aplicar: faz backup (<arquivo>.antes-claude-plus.bak, só na primeira vez), mantém
tudo o que já existe e grava as chaves do Claude+ (hoje só "model": "opus").
Também retira as chaves da v1 (advisorModel "opus" e env.CLAUDE_CODE_SUBAGENT_MODEL
"haiku"), com backup próprio (<arquivo>.antes-claude-plus-2.0.bak).
Retirar: apaga as chaves do Claude+ (atuais e da v1) só se ainda tiverem o valor que ele gravou.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path


def carregar(p: Path) -> dict:
    if not p.is_file():
        return {}
    texto = p.read_text(encoding="utf-8-sig").strip()
    if not texto:
        return {}
    dados = json.loads(texto)
    if not isinstance(dados, dict):
        raise SystemExit(f"{p} não é um objeto JSON; nada foi alterado.")
    return dados


def gravar(p: Path, dados: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# Chaves que versões anteriores do Claude+ gravavam: (chave, valor). Saem na instalação e na remoção.
LEGADO = [("advisorModel", "opus"), ("env.CLAUDE_CODE_SUBAGENT_MODEL", "haiku")]


def tirar(atual: dict, chave: str, valor) -> bool:
    if chave.startswith("env."):
        env = atual.get("env")
        k = chave[4:]
        if isinstance(env, dict) and env.get(k) == valor:
            del env[k]
            if not env:
                del atual["env"]
            return True
        return False
    if atual.get(chave) == valor:
        del atual[chave]
        return True
    return False


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    alvo, modelo = Path(sys.argv[1]), Path(sys.argv[2])
    remover = "--remove" in sys.argv[3:]
    nosso = carregar(modelo)
    atual = carregar(alvo)

    if remover:
        if not alvo.is_file():
            return
        mudou = False
        for chave, valor in list(nosso.items()) + LEGADO + [("model", "sonnet")]:
            if chave != "env":
                mudou = tirar(atual, chave, valor) or mudou
        if mudou:
            if atual:
                gravar(alvo, atual)
            else:
                alvo.unlink()
            print(f"  ok Ajustes do Claude+ retirados de {alvo}")
        return

    backup = alvo.with_name(alvo.name + ".antes-claude-plus.bak")
    if alvo.is_file() and not backup.exists():
        shutil.copy2(alvo, backup)
    if any(tirar(dict(json.loads(json.dumps(atual))), c, v) for c, v in LEGADO):
        backup2 = alvo.with_name(alvo.name + ".antes-claude-plus-2.0.bak")
        if not backup2.exists():
            shutil.copy2(alvo, backup2)
        for c, v in LEGADO:
            tirar(atual, c, v)
    for chave, valor in nosso.items():
        if chave == "env":
            env = atual.get("env")
            if not isinstance(env, dict):
                env = {}
            env.update(valor)
            atual["env"] = env
        else:
            atual[chave] = valor
    gravar(alvo, atual)
    print(f"  ok Settings ajustado em {alvo} (model opus; chaves antigas do Claude+ retiradas)")


if __name__ == "__main__":
    main()
