"""Aplica (ou retira) os ajustes do Claude+ num settings.json do Claude Code.

Uso:
    python3 merge_settings.py <settings.json> <config/settings.json>            # aplica
    python3 merge_settings.py <settings.json> <config/settings.json> --remove   # retira

Aplicar: faz backup (<arquivo>.antes-claude-plus.bak, só na primeira vez), mantém
tudo o que já existe e só grava as chaves do Claude+ (model, advisorModel e
env.CLAUDE_CODE_SUBAGENT_MODEL).
Retirar: apaga essas chaves apenas se ainda tiverem o valor que o Claude+ gravou.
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
        for chave, valor in nosso.items():
            if chave == "env":
                env = atual.get("env")
                if isinstance(env, dict):
                    for k, v in valor.items():
                        if env.get(k) == v:
                            del env[k]
                            mudou = True
                    if not env:
                        del atual["env"]
            elif atual.get(chave) == valor:
                del atual[chave]
                mudou = True
        if mudou:
            gravar(alvo, atual)
            print(f"  ok Ajustes do Claude+ retirados de {alvo}")
        return

    backup = alvo.with_name(alvo.name + ".antes-claude-plus.bak")
    if alvo.is_file() and not backup.exists():
        shutil.copy2(alvo, backup)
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
    print(f"  ok Settings ajustado em {alvo} (model sonnet, advisorModel opus, subagentes haiku)")


if __name__ == "__main__":
    main()
