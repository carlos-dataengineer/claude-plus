"""Testa o gerador do painel com registros fictícios numa home de teste.

Uso:
    python tests/test_painel.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GERADOR = ROOT / "painel" / "gerar_painel.py"


def linha(ts: str, mid: str, modelo: str, usage: dict, **extra) -> str:
    d = {"type": "assistant", "timestamp": ts, "requestId": "r-" + mid,
         "message": {"id": mid, "model": modelo, "usage": usage, "content": [{"type": "text", "text": "SEGREDO-NAO-VAZAR"}]}}
    d.update(extra)
    return json.dumps(d)


def main() -> None:
    hoje = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT10:00:00Z")
    antigo = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).strftime("%Y-%m-%dT10:00:00Z")
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        proj = home / ".claude" / "projects" / "C--projeto-secreto"
        sub = proj / "sessao-1" / "subagents"
        sub.mkdir(parents=True)
        u_exec = {"input_tokens": 10, "output_tokens": 100, "cache_read_input_tokens": 900, "cache_creation_input_tokens": 90}
        u_adv = {"input_tokens": 10, "output_tokens": 50, "cache_read_input_tokens": 1000, "cache_creation_input_tokens": 0,
                 "iterations": [
                     {"type": "message", "input_tokens": 10, "output_tokens": 50, "cache_read_input_tokens": 1000, "cache_creation_input_tokens": 0},
                     {"type": "advisor_message", "model": "claude-opus-5-5", "input_tokens": 2000, "output_tokens": 300,
                      "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}]}
        (proj / "sessao-1.jsonl").write_text("\n".join([
            linha(hoje, "m1", "claude-sonnet-5-5", u_exec),
            linha(hoje, "m1", "claude-sonnet-5-5", u_exec),          # repetida: conta uma vez
            linha(hoje, "m2", "claude-sonnet-5-5", u_adv),
            linha(antigo, "m0", "claude-opus-5-5", u_exec),          # fora do período
            "linha quebrada {",
        ]) + "\n", encoding="utf-8")
        (sub / "agent-x.jsonl").write_text(linha(hoje, "s1", "claude-haiku-5-5", u_exec, isSidechain=True) + "\n", encoding="utf-8")
        (sub / "agent-x.meta.json").write_text(json.dumps({"agentType": "explorador", "model": "claude-haiku-5-5", "description": "SEGREDO-NAO-VAZAR"}), encoding="utf-8")
        agents = home / ".claude" / "agents"
        agents.mkdir(parents=True)
        (agents / "meu.md").write_text("---\nname: meu\ndescription: x\n---\nOi\n", encoding="utf-8")
        (agents / "explorador.md").write_text("---\nname: explorador\ndescription: x\nmodel: haiku\n---\n<!-- claude-plus -->\n", encoding="utf-8")
        (home / ".claude" / "settings.json").write_text(json.dumps({"model": "sonnet", "advisorModel": "opus", "env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku"}}), encoding="utf-8")

        env = dict(os.environ, CLAUDE_PLUS_HOME=str(home), PYTHONIOENCODING="utf-8")
        saida = home / "painel.html"
        subprocess.run([sys.executable, str(GERADOR), "--saida", str(saida)], check=True, env=env)
        art = home / "art.html"
        subprocess.run([sys.executable, str(GERADOR), "--artefato", "--saida", str(art)], check=True, env=env)

        html = saida.read_text(encoding="utf-8")
        assert html.startswith("<!doctype html>"), "versão local precisa de documento completo"
        assert not art.read_text(encoding="utf-8").lstrip().lower().startswith("<!doctype"), "versão artefato não leva <!doctype>"
        assert "SEGREDO-NAO-VAZAR" not in html and "projeto-secreto" not in html, "texto ou nome de projeto vazou"
        dados = json.loads(re.search(r"const DADOS = (\{.*?\});\n", html, re.S).group(1))
        u = dados["uso"]
        assert u["sessoes"] == 1, u["sessoes"]
        pp = u["por_papel"]
        assert pp["principal"] == {"entrada": 20, "saida": 150, "cache_lido": 1900, "cache_gravado": 90}, pp["principal"]
        assert pp["advisor"] == {"entrada": 2000, "saida": 300, "cache_lido": 0, "cache_gravado": 0}, pp["advisor"]
        assert pp["subagente"]["saida"] == 100, pp["subagente"]
        assert u["advisor"]["chamadas"] == 1 and u["advisor"]["modelos"] == {"opus": 1}, u["advisor"]
        assert u["subagentes"][0]["tipo"] == "explorador" and u["subagentes"][0]["modelos"] == {"haiku": 1}, u["subagentes"]
        assert u["papel_modelo"]["principal"] == {"sonnet": 2160}, u["papel_modelo"]
        c = dados["config"]
        assert c["model"] == "sonnet" and c["subagent_env"] == "haiku", c
        assert {a["nome"]: a["modelo"] for a in c["agentes"]} == {"explorador": "haiku", "meu": None}, c["agentes"]
    print("Tudo certo: painel gerado e conferido com dados fictícios.")


def regressao_pasta_instalada() -> None:
    """Na pasta instalada, gerar duas vezes não pode sobrescrever o modelo (bug da 1.3.0)."""
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        pasta = home / ".claude" / "claude-plus"
        pasta.mkdir(parents=True)
        for nome in ("gerar_painel.py", "painel_modelo.html"):
            shutil.copy(ROOT / "painel" / nome, pasta / nome)
        env = dict(os.environ, CLAUDE_PLUS_HOME=str(home), PYTHONIOENCODING="utf-8")
        subprocess.run([sys.executable, str(pasta / "gerar_painel.py")], check=True, env=env, capture_output=True)
        subprocess.run([sys.executable, str(pasta / "gerar_painel.py"), "--dias", "7"], check=True, env=env, capture_output=True)
        assert "/*__DADOS__*/null" in (pasta / "painel_modelo.html").read_text(encoding="utf-8"), "o modelo foi sobrescrito"
        assert '"dias":7' in (pasta / "painel.html").read_text(encoding="utf-8"), "a segunda geração repetiu a foto antiga"
    print("Tudo certo: gerar de novo na pasta instalada traz dados novos.")


if __name__ == "__main__":
    main()
    regressao_pasta_instalada()
