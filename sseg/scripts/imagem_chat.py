#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""imagem_chat.py — a imagem do bloco sseg-imagem no chat do SSEG.exe (24/12/2026, ok do Átila).

Só abre arquivo das normas (normas/pdf, normas/base/img) e da pasta plantas/ do processo; nenhum caminho livre. Não gasta
cota: quem desenha é o programa. Um item pede uma imagem, de um destes jeitos:
  {"norma": "rt11", "pagina": 14}                          a página do PDF oficial (tabela ou figura)
  {"figura": "RT11-p014-1.png"}                            a figura já recortada em normas/base/img
  {"recorte": "r05"}                                       recorte da conferência das plantas
  {"planta": "arquivo.pdf", "pagina": 1, "caixa": [x0, y0, x1, y1]}   recorte da prancha, em pontos do PDF
Prancha inteira e pedaço que pega o carimbo ou dado pessoal são recusados.
"""
import glob
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import conferir_plantas as cp  # noqa: E402
import normas_pdf  # noqa: E402
import palpite_local as pl  # noqa: E402

FIGURAS = os.path.normpath(os.path.join(AQUI, "..", "normas", "base", "img"))
MAX = 3                 # por resposta (a tela corta o que passar)
PARTE_MAX = 0.35        # o recorte não passa disto da folha
MAX_BYTES = 8_000_000


def _ler(arq):
    if os.path.getsize(arq) > MAX_BYTES:
        raise RuntimeError("imagem grande demais")
    with open(arq, "rb") as fh:
        return fh.read()


def _nome(s, ext):
    """Só o nome do arquivo, com a extensão esperada: caminho no pedido não abre nada."""
    s = str(s or "").strip()
    if not s or s != os.path.basename(s.replace("\\", "/")) or not s.lower().endswith(ext):
        raise RuntimeError("nome de arquivo inválido: %s" % s[:80])
    return s


def _pagina(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        n = 0
    if n < 1:
        raise RuntimeError("falta a página")
    return n


def _norma(d):
    try:
        pdf = normas_pdf.achar_pdf(str(d["norma"]))
    except SystemExit as e:
        raise RuntimeError(str(e)[:160])
    n = _pagina(d.get("pagina"))
    p = pl._rodar([pl._exe("pdftoppm"), "-f", str(n), "-l", str(n), "-r", "130", "-jpeg", "-jpegopt", "quality=82", pdf])
    if not p.stdout.startswith(b"\xff\xd8"):
        raise RuntimeError("a %s não tem a página %d" % (os.path.basename(pdf), n))
    return p.stdout, "image/jpeg", "%s, página %d" % (os.path.splitext(os.path.basename(pdf))[0], n)


def _figura(d):
    nome = _nome(d["figura"], ".png")
    arq = os.path.join(FIGURAS, nome)
    if not os.path.isfile(arq):
        raise RuntimeError("não há a figura %s nas normas" % nome)
    m = re.match(r"(.+)-p0*(\d+)-", nome)
    return _ler(arq), "image/png", "%s, página %s" % (m.group(1).replace("_", " "), m.group(2)) if m else nome


def _planta(d, pasta):
    nome = _nome(d["planta"], ".pdf")
    arq = os.path.join(pasta, pl.SUB, nome)
    if not os.path.isfile(arq):
        raise RuntimeError("não há a prancha %s na pasta do processo" % nome)
    n = _pagina(d.get("pagina") or 1)
    try:
        cx = [float(v) for v in d["caixa"]]
        x0, y0, x1, y1 = cx
    except (KeyError, TypeError, ValueError):
        raise RuntimeError("falta a caixa do recorte: a prancha inteira não vai para o chat")
    ws, tam = pl.palavras(arq)
    if n not in tam:
        raise RuntimeError("a prancha não tem a página %d" % n)
    if len(ws.get(n, [])) < pl.SEM_TEXTO:   # o texto virou desenho: não dá para saber se há nome no trecho
        raise RuntimeError("o texto desta prancha virou desenho: abra o PDF")
    W, H = tam[n]
    x0, y0, x1, y1 = cx = [max(0, x0), max(0, y0), min(W, x1), min(H, y1)]
    if x1 - x0 < 20 or y1 - y0 < 20:
        raise RuntimeError("recorte fora da folha")
    if (x1 - x0) * (y1 - y0) > PARTE_MAX * W * H:
        raise RuntimeError("recorte grande demais: peça só o trecho")
    if not cp.limpa(ws.get(n, []), cx, tam[n]):
        raise RuntimeError("o recorte pega o carimbo ou dado pessoal")
    dpi = max(60, min(170, int(1600 * 72 / max(x1 - x0, y1 - y0))))
    return pl.recorte(arq, n, cx, 0, dpi=dpi, jpeg=True), "image/jpeg", re.sub(r"\s*\(\d+\)$", "", os.path.splitext(nome)[0])


def carregar(item, pasta=None):
    """(bytes, tipo, de onde veio). RuntimeError com o motivo quando não dá para mostrar."""
    d = item if isinstance(item, dict) else {}
    if d.get("figura"):
        return _figura(d)
    if d.get("norma"):
        return _norma(d)
    if not pasta:
        raise RuntimeError("sem processo nesta conversa: só imagem de norma")
    if d.get("recorte"):
        r = next((r for r in cp.ler(pasta).get("recortes") or [] if r.get("id") == d["recorte"]), {})
        return cp.recorte(pasta, d["recorte"]), "image/jpeg", r.get("prancha") or "planta"
    if d.get("planta"):
        return _planta(d, pasta)
    raise RuntimeError("o bloco não diz qual imagem mostrar")


def figuras(norma="", pagina=None):
    """Nomes das figuras de normas/base/img, para achar o que citar (uso no terminal)."""
    k = normas_pdf._chave(norma)
    return [n for n in sorted(os.path.basename(f) for f in glob.glob(os.path.join(FIGURAS, "*.png")))
            if normas_pdf._chave(n).startswith(k) and (not pagina or re.search(r"-p0*%d-" % int(pagina), n))]


if __name__ == "__main__":
    print("\n".join(figuras(*sys.argv[1:3])) or "Nenhuma figura.")
