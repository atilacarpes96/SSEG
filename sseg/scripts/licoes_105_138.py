#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_105_138.py — conferências das lições 105 a 138, aprovadas pelo Átila em 29/12/2026: 105 a 136 vêm das rodadas às cegas de 24 a
27/12; 137 e 138, do que o Sgt Brito apontou no A00045860AA001 (população e escadas). Entram pela licoes_69_100.linhas, que a
pré-análise e o treino às cegas já chamam. Tudo aqui é fato ou pergunta para o analista. Nada vira exigência sozinho.

Decisão do Átila em 29/12/2026 (lição 109): detecção que é compensatória de laudo deferido NÃO se cobra em planta (vale a lição 42).

Conferido no PDF antes de entrar, com o que mudou em relação ao texto da lição:
  - 110: RT 22, 2.3, a: a dispensa é do silo granjeiro de ração animal e do silo de agricultura familiar, "ambos com capacidade de até 50
    toneladas". Acima de 50 t não há dispensa; até 50 t a finalidade ainda conta. A densidade da conta é suposta, não vem da norma.
  - 112, 113 e 130: RT de Implantação, 6.3.6.1.2, b, c, d, e 6.3.6.1.2.1. A letra d só vale com isolamento por separação de áreas.
  - 114: RT 10/2024, 5.1.1 a 5.1.3. É aviso: a prancha pode estar igual à anterior.
  - 116: RT 18, 9.4 (detecção em todos os ambientes, com as exceções das notas do Decreto e da RT 05 Parte 07).
  - 123: RT 05 Parte 07, 6.2.1.2.1: área e atividade só se comprovam na existente REGULARIZADA; na não regularizada basta a existência (6.2.2).
  - 131: RT 11, 5.12.1.3 e nota (até 10 m com as condições da nota).
  - 133: RT 11, 5.3.4: em D e E saem sanitários, corredores e elevadores; em C e F, sanitários e elevadores. Hall não está na lista.
  - 134: RT 05 Parte 1.1, Tabela L.1 (sentido de abertura das portas). 135: RT 11, Anexo A, Nota H.
  - 138: RT 11, Anexo B, Tabela 3, Nota H, e 5.7: a distância só deixa de contar dentro de escada enclausurada de verdade.
"""
import functools
import hashlib
import math
import os
import re
from collections import Counter

DENSIDADES = (0.6, 0.8)  # t/m³, faixa suposta para grão e ração; a RT 22 não traz densidade
GENERICA = re.compile(r"^(?:0|COTAS?|TEXTOS?|LAYER\s?\d+|DEFPOINTS)$", re.I)
SELO = re.compile(r"propriet[áa]ri|\bCPF\b|\bCNPJ\b|\bCREA\b|\bCAU\b|respons[áa]vel t[ée]cnic", re.I)
FUNCIONAL = re.compile(r"\b(?:SAO|TESOURARIA|ABAST\w*|COFRE|COPA|COZINHA|DEP[ÓO]SITO|ALMOXARIFADO|ESCRIT[ÓO]RIO|ARQUIVO|SALA|LOJA|ATENDIMENTO)\b", re.I)
ANEXO_D = re.compile(r"anexo\s+[\"“']?d\b|(?:permanentemente|sempre|totalmente)\s+abert|permanecer\w*\s+(?:totalmente\s+)?abert|mantid\w+\s+(?:totalmente\s+)?abert", re.I)
METROS = re.compile(r"(?<![\d.,])(\d{1,3}[.,]\d{1,2})\s*m\b(?![²2])")
CARTA = re.compile(r"26/12/2013")
ATIVIDADES = ("comercial", "comércio", "residencial", "industrial", "indústria", "ginásio", "escola", "depósito", "igreja", "templo", "clube", "escritório", "hotel", "restaurante",
              "oficina", "garagem", "salão", "academia", "creche", "hospital", "clínica", "posto", "supermercado", "bar", "prestação de serviços")

ROTEIRO = [
    "Documento pedido na CIA: só é \"o mesmo\" com arquivo igual (hash ou o mesmo número na ficha anterior) ou data de emissão lida. Ordem dos números não prova; sem isso, \"não "
    "dá para ver\", nunca REITERO (lição 105).",
    "Laudo deferido com compensatória fora do campo 4: antes de concluir, perguntar ao analista em quatro linhas: o problema, a compensatória aceita, o que falta no PPCI e o "
    "efeito na vistoria, com as opções CIA ou CA (lição 108). Detecção compensatória de laudo deferido também não se cobra em planta (lição 109, decisão do Átila).",
    "Edificação da implantação sem planta baixa é item próprio, com a área; população e medidas dela ficam para depois da planta (lição 112). Nos cortes, REITERO só do que "
    "falta (lição 113).",
    "Detecção incluída em uma só unidade para aumentar a distância: a distância pode estar cumprida e a abrangência não. Conferir o isolamento de riscos com as unidades vizinhas "
    "(RT 18, 9.4) (lição 116).",
    "População reduzida sem nota que explique: propor o pedido de esclarecimento do critério, mesmo quando área × densidade fecha (RT 11, Anexo A, Tabela 1) (lição 117).",
    "Existente regularizada com mais de uma ocupação predominante: montar o quadro \"ocupação | atividade comprovada | data (até 26/12/2013)\". Ocupação sem comprovação é "
    "pergunta, mesmo com laudo deferido (RT 05 Parte 07, 6.2.1.2.1) (lição 123). Na não regularizada basta a existência (6.2.2).",
    "\"Área técnica\" com nome de uso funcional (SAO, tesouraria, abastecimento): propor manter a exigência (RT 01/2024, 5.4.1) (lição 132).",
    "RT retirou o Anexo D da porta de saída: conferir o sentido de abertura representado; sem ele, exigência nova, não REITERO (RT 05 Parte 1.1, Tabela L.1) (lição 134).",
    "Copa mantida como D-2: propor F-8; a Nota H (cozinha e apoio como grupo D) só vale para B, F-6, F-8, F-10, F-11 e F-12 (RT 11, Anexo A) (lição 135).",
    "Total de população do SOL × soma dos compartimentos da planta: conferir sempre, também quando a CIA anterior não apontou (lição 137).",
    "Rota dividida na escada (\"até a escada\" + \"da escada até a saída\"): somar os trechos. A escada só deixa de contar se for enclausurada de verdade, com PCF em todos os "
    "níveis, inclusive o térreo, e ventilação quando exigida (RT 11, Tabela 3, Nota H, e 5.7) (lição 138).",
]


def _l69():
    import licoes_69_100
    return licoes_69_100


def _num(t):
    return float(t.replace(".", "").replace(",", ".") if "," in t else t)


def _tipo(f):
    b = _l69()._sa(os.path.basename(f))
    return "corte" if re.search(r"corte|fachada", b) else "implantacao" if re.search(r"implanta|situa|localiza", b) else "planta"


def _so(pdfs, tipo):
    return [f for f in pdfs if _tipo(f) == tipo]


def _hash(f):
    with open(f, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def _texto(f):
    return "\n".join(b[5] for b in _l69().blocos(f))


def texto_todo(f):
    """Texto do pdftotext mais o das camadas: um traz o que o outro perde (lição 128)."""
    try:
        import camadas as cm
        cam = " ".join(v.get("texto") or "" for v in cm.ler_pdf(f)["por_camada"].values())
    except Exception:  # noqa: BLE001 — sem PyMuPDF fica só o pdftotext
        cam = ""
    return _texto(f).replace(" | ", " "), cam


# ------------------------------------------------------------------ recortes sem carimbo

@functools.lru_cache(maxsize=64)
def _selo(pdf, pg=1):
    """(moldura [x0, y0, x1, y1], carimbo [x0, y0, x1, y1]) pela imagem da folha, em pontos. A moldura pode não encostar na borda; o carimbo da
    ABNT tem 185 x 297 mm no canto inferior direito dela. None sem PyMuPDF ou em folha pequena."""
    import camadas as cm
    fitz = cm.tem_pymupdf()
    if not fitz:
        return None
    pag = fitz.open(pdf)[pg - 1]
    W, H = pag.rect.width, pag.rect.height
    if W <= 900:
        return None
    z = 900 / max(W, H)
    pix = pag.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, alpha=False)
    w, h, st, d = pix.width, pix.height, pix.stride, pix.samples
    escuro = lambda fatia: sum(1 for v in fatia if v < 252)  # noqa: E731 — linha fina vira cinza claro nessa escala
    cols = [x for x in range(w - 1) if escuro(d[x:st * h:st]) > 0.45 * h]
    lins = [y for y in range(h - 1) if escuro(d[y * st:y * st + w]) > 0.45 * w]
    x1 = max(cols) / z if cols and max(cols) > 0.5 * w else W
    y1 = max(lins) / z if lins and max(lins) > 0.5 * h else H
    return [0, 0, min(W, x1 + 5), min(H, y1 + 5)], [x1 - 620, y1 - 890, W, H]


def folha(pdf, pg=1):
    """Caixa da folha para recorte. Com PyMuPDF, a folha até a moldura (o carimbo é apagado no recorte); sem ele, corta a faixa do carimbo."""
    import palpite_local as pl
    W, H = pl.palavras(pdf)[1].get(pg, (0, 0))
    m = _selo(pdf, pg)
    return list(m[0]) if m else [0, 0, W - 525, H] if W > 900 else [0, 0, W, (0.5 if H > W else 0.72) * H]


def sem_carimbo(pdf, pg, caixa):
    """A caixa encolhida até não pegar texto de carimbo (proprietário, CPF, CREA) fora da área que é apagada; None se não sobrar desenho."""
    fx, m = folha(pdf, pg), _selo(pdf, pg)
    x0, y0, x1, y1 = max(0, caixa[0]), max(0, caixa[1]), min(caixa[2], fx[2]), min(caixa[3], fx[3])
    for b in _l69().blocos(pdf):
        if m and b[1] >= m[1][0] and b[2] >= m[1][1]:
            continue
        if b[0] == pg and SELO.search(b[5]) and b[1] < x1 and b[3] > x0 and b[2] < y1 and b[4] > y0:
            if (x1 - b[1]) * (y1 - y0) <= (y1 - b[2]) * (x1 - x0):  # corta pelo lado que perde menos desenho
                x1 = b[1] - 5
            else:
                y1 = b[2] - 5
    return [round(v) for v in (x0, y0, x1, y1)] if x1 - x0 > 60 and y1 - y0 > 60 else None


def _pixmap(pag, c, z, selo):
    """Imagem da caixa com o carimbo apagado."""
    import camadas as cm
    fitz = cm.tem_pymupdf()
    pix = pag.get_pixmap(matrix=fitz.Matrix(z, z), clip=fitz.Rect(c), alpha=False)
    if selo:
        r = fitz.IRect(*(int(v * z) for v in selo)) & fitz.IRect(pix.x, pix.y, pix.x + pix.width, pix.y + pix.height)
        if not r.is_empty:
            pix.set_rect(r, (255, 255, 255))
    return pix


def _rec(pdf, pg, caixa, destino, nome, dpi=110, lado=2200):
    c = sem_carimbo(pdf, pg, caixa) if destino else None
    if not c:
        return None
    dpi, m = min(dpi, int(lado * 72 / max(c[2] - c[0], c[3] - c[1]))), _selo(pdf, pg)
    if not m:
        return _l69()._recortar(pdf, pg, c, destino, nome, dpi)
    import camadas as cm
    os.makedirs(destino, exist_ok=True)
    arq = os.path.join(destino, nome + ".jpg")
    _pixmap(cm.tem_pymupdf().open(pdf)[pg - 1], c, dpi / 72, m[1]).save(arq)
    return arq


def _em_volta(b, folga=260):
    return [max(0, b[1] - folga), max(0, b[2] - folga), b[3] + folga, b[4] + folga]


def _juntos(bs, folga=60):
    return [max(0, min(b[1] for b in bs) - folga), max(0, min(b[2] for b in bs) - folga), max(b[3] for b in bs) + folga, max(b[4] for b in bs) + folga]


def _ver(arqs, rel):
    arqs = [a for a in arqs if a]
    return ": " + ", ".join(rel(a) for a in arqs) if arqs else ""


# ------------------------------------------------------------------ pares de prancha (lição 120)

def pares(antes, depois):
    """[(prancha nova, a anterior dela ou None)]. Um para um, do mesmo tipo, pela quantidade de palavras em comum: a que sobra é prancha nova,
    sem par, e não pode ser recortada pelas coordenadas de outra."""
    import palpite_local as pl
    pal = lambda f: {w[0] for v in pl.palavras(f)[0].values() for w in v if len(w[0]) > 2}  # noqa: E731
    A, D = {f: pal(f) for f in antes}, {f: pal(f) for f in depois}
    notas = sorted(((len(D[d] & A[a]), d, a) for d in D for a in A if _tipo(a) == _tipo(d) and len(D[d] & A[a]) >= 0.15 * max(1, len(D[d] | A[a]))), reverse=True)
    out, usadas = {}, set()
    for _n, d, a in notas:
        if d not in out and a not in usadas:
            out[d] = a
            usadas.add(a)
    return [(d, out.get(d)) for d in depois]


def linhas_novas(prs, tem_antes, destino, rel):
    import licoes_46_67 as l46
    L = []
    for i, d in enumerate([d for d, a in prs if a is None] if tem_antes else []):
        cx = l46.area_de_desenho(d) if i < 6 else None
        arq = _rec(d, 1, cx, destino, "prancha_nova_%02d" % (i + 1)) if cx else None
        L.append("   Prancha nova, sem par na análise anterior: %s%s. Não comparar com a planta geral (lição 120)." % (_l69()._base(d), _ver([arq], rel)))
    return L


# ------------------------------------------------------------------ documentos e laudo (lições 106 a 108, 122 e 123)

def comprovantes(api):
    """Números dos arquivos de comprovante da edificação, do mais novo ao mais antigo."""
    import licoes_46_67 as l46
    return sorted((i for t, i, _d, _v in l46.arquivos_do_processo(api)[0] if t == "comprovante da edificação"), reverse=True)


def interessa_comprovante(cia_txt, api):
    pede = _l69().TIPOS_DOC[2][1]
    return bool(((api or {}).get("caracteristica") or {}).get("regularizada") or re.search(pede, _l69().exigencias(cia_txt)))


def baixar_comprovantes(pasta, api, buscar, cia_txt, anterior=None):
    """O comprovante atual e o anterior, para comparar e extrair o que ele declara. buscar(id) -> bytes."""
    n = 0
    if interessa_comprovante(cia_txt, api):
        for i in list(dict.fromkeys(comprovantes(api)[:2] + comprovantes(anterior)[:1])):
            if not _l69()._doc_local(pasta, i):
                os.makedirs(os.path.join(pasta, "documentos"), exist_ok=True)
                dados = buscar(i)
                with open(os.path.join(pasta, "documentos", "%d-comprovante.pdf" % i), "wb") as fh:
                    fh.write(dados)
                n += 1
    return n


def extrato(txt):
    """O que o comprovante declara, sem nome, CPF/CNPJ nem endereço (lição 106)."""
    l69 = _l69()
    t = " ".join((txt or "").split())
    data = r"((?!26/12/2013|26 de dezembro de 2013)(?:\d{2}/\d{2}/\d{4}|\d{1,2} de [a-zç]+ de \d{4}))"  # a data da lei não é a de emissão
    m = re.search(r"(?:emiss[ãa]o|emitid[ao]|expedid[ao])\D{0,25}" + data, t, re.I) or re.search(r"[A-Za-zÀ-ú/]+,\s*(?:em\s+)?" + data, t, re.I)
    return {"emissao": m.group(1) if m else None, "areas": list(dict.fromkeys(a for a in l69.AREA.findall(t)))[:6],
            "atividades": [a for a in ATIVIDADES if re.search(r"\b%s\b" % a, t, re.I)] + sorted(set(l69.DIVISAO.findall(t))), "cita_2013": bool(CARTA.search(t) or re.search(r"26 de dezembro de 2013", t, re.I)),
            "datas": l69.dados_do_comprovante(txt)["datas"]}


def _nome_de_versao(api, i):
    """O nome do arquivo sugere versão nova? Só a palavra que sugere, nunca o nome."""
    a = ((api or {}).get("caracteristica") or {}).get("arquivo") or {}
    m = re.search(r"retific\w*|corrigid\w*|atualizad\w*|\bnov[ao]\b|\brev\W?\d+|\bv\d+\b|vers[ãa]o", str(a.get("nomeArquivo") or "").replace("_", " "), re.I) if a.get("id") == i else None
    return m.group(0).lower() if m else None


def linhas_comprovante(cia_txt, api, anterior, pasta):
    import licoes_reanalise as lr
    car = (api or {}).get("caracteristica") or {}
    if not api or not interessa_comprovante(cia_txt, api):
        return []
    ids = comprovantes(api)
    arq = _l69()._doc_local(pasta, ids[0]) if ids else None
    L, dado = [], None
    if not arq:
        L.append("?? Comprovante da edificação não lido (%s): perguntar ao analista o que ele declara (lição 122)." % ("arquivo %d não está na pasta" % ids[0] if ids else "nenhum no processo"))
    else:
        txt = lr.texto_pdf(arq)
        if len(txt.split()) < 15:
            L.append("?? Comprovante da edificação não lido (arquivo %d é imagem, sem texto): abrir o arquivo (lição 122)." % ids[0])
        else:
            dado = extrato(txt)
            L.append("   Comprovante %d: emissão %s; áreas %s; atividades citadas: %s; cita 26/12/2013: %s (lições 106 e 122)." % (
                ids[0], dado["emissao"] or "não identificada", ", ".join(a + " m²" for a in dado["areas"]) or "nenhuma", ", ".join(dado["atividades"]) or "nenhuma", "sim" if dado["cita_2013"] else "não"))
        velho = next((i for i in comprovantes(anterior) + ids[1:] if i != ids[0]), None)
        va = _l69()._doc_local(pasta, velho) if velho else None
        L.append("   Comprovante, impressão digital do arquivo: %s; anterior: %s (lição 106)." % (
            _hash(arq), ("%s, %s" % (_hash(va), "IGUAL" if _hash(va) == _hash(arq) else "diferente")) if va else "não há outro no processo" if not velho else "não baixado"))
        nv = _nome_de_versao(api, ids[0])
        if nv:
            L.append("?? O nome do arquivo do comprovante sugere versão nova (\"%s\"): conferir a data de emissão (lição 106)." % nv)
    if car.get("regularizada"):
        divs = sorted({(o.get("cnae") or {}).get("divisao") or "?" for o in car.get("ocupacoes") or [] if o.get("ocupacao") == "PREDOMINANTE"})
        if len(divs) > 1:
            L.append("?? Existente regularizada com %d ocupações predominantes. Preencher: %s. Sem comprovação de área e atividade até 26/12/2013, perguntar ao analista, mesmo com laudo "
                     "deferido (RT 05 Parte 07, 6.2.1.2.1) (lição 123)." % (len(divs), "; ".join("%s | atividade comprovada: ? | data: ?" % d for d in divs)))
    return L


def linhas_laudo(api, eventos):
    """Resultado e data de todo laudo (lição 107) e a compensatória deferida que não está no campo 4 (lição 108)."""
    import licoes_reanalise as lr
    ev = [e for e in eventos or [] if e.get("tipo") == "inviabilidade"]
    if not ev and not ((api or {}).get("especSeguranca") or {}).get("laudo"):
        return []
    no4, fora = lr.compensatorias(api)
    L = ["   Laudos de inviabilidade do processo: %s. Compensatórias citadas no laudo do cadastro: %s (lição 107)." % (
        "; ".join("%s %s" % ((e.get("data") or "?")[:10], (e.get("resultado") or "sem resultado").lower()) for e in ev) or "resultado não encontrado, perguntar ao analista",
        ", ".join(no4 + fora) or ("há seção de compensatórias, mas não reconheci a medida: ler o texto (lição 202)" if lr.trecho_compensatorias(api) else "o laudo não tem seção com esse título"))]
    if lr.trecho_compensatorias(api):
        L.append("   Trecho das compensatórias no laudo: \"%s\" (lição 202)." % _l69()._curto(lr.trecho_compensatorias(api), 900))
    ultimo = _l69()._sa(ev[-1].get("resultado") or "") if ev else ""
    if fora and re.search(r"\bdeferi|\baprova|homolog", ultimo) and not re.search(r"indefer|n[ãa]o aprov", ultimo):
        L.append("!! Laudo deferido e compensatória fora do campo 4: %s. Perguntar ao analista antes de concluir: a medida foi aceita no lugar da que é inviável; sem ela no PPCI, "
                 "a vistoria não a cobra. Notificar (CIA) ou aceitar (CA)? (RT 05 Parte 07, 5.6.2 e Anexo B) (lição 108)." % ", ".join(fora))
    return L


# ------------------------------------------------------------------ silos e implantação (lições 110 a 114)

def silos(pdfs):
    """{rótulo: (valor, "m³" ou "t", pdf, bloco)}; o mesmo silo em duas pranchas conta uma vez."""
    out = {}
    for f in pdfs:
        for b in _l69().blocos(f):
            t = b[5].replace(" | ", " ")
            ms = list(re.finditer(r"\bsilo\b[\s\-–nº°.]*(\d{1,3}|[A-Z]\b)?", t, re.I))
            v = list(re.finditer(r"(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)\s*(m³|m3\b|ton\w*|t\b)", t, re.I))
            for m, q in zip(ms, v):
                nome = "Silo " + (m.group(1) or "?").lstrip("0") if m.group(1) else "Silo sem número (%d, %d)" % (b[1], b[2])
                un = "m³" if q.group(2).lower().startswith("m") else "t"
                s = q.group(1)
                n = float(s.replace(".", "").replace(",", ".")) if "," in s or re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s) else float(s)
                if nome not in out or (un == "t" and out[nome][1] != "t"):
                    out[nome] = (n, un, f, b)
    return out


def linhas_silos(cia_txt, pdfs, destino, rel):
    if not re.search(r"\bsilos?\b", _l69().exigencias(cia_txt) + " " + " ".join(_texto(f) for f in pdfs), re.I):
        return []
    s = silos(pdfs)
    L = []
    if s:
        t, m3 = sum(v[0] for v in s.values() if v[1] == "t"), sum(v[0] for v in s.values() if v[1] == "m³")
        lo, hi = (t + m3 * d for d in DENSIDADES)
        L.append("?? Silos na planta: %s. Soma: %s%s = %.0f a %.0f t, com densidade SUPOSTA de %.1f a %.1f t/m³ (a RT 22 não traz). %s (RT 22/2023, 2.3, a) (lição 110)." % (
            "; ".join("%s %g %s" % (k, v[0], v[1]) for k, v in sorted(s.items())), "%g t" % t if t else "", (" + " if t else "") + "%g m³" % m3 if m3 else "", lo, hi, *DENSIDADES,
            "Acima de 50 t em qualquer hipótese: sem dispensa; confirmar com o analista a inclusão do M-5 e das medidas da RT 22" if lo > 50 else
            "Pode passar de 50 t: pedir a capacidade em toneladas" if hi > 50 else "Até 50 t: a dispensa ainda depende da finalidade (ração animal em granja ou agricultura familiar)"))
    elif re.search(r"\bsilos?\b", _l69().exigencias(cia_txt), re.I):
        L.append("?? A CIA cita silo e não achei volume nem capacidade no texto da planta: ler nos recortes (RT 22/2023, 2.3, a) (lição 110).")
    grupos = []
    alvo = [(v[2], v[3]) for v in s.values()] or [(f, b) for f in pdfs for b in _l69().blocos(f) if re.search(r"\bsilos?\b", b[5], re.I)][:12]
    for f, b in sorted(alvo, key=lambda x: (x[0], round(x[1][2] / 40), x[1][1])):  # por fileira
        g = grupos[-1] if grupos else None
        if g and g[0] == f and abs(g[1][-1][2] - b[2]) < 40 and b[1] - g[1][-1][1] < 250:
            g[1].append(b)
        else:
            grupos.append((f, [b]))
    arqs = [_rec(f, bs[0][0], _juntos(bs, 70), destino, "silo_%02d" % (i + 1), 170) for i, (f, bs) in enumerate(grupos[:8])]
    if any(arqs):
        L.append("   Recorte por fileira de silos, para ler o rótulo de toneladas desenhado em linhas (lição 111)%s." % _ver(arqs, rel))
    return L


FORA_EDIF = re.compile(r"terreno|matr[íi]cula|gleba|\blote\b|[áa]rea total|verde|permeável|remanescente|estacionamento|p[áa]tio|\bAPP\b|recuo|\brua\b|avenida|rodovia|projetad", re.I)


def edificacoes(implantacoes):
    """[(área em m², rótulo)] do que tem área escrita na implantação, fora terreno e pátio."""
    out = {}
    for f in implantacoes:
        cam = texto_todo(f)[1]
        fontes = [b[5] for b in _l69().blocos(f)] + [cam[max(0, m.start() - 45):m.end()] for m in _l69().AREA.finditer(cam)]
        for t in fontes:
            a = _l69().AREA.findall(t)
            if len(a) >= 1 and not FORA_EDIF.search(t):
                v = _num(a[-1])
                if 20 <= v <= 60000 and v not in out:
                    out[v] = _l69()._curto(re.sub(r"[·|]", " ", t), 60)
    return sorted(out.items(), reverse=True)


def linhas_implantacao(cia_txt, pdfs, api, iguais):
    l69, L = _l69(), []
    imp, pl_, co = (_so(pdfs, t) for t in ("implantacao", "planta", "corte"))
    ex = l69.exigencias(cia_txt)
    if not imp:
        return []
    if pl_ and re.search(r"planta\s+baixa|\bcortes?\b|representa", ex, re.I):
        no = {_num(a) for f in pl_ for x in texto_todo(f) for a in l69.AREA.findall(x)}
        ed = edificacoes(imp)
        falta = [(v, r) for v, r in ed if not any(abs(v - n) < 0.06 for n in no)]
        if falta and len(ed) <= 12:
            L.append("?? Área da implantação que não aparece em nenhuma planta baixa nova: %s. Se for edificação, a exigência é a planta baixa que falta, com a área, em item próprio "
                     "(RT de Implantação, 6.3.6.1.2, b) (lição 112)." % "; ".join("%.2f m² (\"%s\")" % x for x in falta[:6]))
    if re.search(r"\bcortes?\b", ex, re.I):
        tit = sorted({l69._curto(m.group(0), 60) for f in co for m in re.finditer(r"\b(?:CORTE|FACHADA|ELEVA[ÇC][ÃA]O|VISTA)\b[^|·\n]{0,45}", _texto(f), re.I)})
        L.append("?? Item de cortes. Títulos na prancha de corte: %s. Edificações e silos da implantação: %s. Dizer quais já têm corte e reiterar só os que faltam (RT de "
                 "Implantação, 6.3.6.1.2, c) (lição 113)." % ("; ".join(tit[:12]) or "nenhum no texto, ver a imagem", "; ".join(["%.2f m²" % v for v, _r in edificacoes(imp)[:8]] + sorted(silos(imp))[:12]) or "sem área escrita"))
    txt = " ".join(texto_todo(f)[0] + " " + texto_todo(f)[1] for f in imp)
    sem = [n for n, p in (("logradouro ou via pública", r"logradouro|\brua\b|\bR\.\s|avenida|\bAV\b\.?|rodovia|estrada|\bRSC?\W?\d{3}|\bBR\W?\d{3}|via p[úu]blica|travessa"),
                          ("acesso de viaturas", r"viatura|\bacesso\b|(?<!\w)AV\s*-|entrada de ve[íi]culo")) if not re.search(p, txt, re.I)]
    med = any("viatura" in ((m.get("tipo") or {}).get("nome") or "").lower() for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or [])
    if sem and len(txt.split()) >= 60 and (med or any(f in iguais for f in imp)):  # prancha igual é a que ninguém reabre
        L.append("?? Aviso: a implantação%s não escreve %s. Olhar a imagem; notificar é decisão do analista (RT 10/2024, 5.1.1 a 5.1.3) (lição 114)." % (
            " (idêntica à anterior)" if any(f in iguais for f in imp) else "", " nem ".join(sem)))
    return L


# ------------------------------------------------------------------ texto, antes × depois (lições 115, 128 e 134)

def linhas_termos(cia_txt, antes, depois):
    """Texto entre aspas da CIA, áreas da implantação e a nota do Anexo D, no texto e nas camadas, antes e depois."""
    l69 = _l69()
    if not antes or not depois:
        return []
    ex = l69.exigencias(cia_txt)
    aspas = [" ".join(t.split()) for t in re.findall(r"[\"“]([^\"“”]*)[\"”]", ex)]
    termos = [t for t in aspas if 4 <= len(t) <= 45 and not re.match(r"(?:\d\.\s*)?(?:medidas? de|sa[íi]da de|an[áa]lise|no campo|para\b|outros)", t, re.I)] + (["Anexo D"] if re.search(r"anexo\s+[\"“']?d\b", ex, re.I) else [])
    termos += [("%.2f" % v).replace(".", ",") for v, _r in edificacoes(_so(depois, "implantacao"))[:6]]
    lado = [[tuple(l69._sa(x).replace(".", "") for x in texto_todo(f)) for f in fs] for fs in (antes, depois)]
    def conta(t, txts):  # o maior dos dois em cada prancha: a mesma palavra está no texto e na camada
        p = r"(?<!\d)" + re.escape(l69._sa(t).replace(".", "")) + r"(?!\d)"
        return sum(max(len(re.findall(p, a)), len(re.findall(p, b))) for a, b in txts)
    res = [(t, conta(t, lado[0]), conta(t, lado[1])) for t in dict.fromkeys(termos)]
    L = ["   Texto entre aspas da CIA e áreas da implantação, no texto e nas camadas das pranchas (antes → depois): %s (lições 115 e 128)." % "; ".join(
        "%s %d→%d" % r for r in res[:16])] if res else []
    a, d = (sum(max(len(ANEXO_D.findall(x)) for x in texto_todo(f)) for f in fs) for fs in (antes, depois))
    if a > d:
        L.append("?? Nota de porta mantida aberta / Anexo D: %d antes, %d agora. Na porta que perdeu a nota, conferir o sentido de abertura desenhado; sem ele, propor exigência "
                 "nova, não REITERO (RT 05 Parte 1.1, Tabela L.1) (lição 134)." % (a, d))
    return L


# ------------------------------------------------------------------ detecção e população (lições 116 a 118, 135 e 137)

def linhas_deteccao(antes, depois):
    pad = re.compile(r"\bdetec(?:tor|tores|[çc][ãa]o)\b", re.I)
    a, d = (sum(len(pad.findall(_texto(f))) for f in fs) for fs in (antes, depois))
    if not antes or d <= a:
        return []
    onde = [_l69()._curto(b[5], 90) for f in depois for b in _l69().blocos(f) if pad.search(b[5])]
    return ["?? Detecção entrou ou aumentou no texto da planta (%d → %d): %s. Se cobre só uma unidade, conferir o isolamento de riscos com as vizinhas: a detecção alcança todos os "
            "ambientes, salvo as exceções (RT 18, 9.4) (lição 116). Isto é abrangência, não cobrança de detector em planta." % (a, d, "; ".join("\"%s\"" % x for x in dict.fromkeys(onde[:4])))]


POP_IGUAL = re.compile(r"POP(?:ULA[ÇC][ÃA]O|\.)?\s*[:=]\s*(\d{1,3}\.\d{3}|\d{1,5})(?![\d,])(?!\s*PESSOAS?\s*/)", re.I)


def compartimentos(pdf):
    """[(nome, divisão, área, pessoas, página, caixa)]: os da lição 88 mais os rótulos "População = 5" sem a palavra pessoas."""
    l69 = _l69()
    regs = [(t, dv, a, p, pg, cx) for dv, a, p, t, pg, cx in l69.rotulos_populacao(pdf)]
    caixas = {r[5] for r in regs}
    for b in l69.blocos(pdf):
        ar, po = l69.AREA.findall(b[5]), POP_IGUAL.findall(b[5])
        if len(ar) == 1 and len(po) == 1 and b[1:5] not in caixas and not re.search(r"popula[çc][ãa]o\s+total", b[5], re.I):
            dv = re.search(r"\b([A-M])-?(\d{1,2})\b", b[5])
            regs.append((b[5], "%s-%s" % dv.groups() if dv else None, _num(ar[0]), int(po[0].replace(".", "")), b[0], b[1:5]))
    out = []
    for t, dv, a, p, pg, cx in regs:
        nome = re.split(r"\bA\s*[=:]|\b[ÁA]REA|\d+[.,]\d+\s*m|\bPOP|\b[A-M]-?\d{1,2}\b|\bOcupa", t.replace(" | ", " "), flags=re.I)[0].strip(" -:|.")
        out.append((_l69()._sa(nome)[:40], dv, a, p, pg, cx))
    return out


def linhas_populacao(cia_txt, prs, api, destino, rel):
    import licoes_46_67 as l46
    import licoes_reanalise as lr
    L, mudou, k = [], [], 0
    for d, a in prs:
        if a is None or _tipo(d) != "planta":
            continue
        da, dd = compartimentos(a), compartimentos(d)
        conta = Counter(x[0] for x in dd)
        for n, dv, ar, p, _pg, _cx in dd:
            v = [x for x in da if x[0] == n]
            if n and conta[n] == 1 and len(v) == 1 and (v[0][3] != p or abs(v[0][2] - ar) > 0.005):
                mudou.append((p < v[0][3], "%s%s: %d → %d pessoas, %.2f → %.2f m²" % (n, " (%s)" % dv if dv else "", v[0][3], p, v[0][2], ar)))
    if mudou:
        cai = any(m[0] for m in mudou)
        L.append("?? Compartimentos com população ou área mudada: %s.%s (lição 117)." % ("; ".join(m[1] for m in sorted(mudou, reverse=True)[:10]),
                 " Onde caiu, procurar nota que explique; sem ela, propor o pedido: \"Deverá ser esclarecido o critério adotado para a redução da população do compartimento X, conforme a "
                 "Tabela 1 do Anexo A da RTCBMRS nº 11, Parte 01/2016\"" if cai else ""))
    plantas = [d for d, _a in prs if _tipo(d) == "planta"]
    for d in plantas:
        for n, dv, ar, p, pg, cx in compartimentos(d):
            apoio = p in (math.floor(ar / 7), math.ceil(ar / 7))  # Nota H: cozinha e apoio, 1 pessoa/7 m²
            if dv == "F-8" and p < math.floor(ar) and not apoio and k < 3:
                k += 1
                lado = max(260, 1.4 * math.sqrt(ar) * 72 / 0.0254 / 100)  # 1:100: parede a parede com folga
                x, y = (cx[0] + cx[2]) / 2, (cx[1] + cx[3]) / 2
                arq = _rec(d, pg, [max(0, x - lado), max(0, y - lado), x + lado, y + lado], destino, "f8_inteiro_%02d" % k, 150)
                L.append("?? %s (F-8): %d pessoas para %.2f m², abaixo de 1 pessoa/m². Contar os assentos no compartimento inteiro%s (RT 11, Anexo A, Nota N) (lição 118)." % (n or "compartimento", p, ar, _ver([arq], rel)))
    import populacao_rotulos  # 30/12/2026 (lição 196): total, limite do laudo e quadro de saída não entram na soma dos compartimentos
    sol = ((api or {}).get("caracteristica") or {}).get("populacaoTotal")
    pr = populacao_rotulos.conta(plantas, sol)
    soma = pr["soma"]
    if plantas and not pr["n"] and any(re.search(r"\bpop\b|popula[çc]|pessoa", _texto(d), re.I) for d in plantas):
        L.append("?? A planta fala em população, mas não li nenhum rótulo de compartimento: a contagem falhou, não é soma zero. Somar no recorte (lição 197).")
    if sol and soma and not pr["bate"]:
        lim = l46.limites_do_laudo(api)[0]
        L.append("?? População total: SOL %d, soma dos compartimentos da planta %d (%s; lição 196). Levar ao analista a diferença de %d, mesmo que a CIA anterior não tenha apontado%s%s (RT de "
                 "Implantação, 6.3.6.1.2.4, Nota 02) (lição 137)." % (int(sol), soma, pr["frase"], abs(int(sol) - soma),
                                                                     "; o laudo limita a população, ver se explica" if lim else "",
                                                                     ". Soma muito diferente: conferir antes se faltou ler rótulo ou se entrou lotação de saída" if not 0.5 <= soma / int(sol) <= 1.5 else ""))
    if re.search(r"\bcopa\b|refeit|cozinha", _l69().exigencias(cia_txt), re.I):
        copa = [_l69()._curto(b[5], 70) for d in plantas for b in _l69().blocos(d) if re.search(r"\bcopa\b|refeit", b[5], re.I)]
        if copa:
            L.append("?? Copa ou refeitório na planta nova: %s. Se ficou como D-2, propor F-8: a Nota H só vale para B, F-6, F-8, F-10, F-11 e F-12 (RT 11, Anexo A) (lição 135)." % "; ".join(
                "\"%s\"" % c for c in dict.fromkeys(copa[:4])))
    return L


# ------------------------------------------------------------------ camadas e cor (lições 119, 124 e 125)

def recorte_da_camada(pdf, camada, destino, nome):
    """Imagem só com uma camada ligada, em volta dos traços vermelhos dela, sem a faixa do carimbo."""
    import camadas as cm
    fitz = cm.tem_pymupdf()
    doc = fitz.open(pdf)
    ocgs = doc.get_ocgs() or {}
    on = [x for x, v in ocgs.items() if (v.get("name") or "") == camada]
    if not on:
        return None
    pag = doc[0]
    fx = folha(pdf)
    rs = [fitz.Rect(x["rect"]) * pag.rotation_matrix for x in pag.get_drawings() if (x.get("layer") or "") == camada and cm._vermelho(x.get("color") or x.get("fill"))]
    rs = [r for r in rs if r.x1 < fx[2] and r.y1 < fx[3]]
    if not rs:
        return None
    cx = sem_carimbo(pdf, 1, [max(0, min(r.x0 for r in rs) - 40), max(0, min(r.y0 for r in rs) - 40), min(fx[2], max(r.x1 for r in rs) + 40), min(fx[3], max(r.y1 for r in rs) + 40)])
    if not cx:
        return None
    doc.set_layer(-1, on=on, off=[x for x in ocgs if x not in on])
    z = min(2.0, 2000 / max(cx[2] - cx[0], cx[3] - cx[1]))
    pix = _pixmap(pag, cx, z, (_selo(pdf) or (0, None))[1])
    os.makedirs(destino, exist_ok=True)
    arq = os.path.join(destino, nome + ".png")
    pix.save(arq)
    return arq


def linhas_camada_generica(depois, destino, rel):
    import camadas as cm
    ach = []
    for f in _so(depois, "planta"):
        for nome, c in cm.ler_pdf(f)["por_camada"].items():
            if GENERICA.match(nome or "") and c["vermelho"] and not (c.get("texto") or "").strip():
                ach.append((f, nome, c["vermelho"]))
    if not ach:
        return []
    ach.sort(key=lambda x: (x[1] == "0", -x[2]))
    arqs = []
    for i, (f, n, _v) in enumerate(ach[:3]):
        try:
            arqs.append(recorte_da_camada(f, n, destino, "camada_%02d" % (i + 1)))
        except Exception:  # noqa: BLE001 — sem o recorte fica o aviso
            continue
    return ["?? Camada de nome genérico com traços vermelhos e nenhum texto em planta baixa: %s. Pode ter símbolo de medida na camada errada: ver só essa camada%s (lição 119)." % (
        "; ".join("%s em %s (%d traços)" % (n, _l69()._base(f), v) for f, n, v in ach[:6]), _ver(arqs, rel))]


def vermelhos(f):
    import camadas as cm
    return {k or "(fora de camada)": v["vermelho"] for k, v in cm.ler_pdf(f)["por_camada"].items() if v["vermelho"]}


COR = re.compile(r"hachur|\bcor\b|\bvermelh", re.I)


def linhas_cor(cia_txt, prs, destino, rel):
    """Hachura e cor: recorte da implantação, antes e depois, e traços vermelhos por camada (lições 124 e 125)."""
    if not COR.search(_l69().exigencias(cia_txt)):
        return []
    L, arqs = [], []
    for i, (d, a) in enumerate([p for p in prs if _tipo(p[0]) == "implantacao"][:2]):
        for lado, f in (("antes", a), ("depois", d)):
            if not f:
                continue
            arqs.append(_rec(f, 1, folha(f), destino, "cor_%02d_%s" % (i + 1, lado), 150))  # a implantação inteira: o rótulo da área pode ser só o título
    L.append(("   Hachura ou cor: recorte da implantação%s (lição 124)." % _ver(arqs, rel)) if any(arqs) else
             "!! Item de hachura ou cor e nenhum recorte saiu: abrir a implantação antes de concluir (lição 124).")
    tr = []
    for d, a in prs:
        if a:
            va, vd = vermelhos(a), vermelhos(d)
            dif = ["%s %d→%d" % (k, va.get(k, 0), vd.get(k, 0)) for k in sorted(set(va) | set(vd)) if va.get(k, 0) != vd.get(k, 0)]
            if dif:
                tr.append((_tipo(d) != "implantacao", "%s: %s" % (_l69()._base(d), ", ".join(dif[:5]))))
    if tr:
        L.append("   Traços vermelhos por camada (antes → depois): %s. Indício, não substitui o recorte (lição 125)." % "; ".join(t for _o, t in sorted(tr)[:4]))
    return L


# ------------------------------------------------------------------ escala (lição 127)

COTA = re.compile(r"^\d{1,4}[.,]\d{1,2}$")


def escala_real(pdf):
    """(denominador, pares que concordam, pares ao todo) pela cadeia de cotas: entre os meios de duas cotas vizinhas há a metade da soma delas.
    None se não houver cota vizinha."""
    import palpite_local as pl
    c, todos = Counter(), []
    for v in pl.palavras(pdf)[0].values():
        ns = [((w[1] + w[3]) / 2, (w[2] + w[4]) / 2, float(w[0].replace(",", ".")), (w[4] - w[2]) > (w[3] - w[1])) for w in v if COTA.match(w[0])]
        for vert in (False, True):
            g = sorted(((y, x, n) if vert else (x, y, n) for x, y, n, q in ns if q == vert), key=lambda t: (round(t[1] / 3), t[0]))
            for a, b in zip(g, g[1:]):
                if abs(a[1] - b[1]) < 2 and 8 < b[0] - a[0] < 900:
                    for u in (1, .01):  # metros ou centímetros
                        e = (a[2] + b[2]) / 2 * u * 72 / .0254 / (b[0] - a[0])
                        if 15 < e < 3000:
                            todos.append(e)
                            c[round(math.log(e) / .02)] += 1
    if not todos:
        return None
    n = lambda k: c[k - 1] + c[k] + c[k + 1]  # noqa: E731
    k = max(c, key=n)
    perto = sorted(e for e in todos if abs(math.log(e) / .02 - k) <= 1.5)
    return round(perto[len(perto) // 2]), len(perto), len(todos)


def formato(pdf):
    import palpite_local as pl
    W, H = (round(v / 72 * 25.4) for v in pl.palavras(pdf)[1][1])
    for n, (a, b) in (("A0", (1189, 841)), ("A1", (841, 594)), ("A2", (594, 420)), ("A3", (420, 297)), ("A4", (297, 210))):
        if abs(max(W, H) - a) <= 3 and abs(min(W, H) - b) <= 3:
            return n
    return "%d x %d mm" % (W, H)


def linhas_escala(cia_txt, prs):
    if not re.search(r"\bescala\b", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for d, a in prs:
        lados = []
        for lado, f in (("antes", a), ("depois", d)):
            if f:
                e, selo = escala_real(f), list(dict.fromkeys(re.findall(r"\b1\s?[:/]\s?(\d{2,4})\b(?!\s*[-–/]\s*\d)", re.sub(r"1\s?/\s?20[12]\d\b", "", _texto(f)))))[:3]
                lados.append("%s: folha %s, selo %s, cotas %s" % (lado, formato(f), ", ".join("1:" + s for s in selo) or "sem escala no texto",
                             "≈ 1:%d (%d de %d pares%s)" % (e + (", fraco" if e[1] < 4 or e[1] * 2 < e[2] else "",)) if e else "sem cadeia para medir"))
        L.append("?? Escala de %s: %s. Indício: confirmar por cota (lição 127)." % (_l69()._base(d), "; ".join(lados)))
    return L


# ------------------------------------------------------------------ placa, corte, descarga e área técnica (lições 129 a 133)

def linhas_placa(cia_txt, depois, destino, rel):
    import licoes_46_67 as l46
    import palpite_local as pl
    ex, L, k = _l69().exigencias(cia_txt), [], 0
    for num in list(dict.fromkeys(re.findall(r"placa\w*[^.;,]{0,30}?\bn\s?[º°o.]{1,2}\s*(\d{1,3})\b", ex, re.I)))[:3]:
        ach = []
        for f in _so(depois, "planta"):
            ws, tam = pl.palavras(f)
            outro = {(pg, round(b[1]), round(b[2])): 1 for pg, v in ws.items() for a, b in zip(v, v[1:]) if re.fullmatch(r"box|vaga|garagem|sala|apto\.?|loja|unidade", a[0])}
            for pg, v in ws.items():
                for w in v:
                    x, y = (w[1] + w[3]) / 2, (w[2] + w[4]) / 2
                    if re.fullmatch(r"(?:n\s?[º°o.]{0,2})?%s" % num, w[0].strip(".,;:()")) and not outro.get((pg, round(w[1]), round(w[2]))) and not _l69().na_legenda(v, tam[pg], x, y) and x < tam[pg][0] - 525 * (tam[pg][0] > 900):
                        ach.append((f, pg, x, y))
        if 0 < len(ach) <= 6:
            arqs = [_rec(f, pg, [max(0, x - 200), max(0, y - 200), x + 200, y + 200], destino, "placa_%s_%02d" % (num, i + 1), 170) for i, (f, pg, x, y) in enumerate(ach[:4])]
            L.append("   Placa nº %s: %d ponto(s) com esse número fora da legenda%s (lição 129)." % (num, len(ach), _ver(arqs, rel)))
            continue
        arqs = []
        for f in _so(depois, "planta"):  # número desenhado em linhas: a prancha em quadros ampliados
            cx = l46.area_de_desenho(f) if k < 8 else None
            if cx:
                mx, my = (cx[0] + cx[2]) / 2, (cx[1] + cx[3]) / 2
                for q in ([cx[0], cx[1], mx, my], [mx, cx[1], cx[2], my], [cx[0], my, mx, cx[3]], [mx, my, cx[2], cx[3]]):
                    k += 1
                    arqs.append(_rec(f, 1, q, destino, "placa_quadro_%02d" % k, 170))
        L.append("?? Placa nº %s: %s no texto da planta. Procurar nos quadros ampliados%s (lição 129)." % (num, "%d ocorrências" % len(ach) if ach else "número não encontrado", _ver(arqs, rel)))
    return L


def linhas_corte(cia_txt, prs, api, destino, rel):
    if not re.search(r"\bfachadas?\b|\bcortes?\b", _l69().exigencias(cia_txt), re.I):
        return []
    arqs, tit = [], []
    for i, (d, a) in enumerate([p for p in prs if _tipo(p[0]) == "corte"][:3]):
        tit += re.findall(r"\b(?:FACHADA|ELEVA[ÇC][ÃA]O|CORTE)\b[^|·\n]{0,35}", _texto(d), re.I)
        for lado, f in (("antes", a), ("depois", d)):
            if f:
                arqs.append(_rec(f, 1, folha(f), destino, "corte_%02d_%s" % (i + 1, lado), 110, 3000))
    fach = sorted({_l69()._curto(t, 45).upper() for t in tit if re.match(r"fachada|eleva", t, re.I)})
    c = (api or {}).get("caracteristica") or {}
    sep = c.get("separacaoHorizontalAreas") or c.get("separacaoVerticalAreas")
    return ["?? Item de corte ou fachada. Elevações com título no texto: %s. Desenho da prancha de corte, sem o carimbo%s. Listar as laterais que faltam: fachada de todas só se exige com "
            "isolamento por separação de áreas (no SOL: %s) (RT de Implantação, 6.3.6.1.2, d, e 6.3.6.1.2.1) (lição 130)." % (
                "; ".join(fach[:8]) or "nenhuma", _ver(arqs, rel) or ": sem recorte, abrir o PDF", "sim" if sep else "não marcado")]


def linhas_descarga(cia_txt, depois, destino, rel):
    if not re.search(r"\bdescarga\b", _l69().exigencias(cia_txt), re.I):
        return []
    plantas = [f for f in _so(depois, "planta") if re.search(r"t[ée]rreo|descarga", _l69()._sa(_texto(f) + os.path.basename(f)))] or _so(depois, "planta")
    arqs = []
    for f in plantas[:3]:
        fx = folha(f)
        bs = [b for b in _l69().blocos(f) if b[0] == 1 and b[3] < fx[2] and b[4] < fx[3]]
        for e in [b for b in bs if re.search(r"\bescada\b", b[5], re.I) and len(b[5].split()) < 9 and not re.search(r"degrau|desativad|emerg|instru", b[5], re.I)][:2]:
            sai = sorted((abs(b[1] - e[1]) + abs(b[2] - e[2]), b) for b in bs if re.search(r"^sa[íi]da|\bhall\b|recep[çc]|port[ãa]o|passeio|acesso", b[5], re.I) and b is not e)
            cx = _juntos([e] + [b for dist, b in sai[:2] if dist < 1300], 150)
            cx = [cx[0], cx[1], max(cx[2], cx[0] + 700), max(cx[3], cx[1] + 700)]
            arqs.append(_rec(f, 1, [cx[0], cx[1], min(cx[2], fx[2]), min(cx[3], fx[3])], destino, "descarga_%02d" % (len(arqs) + 1), 150))
    if not any(arqs) and plantas:  # escada sem rótulo no texto: o desenho do pavimento inteiro
        import licoes_46_67 as l46
        arqs = [_rec(f, 1, l46.area_de_desenho(f) or folha(f), destino, "descarga_pav_%02d" % (i + 1), 170) for i, f in enumerate(plantas[:2])]
    return ["?? Item de descarga: seguir o trajeto da porta da escada até a fachada ou o alinhamento e ler a cota%s. Acima de 4,00 m só pelas condições da nota, até 10 m: acabamento "
            "classe I ou II-A com Dm < 100, carga de incêndio até 300 MJ/m² e sem comunicação direta com outra ocupação predominante (RT 11, 5.12.1.3 e nota) (lição 131)." % _ver(arqs[:4], rel)]


def linhas_area_tecnica(cia_txt, depois, destino, rel):
    ex, L, l69 = _l69().exigencias(cia_txt), [], _l69()
    plantas = _so(depois, "planta")
    if re.search(r"[áa]rea\W{0,2}\s*t[ée]cnica", ex, re.I):
        tec = [(f, b) for f in plantas for b in l69.blocos(f) if re.search(r"[áa]rea t[ée]cnica", b[5], re.I) and len(b[5].split()) < 16]
        fun = [(f, b) for f in plantas for b in l69.blocos(f) if FUNCIONAL.search(b[5]) and l69.AREA.search(b[5]) and len(b[5].split()) < 12]
        if not tec:  # sem a nota no texto: os nomes da prancha com mais ambiente incomum
            incomum = re.compile(r"\bSAO\b|TESOUR|ABAST|COFRE|ALMOX", re.I)
            n = Counter(f for f, b in fun if incomum.search(b[5]))
            fun = [(f, b) for f, b in fun if n and f == n.most_common(1)[0][0] and incomum.search(b[5])]
        alvo = (tec + fun if tec else fun)[:6]
        arqs = [_rec(f, b[0], _em_volta(b, 130), destino, "area_tecnica_%02d" % (i + 1), 170) for i, (f, b) in enumerate(alvo)]
        L.append("?? \"Área técnica\" na CIA. Com a nota no texto: %s. Ambientes de uso funcional: %s%s. Nome de uso funcional: propor manter a exigência (RT 01/2024, 5.4.1: só "
                 "equipamento, sem permanência humana, acesso restrito) (lição 132)." % (
                     "; ".join(dict.fromkeys(l69._curto(b[5], 50) for _f, b in tec[:8])) or "nenhum (pode estar em linhas)", "; ".join(dict.fromkeys(l69._curto(b[5], 40) for _f, b in fun[:8])) or "nenhum", _ver(arqs, rel)))
    if fora_do_calculo(ex):
        exc = [l69._curto(b[5], 70) for f in plantas for b in l69.blocos(f) if re.search(r"exclu\w*[^|]{0,25}c[áa]lculo|n[ãa]o comput", b[5], re.I)]
        L.append("?? Áreas fora do cálculo de população. Na planta: %s. O 5.3.4 da RT 11 só exclui, em D e E, sanitários, corredores e elevadores; em C e F, sanitários e elevadores. Hall "
                 "excluído em D ou E: propor exigência (lição 133)." % ("; ".join("\"%s\"" % x for x in dict.fromkeys(exc[:10])) or "nenhuma marca no texto, ver a imagem"))
    return L


def fora_do_calculo(t):
    return re.search(r"exclu[^.;]{0,60}(?:c[áa]lculo|popula)|(?:c[áa]lculo|popula)[^.;]{0,40}exclu", t or "", re.I)


def linhas_compartimentacao(cia_txt, api):
    """No SOL o subcampo só aparece verdadeiro em Compartimentação Horizontal: falso não prova que a medida foi marcada "Não" (lição 136)."""
    if not re.search(r"compartimenta", _l69().exigencias(cia_txt), re.I):
        return []
    med = [m for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or [] if "ompartimenta" in ((m.get("tipo") or {}).get("nome") or "") and not m.get("compartimentacao")]
    return ["?? %s: o subcampo \"compartimentacao\" do SOL está falso. Significado não confirmado, não prova que a medida foi marcada \"Não\": conferir na tela do SOL (lição 136)." % (
        m["tipo"]["nome"]) for m in med]


# ------------------------------------------------------------------ escadas (lição 138)

def rotas_divididas(pdfs):
    """[(soma, trechos, texto, prancha)] das rotas que param na escada e recomeçam depois dela."""
    out = {}
    for f in pdfs:
        for b in _l69().blocos(f):
            t = b[5].replace(" | ", " ")
            v = [_num(x) for x in METROS.findall(t)]
            if len(v) >= 2 and re.search(r"at[ée]\s+(?:a\s+)?escada", t, re.I) and re.search(r"(?:desde|da|a partir da)\s+(?:a\s+)?escada", t, re.I):
                out.setdefault(tuple(v), (round(sum(v), 2), v, _l69()._curto(t, 70), _l69()._base(f)))
    return list(out.values())


def linhas_escadas(depois):
    rs = rotas_divididas(depois)
    if not rs:
        return []
    txt = " ".join(_texto(f) for f in depois)
    ind = ["%s: %s" % (n, "sim" if re.search(p, txt, re.I) else "não achei no texto") for n, p in (("PCF", r"\bPCF\b|\bP-?\s?(?:60|90|120)\b|corta[- ]fogo"), (
        "escada enclausurada (NE, EP, PF)", r"enclausurad|\bescada\s+(?:EP|PF|NE)\b|prova de fuma"), ("ventilação da escada", r"ventila[çc][ãa]o[^|]{0,40}escada|escada[^|]{0,40}ventila|alç?ap[ãa]o de fuma"))]
    return ["?? Rota dividida na escada: %s. Se a escada não for enclausurada de verdade (PCF em todos os níveis, inclusive o térreo, e ventilação quando exigida), a distância é a soma: comparar "
            "com a Tabela 3 do Anexo B. No texto da planta: %s (RT 11, Tabela 3, Nota H, e 5.7) (lição 138)." % (
                "; ".join("%s (%s)" % (t, " + ".join(("%.2f" % x).replace(".", ",") for x in v) + " = %s m" % ("%.2f" % s).replace(".", ",")) for s, v, t, _f in rs[:6]), "; ".join(ind))]


# ------------------------------------------------------------------ montagem

def citacoes_extras(cia_txt, antes, depois):
    """Itens a acrescentar ao normas-citadas.txt (lições 116 e 133)."""
    out = ""
    if linhas_deteccao(antes, depois):
        out += "\n- Abrangência da detecção, item 9.4.1 e item 9.4.2 da RT CBMRS nº 18."
    if fora_do_calculo(_l69().exigencias(cia_txt)):
        out += "\n- Áreas excluídas da população, item 5.3.4 da RT CBMRS nº 11."
    return out


def linhas(cia_txt, antes, depois, api, anterior, destino, rel=lambda a: a, eventos=(), pasta=None):
    """Todas as linhas das lições 105 a 138. Cada bloco falha sozinho."""
    api, L = api or {}, []
    try:
        ha = {_hash(f) for f in antes}
        iguais = {f for f in depois if _hash(f) in ha}
        prs = pares(antes, depois)
    except Exception as e:  # noqa: BLE001
        return ["?? As conferências das lições 105 a 138 falharam ao abrir as pranchas (%s): seguir o roteiro." % e]
    mud = [p for p in prs if p[0] not in iguais]
    partes = (("comprovante", lambda: linhas_comprovante(cia_txt, api, anterior, pasta)),
              ("laudos", lambda: linhas_laudo(api, eventos)),
              ("prancha nova", lambda: linhas_novas(mud, bool(antes), destino, rel)),
              ("silos", lambda: linhas_silos(cia_txt, depois, destino, rel)),
              ("implantação", lambda: linhas_implantacao(cia_txt, depois, api, iguais)),
              ("termos", lambda: linhas_termos(cia_txt, antes, depois)),
              ("detecção", lambda: linhas_deteccao(antes, depois)),
              ("população", lambda: linhas_populacao(cia_txt, prs, api, destino, rel)),
              ("camada genérica", lambda: linhas_camada_generica(depois, destino, rel)),
              ("hachura e cor", lambda: linhas_cor(cia_txt, prs, destino, rel)),
              ("escala", lambda: linhas_escala(cia_txt, prs)),
              ("placa", lambda: linhas_placa(cia_txt, depois, destino, rel)),
              ("corte e fachada", lambda: linhas_corte(cia_txt, prs, api, destino, rel)),
              ("descarga", lambda: linhas_descarga(cia_txt, depois, destino, rel)),
              ("área técnica", lambda: linhas_area_tecnica(cia_txt, depois, destino, rel)),
              ("compartimentação", lambda: linhas_compartimentacao(cia_txt, api)),
              ("escadas", lambda: linhas_escadas(depois)))
    for nome, f in partes:
        try:
            L += f()
        except Exception as e:  # noqa: BLE001 — uma conferência não derruba as outras
            L.append("?? A conferência \"%s\" (lições 105 a 138) falhou (%s): seguir o roteiro." % (nome, e))
    return L
