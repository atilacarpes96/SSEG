#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
resumo_ia.py — resumo curto, por processo, do que os scripts e a IA local já conferiram antes de o analista abrir o
processo (17/11/2026, pedido do Átila). Fica em <pasta>/resumo-ia.md, ao lado da pré-análise; o SSEG.exe manda junto no
passo 2 e o Claude separa: o que pede decisão do analista vira pergunta amarela; palpite de exigência vai no quadro azul.

Lê só o que já está na pasta (não roda IA nem SOL):
  documentos-ia.md   conferência dos documentos dos envolvidos (fatos ✗/? e o palpite das exigências documentais)
  camadas.txt        achados das camadas das pranchas × campo 4
  palpites.json      rótulo dos palpites da IA local sobre as exigências da última CIA

  python3 resumo_ia.py <pasta do processo> [...]
"""
import json
import os
import re
import sys


def _ler(arq):
    try:
        with open(arq, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def documentos(pasta):
    """[(documento, linha)] com o que diverge ou ficou em dúvida, e as linhas de palpite das exigências documentais."""
    t = _ler(os.path.join(pasta, "documentos-ia.md"))
    out, doc, exig = [], "", []
    for l in t.splitlines():
        m = re.match(r"### (.+?)(?: \(\d+ pág.*)?$", l)
        if m:
            doc = m.group(1)
            if doc.startswith("Exigência"):
                exig.append(doc)
            continue
        if l.startswith("- ✗") or (l.startswith("- ?") and "assinatura" not in l):
            out.append((doc, re.sub(r"^- [✗?] ", "", l).replace("**", "")))
        elif l.startswith("- IA: **") and exig and doc == exig[-1]:
            out.append((doc, l[2:].replace("**", "")[:300]))
    return out


def camadas(pasta):
    t = _ler(os.path.join(pasta, "camadas.txt"))
    i = t.find("ACHADOS:")
    if i < 0:
        return []
    fim = re.search(r"\n(?:OBSERVA|[A-ZÇÃÕ ]{6,}:)", t[i + 9:])   # as observações fracas ficam fora
    bloco = t[i + 9: i + 9 + fim.start()] if fim else t[i + 9:]
    return [l.strip() for l in re.split(r"\n(?=\[)", bloco) if l.strip()]


def palpites(pasta):
    try:
        d = json.load(open(os.path.join(pasta, "palpites.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for it in d.get("itens") or []:
        r = it.get("rotulo") or {}
        if r:
            out.append("nº %d: %s" % (it["n"], r.get("titulo", "")))
        elif it.get("estado") == "fila":
            out.append("nº %d: na fila da IA local" % it["n"])
    return out


def abertura(pasta):
    """30/11/2026 (pedido do Átila): o que a 1ª fala do chat mostra, resumido, na reanálise. Ordem: o que aconteceu
    desde a última CIA (recurso, laudo, CT) → placar do quadro azul → os itens que o analista confere. [] fora da
    reanálise."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import palpite_local as pl
        sit = pl.situacao(pasta)
    except Exception:  # noqa: BLE001
        return []
    if not sit.get("reanalise"):
        return []
    L = ["## Abertura da reanálise (1ª fala: mostrar isto resumido, nesta ordem, e depois o bloco sseg-palpites)"]
    try:
        import despachos
        L += [("  " if l.startswith("  ") else "") + l.strip()[:220] for l in despachos.linha_do_tempo(pasta)]
    except Exception:  # noqa: BLE001
        pass
    if sit["total"]:
        L.append("Quadro azul: %d cumpriu · %d conferir · %d não cumpriu%s" % (
            sit["verde"], sit["ambar"], sit["vermelho"], (" · %d sem cor (julgar com `palpite veredito`)" % sit["sem"]) if sit["sem"] else ""))
        try:
            d = pl.ler(pasta)
        except Exception:  # noqa: BLE001
            d = {}
        for it in d.get("itens") or []:
            r = it.get("rotulo") or {}
            if it.get("estado") == "pronto" and r.get("classe") in ("ambar", "vermelho"):
                L.append("- nº %d (%s): %s" % (it["n"], "conferir" if r["classe"] == "ambar" else "não cumpriu", r.get("titulo", "")))
    else:
        L.append("Quadro azul: ainda sem palpites (a IA local não rodou). Julgar cada exigência com `palpite veredito`, não com pergunta amarela.")
    return L + [""]


def abertura_primeira(pasta):
    """30/11/2026 (pedido do Átila: "deixa tudo pronto na hora de entrar com o chatbot"): na 1ª análise, a 1ª fala do
    chat mostra os pontos que a pré-análise marcou (XX divergência, !! atenção, ?? falta dado) e as pendências que já
    estão abertas no quadro amarelo, para não perguntar de novo. [] na reanálise ou sem pre-analise.txt."""
    if os.path.isfile(os.path.join(pasta, "cia-ultima.txt")):
        return []
    pre = _ler(os.path.join(pasta, "pre-analise.txt"))
    if not pre:
        return []
    marca = {"XX": "divergência", "!!": "atenção", "??": "falta dado"}
    pontos, vistos = [], set()
    for l in pre.splitlines():
        m = re.match(r"^(XX|!!|\?\?) (.+)", l)
        if m and m.group(2)[:80] not in vistos:
            vistos.add(m.group(2)[:80])
            pontos.append("- %s: %s" % (marca[m.group(1)], m.group(2).strip()[:260]))
    L = ["## Abertura da 1ª análise (1ª fala: mostrar isto resumido, nesta ordem; ponto que já tem pendência aberta "
         "não vira pergunta nova)", "Pré-análise: %d ponto(s) marcado(s)" % len(pontos)] + pontos
    try:
        d = json.load(open(os.path.join(pasta, "analise.json"), encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    abertas = [p for p in d.get("pendencias") or [] if not p.get("feita") and not p.get("resposta")]
    if abertas:
        L += ["", "Pendências já abertas no quadro amarelo (%d):" % len(abertas)]
        L += ["- %s: %s" % (p["id"], " ".join(p["texto"].split())[:300]) for p in abertas]
    return L + [""]


def montar(pasta):
    cod = os.path.basename(os.path.normpath(pasta))
    L = ["# Resumo dos scripts e da IA local — %s" % cod, "",
         "Feito antes de o processo abrir. Fatos dos scripts e palpites da IA local, não conclusão.", ""]
    L += abertura(pasta) or abertura_primeira(pasta)
    doc = documentos(pasta)
    L.append("## Documentos dos envolvidos (pergunta AMARELA o que diverge)")
    L += ["- %s: %s" % (d, t) for d, t in doc] or ["- Nada divergente nos documentos conferidos." if _ler(os.path.join(pasta, "documentos-ia.md"))
                                                    else "- Documentos ainda não conferidos."]
    cam = camadas(pasta)
    L += ["", "## Camadas das pranchas (pergunta AMARELA o que pede decisão)"]
    L += ["- " + c for c in cam] or ["- Nenhum achado." if _ler(os.path.join(pasta, "camadas.txt")) else "- Camadas ainda não lidas."]
    pal = palpites(pasta)
    if pal:
        L += ["", "## Palpites das exigências da última CIA (quadro AZUL, nunca pergunta amarela)"] + ["- " + p for p in pal]
    return "\n".join(L) + "\n"


def gravar(pasta):
    t = montar(pasta)
    with open(os.path.join(pasta, "resumo-ia.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(t)
    return t


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for p in sys.argv[1:]:
        print(gravar(p))
