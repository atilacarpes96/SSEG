#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
laudo_quadro.py — quadro do laudo de inviabilidade (medida · o que é inviável · compensatória) montado sozinho no
servidor, para o checklist do SSEG.exe já abrir com ele (08/12/2026, pedido do Átila: "pode ser automático quando
tiver inviabilidade no projeto, atualmente ele só aparece se o usuário apertar no botão").

Só para laudo em texto corrido: o rotulado ("INVIABILIDADE 1 >>> / COMPENSATÓRIA 1 >>>") o painel_caso.py parte sem
modelo. Aqui vai ao Sonnet (o Haiku errou a ligação compensatória × inviabilidade no teste de 08/12/2026), com a mesma ordem do botão
"montar o quadro" — trechos curtos tirados do próprio laudo, sem acrescentar nada. Cada trecho é conferido no texto do
laudo; o que não foi achado literalmente sai marcado ("literal": false) e o checklist avisa.

Grava <pasta>/laudo-quadro.json (vai ao PC pelo sincronizar, como os outros .json da pasta). Roda de novo só se o texto
do laudo mudar (hash). O que o analista ou o Claude do chat já gravaram no checklist (marcas.laudo_quadro) vale antes.

USO
  python3 sseg/scripts/laudo_quadro.py <código ou pasta> [--forcar]
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
PROCESSOS = os.path.normpath(os.path.join(AQUI, "..", "processos"))
sys.path.insert(0, AQUI)
ARQ = "laudo-quadro.json"
MODELO = "sonnet"  # 08/12/2026: o Haiku pôs DMP em "Controle de Fumaça", deixou compensatória em bloco sem dono e
#                    pulou inviabilidade (2 de 12 laudos) — ligar compensatória à inviabilidade já é leitura, não cópia

PEDIDO = ("Monte o quadro do laudo de inviabilidade abaixo. Responda só com JSON, sem texto antes ou depois:\n"
          '{"linhas": [{"medida": "...", "inviabilidade": "...", "compensatoria": "..."}]}\n'
          "Uma linha por inviabilidade. \"medida\": uma das medidas marcadas no campo 4 (escreva como está na lista). "
          "\"inviabilidade\": o que o RT diz ser inviável; \"compensatoria\": a medida compensatória proposta (vazio se "
          "não houver; se o laudo propõe as compensatórias em bloco, repita em cada linha a que vale para ela). "
          "Não pule nenhuma inviabilidade. Use trechos curtos COPIADOS do laudo, palavra por palavra; para juntar dois trechos, use \" … \". "
          "Não resuma com palavras suas, não acrescente nada, não julgue se procede.\n\n"
          "Medidas marcadas no campo 4: {marcadas}\n\nTexto do laudo:\n{laudo}")


def _norm(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9%,.]+", " ", t).strip()


def literal(trecho, laudo):
    """Cada pedaço do trecho (separados por …) está no laudo, sem contar acento, caixa e pontuação."""
    base = _norm(laudo)
    pedacos = [_norm(p) for p in re.split(r"…|\.\.\.", trecho or "") if _norm(p)]
    return bool(pedacos) and all(p.strip(" ,.") in base for p in pedacos)


def _pasta(x):
    return x if os.path.isdir(x) else os.path.join(PROCESSOS, x)


def dados(pasta):
    """(texto do laudo, medidas marcadas) do JSON do SOL mais novo da pasta."""
    import processo  # app/processo.py: o mesmo conversor de HTML do programa
    apis = [f for f in glob.glob(os.path.join(glob.escape(pasta), "api-*.json"))]
    if not apis:
        return "", []
    with open(max(apis, key=os.path.getmtime), encoding="utf-8") as fh:
        api = json.load(fh)
    esp = api.get("especSeguranca") or {}
    laudo = processo.texto_do_html((esp.get("laudo") or {}).get("txtClob") or "")
    marcadas = [((m.get("tipo") or {}).get("nome") or "").strip() for m in esp.get("medidas") or []
                if (m.get("inviabilidade") or "NAO_POSSUI") not in ("Nao", "NAO_POSSUI", "NAO")]
    return laudo, [m for m in marcadas if m]


def _claude(prompt):
    vazio = tempfile.mkdtemp(prefix="laudo-")
    p = subprocess.run(["claude", "-p", prompt, "--model", MODELO, "--tools", "", "--strict-mcp-config",
                        "--no-session-persistence", "--output-format", "json"],
                       cwd=vazio, capture_output=True, text=True, timeout=300)
    out = json.loads(p.stdout)
    txt = out.get("result", "")
    i, j = txt.find("{"), txt.rfind("}")
    return json.loads(txt[i:j + 1]), out.get("total_cost_usd")


def gerar(pasta, forcar=False):
    pasta = _pasta(pasta)
    sys.path.insert(0, os.path.normpath(os.path.join(AQUI, "..", "app")))
    import painel_caso
    laudo, marcadas = dados(pasta)
    if not laudo.strip():
        return "sem laudo"
    if painel_caso.quadro_laudo(laudo, [{"medida": m} for m in marcadas]):
        return "laudo rotulado: o script parte"
    h = hashlib.sha1(laudo.encode("utf-8")).hexdigest()[:16]
    arq = os.path.join(pasta, ARQ)
    if not forcar and os.path.isfile(arq):
        try:
            with open(arq, encoding="utf-8") as fh:
                if json.load(fh).get("hash") == h:
                    return "já montado"
        except (OSError, ValueError):
            pass
    r, custo = _claude(PEDIDO.replace("{marcadas}", "; ".join(marcadas) or "(nenhuma marcada)").replace("{laudo}", laudo))
    linhas = []
    for l in r.get("linhas") or []:
        if not isinstance(l, dict) or not (l.get("inviabilidade") or l.get("compensatoria")):
            continue
        linhas.append({"medida": str(l.get("medida") or ""), "inviabilidade": str(l.get("inviabilidade") or ""),
                       "compensatoria": str(l.get("compensatoria") or ""),
                       "literal": all(literal(l.get(k), laudo) for k in ("inviabilidade", "compensatoria") if l.get(k))})
    v = {"hash": h, "data": time.strftime("%Y-%m-%d %H:%M"), "modelo": MODELO, "custo_usd": custo, "linhas": linhas}
    tmp = arq + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(v, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, arq)
    return "%d linha(s), %d fora do texto literal" % (len(linhas), sum(not l["literal"] for l in linhas))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in a:
        print(x, "→", gerar(x, "--forcar" in sys.argv))
