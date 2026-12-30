#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
populacao_rotulos.py — conta de população da planta com cada rótulo separado por tipo (lições 196 a 200, aprovadas pelo Átila em 30/12/2026).

O rótulo de população da prancha pode ser do compartimento, do total do pavimento ou do prédio, do limite do laudo, do quadro de saída ("população
que se destina à saída") ou da placa de lotação. Somar tudo junto deu diferença falsa em nove processos das rodadas às cegas. Aqui só o compartimento
entra na soma; o resto é mostrado à parte. Não decide nada: devolve os números e uma frase.
"""
import re

NUMERO = r"(\d{1,3}\.\d{3}|\d{1,5})"
ROT = re.compile(r"(?P<f>\bPOPULA[ÇC][ÃA]O|\bPOP\b\.?|\bPO\.|(?<![\w.])P(?=\s*[:=]))[^\d\n|]{0,24}?(?<![\d.,/])" + NUMERO + r"(?![\d,]|\.\d)(?!\s*PESSOAS?\s*(?:/|POR\b))|"
                 r"(?<![\d.,/A-Z-])" + NUMERO + r"\s*PESSOAS?\b(?!\s*(?:/|POR\b))", re.I)
SAIDA = re.compile(r"destina\w*\s+[àa]\s+sa[íi]da|dist[âa]ncia da sa[íi]da|sa[íi]da de emerg[êe]ncia\s*:|capacidade populacional|lota[çc][ãa]o|capacidade m[áa]x|placa|sinaliza[çc]", re.I)
LIMITE = re.compile(r"limitad|limite\b", re.I)
TOTAL = re.compile(r"\btotal\b|popula[çc][ãa]o\s+(?:d[oe]st[ea]|d[oa]|neste|no)\s+(?:lado|pavimento|pr[ée]dio|edifica|bloco|andar|t[ée]rreo)", re.I)
TITULO = re.compile(r"planta baixa|^\s*(?:pav(?:imento|\.)|t[ée]rreo|subsolo|\d+\s*[ºo°]\s*pav)", re.I)
COMPL = re.compile(r"\b[A-M]-?\d{1,2}\b|\d\s*m(?:²|2\b)|[ÁA]REA|\bA\s*[=:]", re.I)
AREA = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+[.,]\d{1,2})\s*m(?:²|2\b)", re.I)
MODELO = re.compile(r"\bXXX\b|\b0{2,}\s*PESSOAS", re.I)


def _n(t):
    return int(t.replace(".", ""))


def _area(t):
    v = AREA.findall(t)
    return float(v[0].replace(".", "").replace(",", ".") if "," in v[0] else v[0]) if len(v) == 1 else 0.0


def classificar(bs):
    """[{tipo, valor, forma, texto, pg, caixa}] de blocos (pg, x0, y0, x1, y1, texto). tipo: compartimento, total, limite, saida ou titulo."""
    R = []
    for b in bs:
        t = b[5]
        if MODELO.search(t):  # placa-modelo da legenda: "XXX PESSOAS", "000 PESSOAS"
            continue
        achados = [m for m in ROT.finditer(t.replace(" | ", "\n"))]
        achados = [m for m in achados if (m.group("f") or "").upper() != "P" or re.search(r"pessoa", t, re.I) or AREA.search(t)]  # "2.40 x 1.20 P =90" é peitoril
        if not achados:
            continue
        tipo = "saida" if SAIDA.search(t) else "limite" if LIMITE.search(t) else "total" if TOTAL.search(t) else "titulo" if TITULO.search(t.replace(" | ", " ")) else None
        cx, cy = (b[1] + b[3]) / 2, (b[2] + b[4]) / 2
        if tipo is None and not COMPL.search(t):  # "CAPACIDADE POPULACIONAL:" numa caixa e "342 PESSOAS" na de baixo
            v = [o for o in bs if o is not b and o[0] == b[0] and abs((o[1] + o[3]) / 2 - cx) < 45 and 0 <= cy - (o[2] + o[4]) / 2 < 18]
            tipo = "saida" if any(SAIDA.search(o[5]) for o in v) else "limite" if any(LIMITE.search(o[5]) for o in v) else None
        for m in achados[:1] if tipo else achados:
            f = (m.group("f") or "").upper()
            R.append({"tipo": tipo or "compartimento", "valor": _n(m.group(2) or m.group(3)), "forma": "populacao" if f.startswith("POPULA") else "pop" if f else "pessoas",
                      "texto": t.replace(" | ", " "), "pg": b[0], "caixa": tuple(b[1:5]), "solto": not COMPL.search(t), "area": _area(t)})
    _totais(R)
    return R


def _totais(R):
    """Marca como total o rótulo que repete a soma dos vizinhos: o pavimento escrito embaixo dos compartimentos dele (lições 23, 72 e 138 da lista)."""
    C = [r for r in R if r["tipo"] == "compartimento"]
    if len(C) < 3:
        return
    m = max(C, key=lambda r: r["valor"])
    if m["valor"] == sum(r["valor"] for r in C) - m["valor"] and m["valor"] > 1:
        m["tipo"] = "total"
        C.remove(m)
    cheios = [r for r in C if not r["solto"]]
    for r in sorted(C, key=lambda r: -r["valor"]):
        base = [x for x in (cheios if len(cheios) >= 3 else []) if x is not r and x["tipo"] == "compartimento"]
        if len(base) < 2 or r["valor"] < (10 if r["solto"] else 20):
            continue
        if r["solto"] and r["valor"] >= sum(x["valor"] for x in base):
            r["tipo"] = "total"
            continue
        for eixo in (1, 0):
            o = sorted(base, key=lambda x: x["caixa"][eixo])
            for i in range(len(o)):
                s, a = 0, 0.0
                for j in range(i, len(o)):
                    s, a = s + o[j]["valor"], a + o[j]["area"]
                    if s >= r["valor"]:
                        break
                k = j - i + 1
                if s == r["valor"] and ((r["solto"] and k >= 2) or (k >= 5 and a and r["area"] >= a)):
                    r["tipo"] = "total"
                    break
            if r["tipo"] == "total":
                break


def _camadas(pdf):
    """Rótulos lidos camada por camada, onde o texto inclinado sai inteiro (lição 197)."""
    try:
        import camadas as cm
        if not cm.tem_pymupdf():
            return []
        out = []
        for n, v in cm.ler_pdf(pdf)["por_camada"].items():
            for t in re.split(r"\s·\s", v["texto"] or ""):
                if len(t) < 200 and not MODELO.search(t) and not (SAIDA.search(t) or LIMITE.search(t) or TOTAL.search(t)):
                    out += [_n(m.group(2) or m.group(3)) for m in ROT.finditer(t)]
        return out
    except Exception:  # noqa: BLE001 — sem camadas, fica a leitura por posição
        return []


def conta(pdfs, sol=None):
    """{soma, n, total, por, limites, saidas, formas, camada, bate, frase} das pranchas (sem corte). bate: a planta fecha com o campo 3 por alguma leitura."""
    import licoes_69_100 as l69
    por, todos, camada = [], [], []
    for f in pdfs:
        r = classificar(l69.blocos(f))
        por.append((l69._base(f), r))
        todos += r
        camada += _camadas(f)
    comp = [r for r in todos if r["tipo"] == "compartimento"]
    formas = {k: sum(r["valor"] for r in comp if r["forma"] == k) for k in {r["forma"] for r in comp}}
    soma, n = sum(r["valor"] for r in comp), len(comp)
    tot = [r["valor"] for r in todos if r["tipo"] == "total"]
    d = {"soma": soma, "n": n, "total": max(tot) if tot else None, "totais": tot, "por": por, "formas": formas, "limites": [r["valor"] for r in todos if r["tipo"] == "limite"],
         "saidas": [r["valor"] for r in todos if r["tipo"] == "saida"], "camada": sum(camada), "n_camada": len(camada)}
    sol = int(sol) if sol else None
    jeitos = [("soma dos compartimentos", soma), ("total escrito na planta", d["total"]), ("compartimentos mais os setores com limite escrito", soma + sum(set(d["limites"])) if d["limites"] else None),
              ("população dos quadros de saída", sum(d["saidas"]))] + ([("só os rótulos \"%s\"" % {"populacao": "População", "pop": "Pop", "pessoas": "n pessoas"}[k], v)
                                                                                             for k, v in formas.items()] if len(formas) > 1 else [])
    for nome, r in por if len(por) > 1 or len(formas) > 1 else []:  # totais de setor numa prancha e "P=n" dos ambientes em todas (A00048832AA001)
        for k in formas:
            jeitos.append(("os rótulos \"%s\" de %s" % ({"populacao": "População", "pop": "Pop", "pessoas": "n pessoas"}[k], nome), sum(x["valor"] for x in r if x["forma"] == k and (x["tipo"] in ("compartimento", "titulo") or x["tipo"] == "total" and not TOTAL.search(x["texto"])))))
    jeitos += [("rótulos lidos por camada", d["camada"])] if d["n_camada"] else []
    d["bate"] = next((q for q, v in jeitos if sol and v == sol), None) or ("provável total repetido: %d vezes o campo 3" % (soma // sol) if sol and soma > sol and soma % sol == 0 else None)
    p = ["compartimentos: %d em %d rótulo(s)" % (soma, n)]
    if tot:
        p.append("totais de pavimento, bloco ou prédio, fora da soma: %s" % ", ".join(map(str, tot[:8])))
    if d["limites"]:
        p.append("limites escritos, fora da soma: %s" % ", ".join(map(str, dict.fromkeys(d["limites"]))))
    if d["saidas"]:
        p.append("quadros de saída ou lotação, fora da soma: %s" % ", ".join(map(str, d["saidas"][:8])))
    if len(formas) > 1:
        p.append("por tipo de rótulo: %s" % "; ".join("%s %d" % ({"populacao": "\"População\"", "pop": "\"Pop\" ou \"P\"", "pessoas": "\"n pessoas\""}[k], v) for k, v in sorted(formas.items())))
    if d["n_camada"] > len(todos) and soma < d["camada"] < 1.5 * soma and not d["bate"]:
        p.append("lendo por camada: %d em %d rótulo(s), pode haver texto inclinado que a leitura por posição perde (lição 197)" % (d["camada"], d["n_camada"]))
    d["frase"] = "; ".join(p)
    return d


if __name__ == "__main__":
    import sys
    r = conta(sys.argv[1:])
    print(r["frase"])
