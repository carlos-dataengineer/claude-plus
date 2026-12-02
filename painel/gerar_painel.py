"""Gera o painel de tokens do Claude+ a partir do uso real do Claude Code.

Uso:
    python gerar_painel.py                      # grava ~/.claude/claude-plus/painel.html
    python gerar_painel.py --artefato           # grava painel-artefato.html (para publicar como artefato)
    python gerar_painel.py --dias 7 --saida X   # outro período e outro arquivo

Lê os registros de sessão em ~/.claude/projects (inclusive os de subagentes) e
soma, por modelo, papel (principal, subagente, advisor) e dia: tokens de
entrada, de saída, lidos do cache e gravados no cache. Lê também a
configuração atual (settings.json, subagentes, bloco no CLAUDE.md).

Privacidade: só números, nomes de modelo, datas e tipos de subagente entram no
painel. O texto das conversas, nomes de projeto, caminhos e descrições de
tarefas nunca são lidos para o painel.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

VERSAO = "2.0.1"
AQUI = Path(__file__).resolve().parent
CAMPOS = ("entrada", "saida", "cache_lido", "cache_gravado")


def home_claude() -> Path:
    base = os.environ.get("CLAUDE_PLUS_HOME")
    return (Path(base) if base else Path.home()) / ".claude"


def familia(modelo: str | None) -> str:
    m = (modelo or "").lower()
    for nome in ("fable", "opus", "sonnet", "haiku"):
        if nome in m:
            return nome
    return "outro"


def vazio() -> dict:
    return {c: 0 for c in CAMPOS}


def somar(alvo: dict, u: dict) -> None:
    alvo["entrada"] += int(u.get("input_tokens") or 0)
    alvo["saida"] += int(u.get("output_tokens") or 0)
    alvo["cache_lido"] += int(u.get("cache_read_input_tokens") or 0)
    alvo["cache_gravado"] += int(u.get("cache_creation_input_tokens") or 0)


def total(d: dict) -> int:
    return sum(d.get(c, 0) for c in CAMPOS)


def local_dt(ts: str):
    """Timestamp ISO em UTC (com Z) -> datetime no fuso local. Funciona no Python 3.8+."""
    if not ts:
        return None
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")[:32]).astimezone()
    except ValueError:
        try:
            return dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone()
        except ValueError:
            return None


def partes_uso(modelo: str | None, u: dict, papel: str) -> list:
    """Quebra o usage de uma resposta em partes (papel, família, campos). O advisor vem em iterations."""
    iteracoes = u.get("iterations") if isinstance(u.get("iterations"), list) else None
    saida = []
    for it in iteracoes or [dict(u, type="message")]:
        if not isinstance(it, dict):
            continue
        eh_advisor = str(it.get("type", "")).startswith("advisor")
        saida.append(("advisor" if eh_advisor else papel, familia(it.get("model") if eh_advisor else modelo), _u(it)))
    return saida


def ler_mensagens(arquivo: Path, desde: str) -> dict:
    """Devolve {id_mensagem: (timestamp, modelo, usage)} sem repetições."""
    msgs: dict = {}
    try:
        with arquivo.open(encoding="utf-8", errors="replace") as f:
            for linha in f:
                if '"usage"' not in linha:
                    continue
                try:
                    d = json.loads(linha)
                except ValueError:
                    continue
                m = d.get("message")
                if not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
                    continue
                ts = str(d.get("timestamp") or "")
                if ts and ts < desde:
                    continue
                chave = m.get("id") or d.get("requestId") or d.get("uuid")
                atual = msgs.get(chave)
                u = m["usage"]
                if atual is None or int(u.get("output_tokens") or 0) >= int(atual[2].get("output_tokens") or 0):
                    msgs[chave] = (ts, m.get("model"), u)
    except OSError:
        pass
    return msgs


def coletar(claude: Path, dias: int) -> dict:
    agora = dt.datetime.now(dt.timezone.utc)
    desde_dt = agora - dt.timedelta(days=dias)
    desde = desde_dt.strftime("%Y-%m-%dT%H:%M:%S")
    projetos = claude / "projects"

    por_papel = {p: vazio() for p in ("principal", "subagente", "advisor")}
    papel_modelo: dict = {p: defaultdict(int) for p in por_papel}
    por_modelo: dict = defaultdict(lambda: {**vazio(), "mensagens": 0})
    por_dia: dict = defaultdict(lambda: defaultdict(int))
    tipos_dia: dict = defaultdict(vazio)
    calor = [[0] * 24 for _ in range(7)]       # dia da semana (0 = segunda) x hora local, total
    calor_sc = [[0] * 24 for _ in range(7)]    # idem, sem cache lido
    dia_hoje = dt.datetime.now().astimezone().strftime("%Y-%m-%d")
    hoje_resp = {p: defaultdict(int) for p in ("principal", "subagente", "advisor")}   # respostas de hoje por papel e família
    cache_dia: dict = defaultdict(vazio)
    sub_tipos: dict = defaultdict(lambda: {"chamadas": 0, "tokens": 0, "modelos": defaultdict(int)})
    advisor = {"chamadas": 0, "entrada": 0, "saida": 0, "modelos": defaultdict(int)}
    sessoes = []
    mensagens = 0

    if not projetos.is_dir():
        arquivos = []
    else:
        limite = desde_dt.timestamp()
        arquivos = [p for p in projetos.glob("*/*.jsonl") if p.stat().st_mtime >= limite]

    for sessao in arquivos:
        s = {"dia": None, "tokens": 0, "principal": vazio(), "subagentes": 0,
             "tokens_sub": 0, "advisor": 0, "modelo": defaultdict(int)}

        def registrar(msgs: dict, papel: str, tipo_sub: str | None = None) -> None:
            nonlocal mensagens
            for ts, modelo, u in msgs.values():
                ld = local_dt(ts)
                dia = ld.strftime("%Y-%m-%d") if ld else None
                if dia and (s["dia"] is None or dia < s["dia"]):
                    s["dia"] = dia
                iteracoes = u.get("iterations") if isinstance(u.get("iterations"), list) else None
                partes = iteracoes or [dict(u, type="message")]
                for it in partes:
                    if not isinstance(it, dict):
                        continue
                    eh_advisor = str(it.get("type", "")).startswith("advisor")
                    mod = it.get("model") if eh_advisor else modelo
                    alvo_papel = "advisor" if eh_advisor else papel
                    somar(por_papel[alvo_papel], it)
                    fm = familia(mod)
                    papel_modelo[alvo_papel][fm] += total(_u(it))
                    if dia == dia_hoje:
                        hoje_resp[alvo_papel][fm] += 1
                    somar(por_modelo[fm], it)
                    t = total(_u(it))
                    if dia:
                        por_dia[dia][fm] += t
                        somar(tipos_dia[dia], it)
                        calor[ld.weekday()][ld.hour] += t
                        calor_sc[ld.weekday()][ld.hour] += t - int(it.get("cache_read_input_tokens") or 0)
                    s["tokens"] += t
                    s["modelo"][fm] += t
                    if eh_advisor:
                        advisor["chamadas"] += 1
                        advisor["entrada"] += int(it.get("input_tokens") or 0) + int(it.get("cache_read_input_tokens") or 0)
                        advisor["saida"] += int(it.get("output_tokens") or 0)
                        advisor["modelos"][fm] += 1
                        s["advisor"] += 1
                    elif papel == "principal":
                        somar(s["principal"], it)
                        if dia:
                            somar(cache_dia[dia], it)
                    else:
                        s["tokens_sub"] += t
                        if tipo_sub:
                            sub_tipos[tipo_sub]["tokens"] += t
                por_modelo[familia(modelo)]["mensagens"] += 1
                mensagens += 1

        registrar(ler_mensagens(sessao, desde), "principal")

        pasta_sub = sessao.with_suffix("") / "subagents"
        if pasta_sub.is_dir():
            for arq in pasta_sub.glob("*.jsonl"):
                tipo = "desconhecido"
                modelo_meta = None
                meta = arq.with_name(arq.name[:-len(".jsonl")] + ".meta.json")
                if meta.is_file():
                    try:
                        md = json.loads(meta.read_text(encoding="utf-8"))
                        tipo = str(md.get("agentType") or tipo)[:60]
                        modelo_meta = md.get("model")
                    except (OSError, ValueError):
                        pass
                msgs = ler_mensagens(arq, desde)
                if not msgs:
                    continue
                s["subagentes"] += 1
                sub_tipos[tipo]["chamadas"] += 1
                mod = modelo_meta or next(iter(msgs.values()))[1]
                sub_tipos[tipo]["modelos"][familia(mod)] += 1
                registrar(msgs, "subagente", tipo)

        if s["tokens"] > 0:
            p = s["principal"]
            base = p["entrada"] + p["cache_lido"] + p["cache_gravado"]
            sessoes.append({
                "dia": s["dia"],
                "tokens": s["tokens"],
                "cache": round(p["cache_lido"] / base, 4) if base else 0,
                "subagentes": s["subagentes"],
                "tokens_sub": s["tokens_sub"],
                "advisor": s["advisor"],
                "modelo": max(s["modelo"], key=s["modelo"].get) if s["modelo"] else "outro",
            })

    sessoes.sort(key=lambda x: x["tokens"], reverse=True)
    dias_lista = []
    hoje_local = dt.datetime.now().astimezone()
    for i in range(dias - 1, -1, -1):
        dia = (hoje_local - dt.timedelta(days=i)).strftime("%Y-%m-%d")
        c = cache_dia.get(dia, vazio())
        base = c["entrada"] + c["cache_lido"] + c["cache_gravado"]
        dias_lista.append({
            "dia": dia,
            "modelos": dict(por_dia.get(dia, {})),
            "tipos": dict(tipos_dia.get(dia, vazio())),
            "cache": round(c["cache_lido"] / base, 4) if base else None,
        })

    return {
        "sessoes": len(sessoes),
        "mensagens": mensagens,
        "por_papel": por_papel,
        "papel_modelo": {p: {k: v for k, v in m.items() if v} for p, m in papel_modelo.items()},
        "hoje_respostas": {"dia": dia_hoje, **{p: dict(m) for p, m in hoje_resp.items()}},
        "por_modelo": {k: dict(v) for k, v in por_modelo.items()},
        "por_dia": dias_lista,
        "calor": calor,
        "calor_sem_cache": calor_sc,
        "fuso": hoje_local.strftime("%z"),
        "subagentes": sorted(
            ({"tipo": k, "chamadas": v["chamadas"], "tokens": v["tokens"], "modelos": dict(v["modelos"])}
             for k, v in sub_tipos.items()),
            key=lambda x: x["tokens"], reverse=True)[:12],
        "advisor": {**advisor, "modelos": dict(advisor["modelos"])},
        "top_sessoes": sessoes[:8],
    }


def _u(it: dict) -> dict:
    return {
        "entrada": int(it.get("input_tokens") or 0),
        "saida": int(it.get("output_tokens") or 0),
        "cache_lido": int(it.get("cache_read_input_tokens") or 0),
        "cache_gravado": int(it.get("cache_creation_input_tokens") or 0),
    }


def ler_config(claude: Path) -> dict:
    cfg: dict = {"model": None, "advisorModel": None, "subagent_env": None, "force": False,
                 "agentes": [], "bloco_claude_md": False, "skills": {}}
    try:
        s = json.loads((claude / "settings.json").read_text(encoding="utf-8-sig") or "{}")
        env = s.get("env") if isinstance(s.get("env"), dict) else {}
        cfg.update(model=s.get("model"), advisorModel=s.get("advisorModel"),
                   subagent_env=env.get("CLAUDE_CODE_SUBAGENT_MODEL"),
                   force=str(env.get("CLAUDE_CODE_SUBAGENT_MODEL_FORCE", "")) == "1")
    except (OSError, ValueError):
        pass
    for arq in sorted((claude / "agents").glob("*.md")) if (claude / "agents").is_dir() else []:
        try:
            texto = arq.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m = re.match(r"^---\r?\n(.*?)\r?\n---", texto, re.S)
        fm = m.group(1) if m else ""
        nome = re.search(r"^name:\s*\"?([^\"\r\n]+)", fm, re.M)
        modelo = re.search(r"^model:\s*\"?([^\"\r\n]+)", fm, re.M)
        cfg["agentes"].append({
            "nome": (nome.group(1).strip() if nome else arq.stem)[:60],
            "modelo": modelo.group(1).strip() if modelo else None,
            "claude_plus": "<!-- claude-plus -->" in texto,
        })
    try:
        cfg["bloco_claude_md"] = "<!-- claude-plus:inicio" in (claude / "CLAUDE.md").read_text(encoding="utf-8")
    except OSError:
        pass
    for nome in ("eficiencia-plus", "painel-plus"):
        cfg["skills"][nome] = (claude / "skills" / nome / "SKILL.md").is_file()
    cfg["orcamento"] = ler_orcamento(claude)
    return cfg


ORCAMENTO_PADRAO = {"diario": 0, "semanal": 0, "metrica": "sem_cache", "alerta": 80}


def ler_orcamento(claude: Path) -> dict:
    """Metas de consumo salvas pelo painel ao vivo (~/.claude/claude-plus/orcamento.json). 0 = sem meta."""
    o = dict(ORCAMENTO_PADRAO)
    try:
        d = json.loads((claude / "claude-plus" / "orcamento.json").read_text(encoding="utf-8"))
        for k in ("diario", "semanal", "alerta"):
            if isinstance(d.get(k), (int, float)) and d[k] >= 0:
                o[k] = int(d[k])
        if d.get("metrica") in ("sem_cache", "total", "saida"):
            o["metrica"] = d["metrica"]
    except (OSError, ValueError, AttributeError):
        pass
    return o


def montar(dados: dict, artefato: bool) -> str:
    modelo = (AQUI / "painel_modelo.html").read_text(encoding="utf-8")
    js = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pagina = modelo.replace("/*__DADOS__*/null", js)
    if artefato:
        return pagina
    return ("<!doctype html>\n<html lang=\"pt-BR\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
            "</head>\n<body>\n" + pagina + "\n</body>\n</html>\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Gera o painel de tokens do Claude+.")
    ap.add_argument("--dias", type=int, default=30)
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--artefato", action="store_true", help="grava sem <html>/<head>, pronto para publicar como artefato")
    args = ap.parse_args()

    claude = home_claude()
    dados = {
        "versao": VERSAO,
        "gerado_em": dt.datetime.now().astimezone().isoformat(timespec="minutes"),
        "dias": args.dias,
        "uso": coletar(claude, args.dias),
        "config": ler_config(claude),
    }
    destino = args.saida or (claude / "claude-plus" / ("painel-artefato.html" if args.artefato else "painel.html"))
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(montar(dados, args.artefato), encoding="utf-8")
    u = dados["uso"]
    print(f"  ok Painel gerado em {destino} ({u['sessoes']} sessões, {total(u['por_papel']['principal']) + total(u['por_papel']['subagente']) + total(u['por_papel']['advisor']):,} tokens em {args.dias} dias)")


if __name__ == "__main__":
    if sys.version_info < (3, 8):
        raise SystemExit("O painel precisa de Python 3.8 ou mais novo.")
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # acentos no console do Windows
    except (AttributeError, ValueError):
        pass
    main()
