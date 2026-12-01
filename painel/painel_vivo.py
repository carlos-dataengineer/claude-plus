"""Painel Claude+ ao vivo: servidor local que acompanha o uso do Claude Code em tempo real.

Uso:
    python painel_vivo.py                 # http://127.0.0.1:47850
    python painel_vivo.py --porta 47851
    python painel_vivo.py --parar         # encerra um servidor já rodando

Acompanha os registros em ~/.claude/projects enquanto são escritos e entrega ao
painel, a cada consulta, só os tokens novos (cada resposta contada uma vez).
Escuta apenas em 127.0.0.1, recusa pedidos com Host diferente (proteção contra
DNS rebinding), não envia cabeçalhos CORS e só grava ~/.claude/claude-plus/orcamento.json.
Usa só a biblioteca padrão do Python.
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gerar_painel as G  # noqa: E402

PORTA = 47850
CAMPOS = G.CAMPOS


class Rastreador:
    """Lê só o que foi acrescentado aos .jsonl e devolve deltas de uso por resposta."""

    def __init__(self, claude: Path):
        self.claude = claude
        self.projetos = claude / "projects"
        self.offsets: dict = {}      # arquivo -> bytes já lidos
        self.restos: dict = {}       # arquivo -> linha incompleta guardada
        self.vistos: dict = {}       # id da resposta -> {(papel, familia): campos}
        self.tipos_sub: dict = {}    # arquivo de subagente -> tipo
        self.ultima_varredura = 0.0
        self.lock = threading.Lock()

    def _arquivos(self):
        if not self.projetos.is_dir():
            return []
        limite = time.time() - 2 * 86400
        arqs = []
        for p in self.projetos.glob("*/*.jsonl"):
            try:
                if p.stat().st_mtime >= limite:
                    arqs.append((p, "principal"))
                    sub = p.with_suffix("") / "subagents"
                    if sub.is_dir():
                        arqs.extend((s, "subagente") for s in sub.glob("*.jsonl"))
            except OSError:
                continue
        return arqs

    def _tipo_sub(self, arq: Path) -> str:
        if arq not in self.tipos_sub:
            tipo = "subagente"
            meta = arq.with_name(arq.name[:-len(".jsonl")] + ".meta.json")
            try:
                tipo = str(json.loads(meta.read_text(encoding="utf-8")).get("agentType") or tipo)[:60]
            except (OSError, ValueError):
                pass
            self.tipos_sub[arq] = tipo
        return self.tipos_sub[arq]

    def semear(self) -> None:
        """Marca tudo o que já existe como visto, sem gerar eventos (o painel já tem a foto)."""
        with self.lock:
            for arq, papel in self._arquivos():
                self._ler(arq, papel, emitir=False)
            self.ultima_varredura = time.time()

    def novos(self) -> list:
        """Eventos novos desde a última chamada."""
        with self.lock:
            eventos = []
            for arq, papel in self._arquivos():
                eventos.extend(self._ler(arq, papel, emitir=True))
            self.ultima_varredura = time.time()
            return eventos

    def _ler(self, arq: Path, papel: str, emitir: bool) -> list:
        try:
            tam = arq.stat().st_size
        except OSError:
            return []
        ini = self.offsets.get(arq, 0)
        if tam < ini:          # arquivo truncado ou trocado: recomeça
            ini = 0
            self.restos.pop(arq, None)
        if tam == ini:
            return []
        try:
            with arq.open("rb") as f:
                f.seek(ini)
                bloco = f.read(tam - ini)
        except OSError:
            return []
        texto = self.restos.pop(arq, b"") + bloco
        corte = texto.rfind(b"\n")
        if corte < 0:          # nenhuma linha completa ainda
            self.restos[arq] = texto
            self.offsets[arq] = tam
            return []
        completo, resto = texto[:corte + 1], texto[corte + 1:]
        if resto:
            self.restos[arq] = resto
        self.offsets[arq] = tam
        saida = []
        for linha in completo.decode("utf-8", errors="replace").splitlines():
            if '"usage"' not in linha:
                continue
            ev = self._processar(linha, papel, arq, emitir)
            if ev:
                saida.append(ev)
        return saida

    def _processar(self, linha: str, papel: str, arq: Path, emitir: bool):
        try:
            d = json.loads(linha)
        except ValueError:
            return None
        m = d.get("message")
        if not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
            return None
        chave = m.get("id") or d.get("requestId") or d.get("uuid")
        anteriores = self.vistos.setdefault(chave, {})
        partes = []
        for p_papel, fam, campos in G.partes_uso(m.get("model"), m["usage"], papel):
            ant = anteriores.get((p_papel, fam), {c: 0 for c in CAMPOS})
            delta = {c: max(0, campos[c] - ant.get(c, 0)) for c in CAMPOS}
            anteriores[(p_papel, fam)] = {c: max(campos[c], ant.get(c, 0)) for c in CAMPOS}
            if sum(delta.values()):
                partes.append({"papel": p_papel, "familia": fam, **delta})
        if not emitir or not partes:
            return None
        ts = str(d.get("timestamp") or "")
        ld = G.local_dt(ts)
        return {
            "ts": ts,
            "dia": ld.strftime("%Y-%m-%d") if ld else None,
            "hora": ld.hour if ld else None,
            "semana": ld.weekday() if ld else None,
            "sub": self._tipo_sub(arq) if papel == "subagente" else None,
            "partes": partes,
        }


def criar_handler(rastreador: Rastreador, claude: Path, porta: int, dias: int):
    hosts = {f"127.0.0.1:{porta}", f"localhost:{porta}"}
    origens = {f"http://{h}" for h in hosts}
    trava_pagina = threading.Lock()

    def pagina() -> bytes:
        # Gera na hora: a foto já inclui tudo até aqui, então descarta os eventos pendentes
        # antes de ler (senão eles entrariam duas vezes: na foto e na próxima consulta).
        with trava_pagina:
            rastreador.novos()
            dados = {
                "versao": G.VERSAO,
                "gerado_em": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
                "dias": dias,
                "uso": G.coletar(claude, dias),
                "config": G.ler_config(claude),
                "vivo": True,
            }
            return G.montar(dados, artefato=False).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        server_version = "ClaudePlusPainel"

        def log_message(self, *a):  # silencioso
            pass

        def _host_ok(self) -> bool:
            if self.headers.get("Host", "") not in hosts:
                self._enviar(403, b"Host nao permitido", "text/plain")
                return False
            return True

        def _enviar(self, codigo: int, corpo: bytes, tipo: str) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, obj, codigo: int = 200) -> None:
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json")

        def do_GET(self):
            if not self._host_ok():
                return
            rota = self.path.split("?")[0]
            if rota in ("/", "/index.html"):
                self._enviar(200, pagina(), "text/html")
            elif rota == "/api/saude":
                self._json({"ok": True, "app": "claude-plus-painel", "versao": G.VERSAO})
            elif rota == "/api/eventos":
                self._json({"agora": time.time(), "eventos": rastreador.novos()})
            elif rota == "/api/orcamento":
                self._json(G.ler_orcamento(claude))
            else:
                self._enviar(404, b"nao encontrado", "text/plain")

        def do_POST(self):
            if not self._host_ok():
                return
            if self.headers.get("Origin") not in origens:
                self._enviar(403, b"Origem nao permitida", "text/plain")
                return
            rota = self.path.split("?")[0]
            if rota == "/api/parar":
                self._json({"ok": True})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            if rota != "/api/orcamento":
                self._enviar(404, b"nao encontrado", "text/plain")
                return
            try:
                tam = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                tam = 0
            if tam <= 0 or tam > 2048:
                self._enviar(413, b"corpo invalido", "text/plain")
                return
            try:
                d = json.loads(self.rfile.read(tam).decode("utf-8"))
                novo = dict(G.ORCAMENTO_PADRAO)
                for k in ("diario", "semanal", "alerta"):
                    v = d.get(k, novo[k])
                    if not isinstance(v, (int, float)) or v < 0 or v > 1e13:
                        raise ValueError(k)
                    novo[k] = int(v)
                if d.get("metrica", "sem_cache") not in ("sem_cache", "total", "saida"):
                    raise ValueError("metrica")
                novo["metrica"] = d.get("metrica", "sem_cache")
            except (ValueError, AttributeError):
                self._enviar(400, b"valores invalidos", "text/plain")
                return
            destino = claude / "claude-plus" / "orcamento.json"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(json.dumps(novo, indent=2), encoding="utf-8")
            self._json(novo)

    return Handler


def ja_rodando(porta: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/saude", timeout=1.5) as r:
            return json.loads(r.read().decode("utf-8")).get("app") == "claude-plus-painel"
    except Exception:
        return False


def parar(porta: int) -> None:
    req = urllib.request.Request(f"http://127.0.0.1:{porta}/api/parar", data=b"{}", method="POST",
                                 headers={"Origin": f"http://127.0.0.1:{porta}", "Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=2)
        print(f"  ok Painel ao vivo encerrado (porta {porta}).")
    except Exception:
        print(f"  Nenhum painel ao vivo respondeu na porta {porta}.")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Painel Claude+ ao vivo (servidor local).")
    ap.add_argument("--porta", type=int, default=PORTA)
    ap.add_argument("--dias", type=int, default=30)
    ap.add_argument("--parar", action="store_true")
    args = ap.parse_args()
    url = f"http://127.0.0.1:{args.porta}/"
    if args.parar:
        parar(args.porta)
        return
    if ja_rodando(args.porta):
        print(f"  ok Painel ao vivo já está rodando: {url}")
        return
    claude = G.home_claude()
    rastreador = Rastreador(claude)
    rastreador.semear()
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", args.porta), criar_handler(rastreador, claude, args.porta, args.dias))
    except OSError:
        raise SystemExit(f"A porta {args.porta} está ocupada por outro programa. Use --porta com outro número.")
    print(f"  ok Painel ao vivo em {url} (Ctrl+C ou --parar para encerrar)", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
