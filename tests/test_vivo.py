"""Testa o painel ao vivo: o rastreador (deltas sem contagem dupla) e o servidor (segurança).

Uso:
    python tests/test_vivo.py
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "painel"))
import painel_vivo as V  # noqa: E402

TS = "2026-06-15T15:00:00Z"   # longe da meia-noite em qualquer fuso de teste


def linha(mid: str, usage: dict, modelo: str = "claude-sonnet-5-5") -> str:
    return json.dumps({"type": "assistant", "timestamp": TS, "message": {"id": mid, "model": modelo, "usage": usage,
                       "content": [{"type": "text", "text": "SEGREDO"}]}}) + "\n"


def u(i=0, o=0, cr=0, cw=0, **extra) -> dict:
    return {"input_tokens": i, "output_tokens": o, "cache_read_input_tokens": cr, "cache_creation_input_tokens": cw, **extra}


def soma(eventos, papel=None, campo=None) -> int:
    t = 0
    for e in eventos:
        for p in e["partes"]:
            if papel and p["papel"] != papel:
                continue
            t += p[campo] if campo else sum(p[c] for c in V.CAMPOS)
    return t


def testar_rastreador() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        claude = Path(tmp) / ".claude"
        proj = claude / "projects" / "p"
        proj.mkdir(parents=True)
        sessao = proj / "s.jsonl"
        sessao.write_text(linha("antigo", u(i=10, o=10)), encoding="utf-8")
        r = V.Rastreador(claude)
        r.semear()
        assert r.novos() == [], "o que já existia não pode virar evento"

        with sessao.open("a", encoding="utf-8") as f:
            f.write(linha("m1", u(i=5, o=20, cr=1000)))
            f.write(linha("m1", u(i=5, o=50, cr=1000)))      # mesma resposta, saída maior: só o delta
        ev = r.novos()
        assert soma(ev, campo="saida") == 50 and soma(ev, campo="cache_lido") == 1000 and soma(ev, campo="entrada") == 5, ev

        with sessao.open("a", encoding="utf-8") as f:
            f.write(linha("m1", u(i=5, o=50, cr=1000)))      # repetida igual: nada
        assert r.novos() == []

        meia = linha("m2", u(o=7))
        with sessao.open("a", encoding="utf-8") as f:
            f.write(meia[:25])                                  # linha incompleta
        assert r.novos() == []
        with sessao.open("a", encoding="utf-8") as f:
            f.write(meia[25:])
        assert soma(r.novos(), campo="saida") == 7

        adv = u(o=3, iterations=[{"type": "message", **u(o=3)}, {"type": "advisor_message", "model": "claude-opus-5-5", **u(i=900, o=40)}])
        with sessao.open("a", encoding="utf-8") as f:
            f.write(linha("m3", adv))
        ev = r.novos()
        assert soma(ev, "advisor") == 940 and soma(ev, "principal") == 3, ev

        sub = proj / "s" / "subagents"
        sub.mkdir(parents=True)
        (sub / "agent-1.meta.json").write_text(json.dumps({"agentType": "explorador"}), encoding="utf-8")
        (sub / "agent-1.jsonl").write_text(linha("s1", u(o=11), "claude-haiku-5-5"), encoding="utf-8")
        ev = r.novos()
        assert len(ev) == 1 and ev[0]["sub"] == "explorador" and ev[0]["partes"][0]["familia"] == "haiku", ev
        assert "SEGREDO" not in json.dumps(ev)


def porta_livre() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def pedir(url: str, host: str | None = None, dados: bytes | None = None, origem: str | None = None):
    req = urllib.request.Request(url, data=dados, method="POST" if dados is not None else "GET")
    if host:
        req.add_header("Host", host)
    if origem:
        req.add_header("Origin", origem)
    if dados is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, ""


def testar_servidor() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        porta = porta_livre()
        env = dict(os.environ, CLAUDE_PLUS_HOME=tmp, PYTHONIOENCODING="utf-8")
        proc = subprocess.Popen([sys.executable, str(ROOT / "painel" / "painel_vivo.py"), "--porta", str(porta)], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        base = f"http://127.0.0.1:{porta}"
        try:
            for _ in range(50):
                if V.ja_rodando(porta):
                    break
                time.sleep(.2)
            else:
                raise AssertionError("o servidor não subiu")
            st, corpo = pedir(base + "/")
            assert st == 200 and '"vivo":true' in corpo, "a página precisa vir em modo ao vivo"
            assert pedir(base + "/api/saude", host="evil.example:%d" % porta)[0] == 403, "Host estranho deve dar 403"
            assert pedir(base + "/api/eventos")[0] == 200
            novo = json.dumps({"diario": 1000, "semanal": 5000, "metrica": "sem_cache", "alerta": 80}).encode()
            assert pedir(base + "/api/orcamento", dados=novo)[0] == 403, "POST sem Origin deve dar 403"
            assert pedir(base + "/api/orcamento", dados=novo, origem="http://evil.example")[0] == 403
            st, corpo = pedir(base + "/api/orcamento", dados=novo, origem=base)
            assert st == 200 and json.loads(corpo)["semanal"] == 5000, corpo
            ruim = json.dumps({"diario": "x"}).encode()
            assert pedir(base + "/api/orcamento", dados=ruim, origem=base)[0] == 400
            assert json.loads((Path(tmp) / ".claude" / "claude-plus" / "orcamento.json").read_text())["diario"] == 1000
            assert pedir(base + "/api/parar", dados=b"{}", origem=base)[0] == 200
            proc.wait(timeout=10)
        finally:
            if proc.poll() is None:
                proc.kill()


if __name__ == "__main__":
    testar_rastreador()
    testar_servidor()
    print("Tudo certo: rastreador e servidor ao vivo conferidos.")
