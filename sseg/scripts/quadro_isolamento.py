#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
quadro_isolamento.py — lição 68: PPCI único com isolamento de riscos. Confere, edificação por edificação, a relação de medidas em
vermelho da implantação contra a tabela de exigências e o campo 4 (aprovada pelo Átila em 23/12/2026, na versão ajustada).

Conferido no PDF em 23/12/2026:
  RT de Implantação, 6.3.3.1: PPCI único com edificações isoladas leva na implantação, por linha de chamada vermelha, "relação contendo
      todas as medidas de segurança contra incêndio exigidas pela legislação vigente que cada edificação [...] isolada possuirá".
  RT de Implantação, 6.3.6.1.2.4, Nota 02: ocupação, área e população de cada compartimento vão na camada da saída. 6.3.6.1.2, c: cotas de
      altura no corte. Nenhum dispositivo pede esses dados NA implantação.
  RT 04/2022, 5.2.2: as isoladas "poderão definir separadamente as medidas"; 5.4.1.2: o que pode ser compartilhado.

Só sai pergunta ou aviso. A nota da célula e a definidora são do analista; os dois textos prontos entram depois que ele confirmar.
Uso: python3 quadro_isolamento.py <pasta do processo>
"""

import glob
import json
import os
import re
import sys
import unicodedata

NOME = re.compile(r"\b(EDIFICACAO|BLOCO|PREDIO|PAVILHAO)S?\s*(?:N[O.]*\s*)?(\d{1,2}\b|[A-Z]{1,4}\b(?:\s*[,/]\s*[A-Z]\b)*)")
MEDIDAS = (("viaturas", "acesso de viaturas", r"ACESSO D[EA]S? VIATURA"), ("estrutural", "segurança estrutural", r"SEGURANCA ESTRUTURAL"),
           ("comp_h", "compartimentação horizontal", r"COMPARTIMENTACAO HORIZONTAL"), ("comp_v", "compartimentação vertical", r"COMPARTIMENTACAO VERTICAL"),
           ("cmar", "controle de materiais", r"CONTROLE D[EO]S? MATERIA|\bCMAR\b"), ("saida", "saídas de emergência", r"SAIDAS? DE EMERG"),
           ("plano", "plano de emergência", r"PLANO DE EMERG"), ("brigada", "brigada", r"\bBRIGADA"), ("iluminacao", "iluminação", r"ILUMINACAO"),
           ("deteccao", "detecção", r"DETECCAO"), ("alarme", "alarme", r"\bALARME"), ("sinalizacao", "sinalização", r"SINALIZACAO"),
           ("extintores", "extintores", r"EXTINTOR"), ("hidrantes", "hidrantes", r"^(?!.*URBANO).*(?:HIDRANTE|MANGOTINHO)"),
           ("sprinkler", "chuveiros automáticos", r"CHUVEIRO|SPRINKLER"), ("fumaca", "controle de fumaça", r"CONTROLE DE FUMACA"))
ROTULO = {k: r for k, r, _p in MEDIDAS}
TEXTO_LISTA = ("\n- Deverá ser corrigida, na implantação (planta de localização), a relação das medidas de segurança contra incêndio da(s) edificação(ões) "
               "[identificar], indicada por linha de chamada na cor vermelha, incluindo: [medidas]. A relação deverá conter todas as medidas exigidas pela "
               "legislação vigente para cada edificação isolada, conforme Resolução Técnica de Implantação do SOL-CBMRS, item 6.3.3.1.")
TEXTO_DADOS = ("\n- Deverá ser informada, na camada (layer) da saída de emergência, a ocupação e a área de cada compartimento da(s) edificação(ões) "
               "[identificar], com a respectiva população, conforme Resolução Técnica de Implantação do SOL-CBMRS, item 6.3.6.1.2.4, Nota 02. Os dados são "
               "necessários para conferir as medidas de segurança contra incêndio de cada edificação isolada, definidas separadamente conforme RTCBMRS nº "
               "04/2022, item 5.2.2.\n\nAlternativamente, os dados poderão ser reunidos em quadro resumo por edificação na planta de implantação.")


def _sa(t):
    t = "".join(c for c in unicodedata.normalize("NFKD", str(t or "")) if not unicodedata.combining(c))
    return re.sub(r"[ \t\xa0]+", " ", t.replace("º", "o").replace("°", "o")).upper()


def nomes(t):
    """Edificações citadas no texto: {'1', '8', 'AB', 'JKL'}."""
    out = []
    for _tipo, v in NOME.findall(_sa(t)):
        v = v.strip()
        k = str(int(v)) if v.isdigit() else "".join(sorted(set(re.sub(r"[^A-Z]", "", v))))
        if k and k not in out and k not in ("DE", "DO", "DA", "EM", "NO", "NA", "AO", "COM", "SEM", "OU", "QUE", "TEM") and not (
                _tipo != "BLOCO" and k in ("A", "E", "O")):   # "edificação e..." é frase, não nome
            out.append(k)
    return out


def medida(linha):
    s = _sa(linha).strip(" -*;.:")
    return next((k for k, _r, p in MEDIDAS if re.search(p, s)), None) if 0 < len(s) < 75 else None


def _vermelho(cor):
    r, g, b = (cor >> 16) & 255, (cor >> 8) & 255, cor & 255
    return r > 150 and g < 90 and b < 90


def _dist(cx, x, y):
    return (max(cx[0] - x, 0, x - cx[2]) ** 2 + max(cx[1] - y, 0, y - cx[3]) ** 2) ** 0.5


def listas(pdf):
    """[{nome, como, divisoes, medidas, caixa}] das relações em vermelho de uma prancha de implantação. nome None = não deu para ligar."""
    import camadas as cm
    pag = cm.tem_pymupdf().open(pdf)[0]
    linhas, rotulos = [], []
    for b in pag.get_text("dict")["blocks"]:
        for l in b.get("lines") or []:
            t = "".join(s["text"] for s in l["spans"]).strip()
            if not t:
                continue
            for n in nomes(t):
                rotulos.append((n, l["bbox"]))
            if re.fullmatch(r"0\d", t):
                rotulos.append((str(int(t)), l["bbox"]))
            if any(_vermelho(s["color"]) for s in l["spans"]) and abs(l["dir"][0]) > 0.9:
                linhas.append((l["bbox"], t))
    linhas.sort(key=lambda x: (x[0][1], x[0][0]))
    grupos = []
    for bb, t in linhas:
        h = bb[3] - bb[1]
        g = next((g for g in grupos if abs(g["cx"][0] - bb[0]) < 6 * h and -h < bb[1] - g["cx"][3] < 2.5 * h and bb[0] < g["cx"][2]), None)
        if g:
            g["t"].append(t)
            g["cx"] = [min(g["cx"][0], bb[0]), g["cx"][1], max(g["cx"][2], bb[2]), max(g["cx"][3], bb[3])]
        else:
            grupos.append({"t": [t], "cx": list(bb)})
    segs = []
    try:
        for d in pag.get_drawings():
            c = d.get("color") or ()
            if len(c) == 3 and c[0] > .6 and c[1] < .35 and c[2] < .35:
                pts = [q for i in d["items"] if i[0] == "l" for q in (i[1], i[2])]
                if pts:
                    segs.append(((pts[0].x, pts[0].y), (pts[-1].x, pts[-1].y)))
    except Exception:  # noqa: BLE001 — sem as linhas, o nome sai só do título da lista
        pass
    segs = [s for s in segs if abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]) > 12]
    out = []
    for g in grupos:
        ms = [m for m in (medida(t) for t in g["t"]) if m]
        if len(set(ms)) < 3:
            continue
        cab = " ".join(t for t in g["t"] if not medida(t))
        outros = [re.sub(r"^\W+|\W+$", "", t) for t in g["t"] if re.match(r"\s*[-*•]", t) and not medida(t) and "MEDIDA" not in _sa(t)]
        n = nomes(cab)
        como = "título da lista"
        if not n:
            como, perto = "", []
            for a, b in segs:
                for p, q in ((a, b), (b, a)):
                    if _dist(g["cx"], *p) < 18 and _dist(g["cx"], *q) > 12:
                        for _i in range(4):   # segue a linha de chamada quebrada
                            prox = next((v if abs(u[0] - q[0]) + abs(u[1] - q[1]) < 3 else u for u, v in segs if (u, v) != (p, q) and (v, u) != (p, q) and
                                         min(abs(u[0] - q[0]) + abs(u[1] - q[1]), abs(v[0] - q[0]) + abs(v[1] - q[1])) < 3), None)
                            if not prox:
                                break
                            p, q = q, prox
                        perto += [(_dist(cx, *q), r) for r, cx in rotulos]
            if perto and min(perto)[0] < 0.05 * pag.rect.width:
                n, como = [min(perto)[1]], "linha de chamada, confirmar"
        resto = "" if n else re.sub(r"[*\s-]*(?:RELACAO|MEDIDAS?).*", "", _sa(cab)).strip()[:40]
        out.append({"nome": n[0] if n else None, "titulo": resto, "como": como, "divisoes": sorted(set(re.findall(r"\b[A-M]-\d{1,2}\b", _sa(cab)))),
                    "medidas": sorted(set(ms)), "outros": outros, "caixa": [round(x) for x in g["cx"]]})
    return out


def _num(s):
    return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)


def dados_das_plantas(textos, api):
    """{edificação: {area, pop, divisoes, tipo}} do texto das plantas baixas. textos: [(rótulo da prancha, texto)]. Só o que está escrito com o
    nome da edificação: "ÁREA CONSTRUÍDA" perto do título dela, ou a prancha inteira quando ela trata de uma só."""
    c = (api or {}).get("caracteristica") or {}
    do_todo = [x for x in (c.get("areaConstruida"), c.get("areaProtegida")) if x]
    no_sol = set()
    for o in c.get("ocupacoes") or []:
        d = (o.get("cnae") or {}).get("divisao") or ""
        m = re.match(r"([A-M])-(\d+) a \1-(\d+)$", d)
        no_sol |= {"%s-%d" % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(3)) + 1)} if m else {d}
    out = {}
    for rot, txt in textos:
        s = _sa(txt)
        tit = [m for m in re.finditer(r"[^\n]*(?:PLANTA|PAVIMENTO)[^\n]*|[^\n]+(?=\n\s*ESCALA)", s) if nomes(m.group(0))]
        fim = {m.start(): min(m.end() + 120, k.start() if k else len(s)) for m, k in zip(tit, tit[1:] + [None])}   # até o próximo título
        ns = nomes(rot.replace("_", " ")) or list(dict.fromkeys(n for m in tit for n in nomes(m.group(0))))
        so_uma = len(ns) == 1
        for n in ns:
            e = out.setdefault(n, {"area": None, "pop": None, "divisoes": set(), "tipo": False, "tit": 0, "tit_area": 0})
            alvo = s if so_uma else "\n".join(s[m.start():fim[m.start()]] for m in tit if n in nomes(m.group(0)))
            if not so_uma:
                meus = [s[m.start():fim[m.start()]] for m in tit if n in nomes(m.group(0))]
                e["tit"] += len(meus)
                e["tit_area"] += sum("AREA CONSTRUIDA" in x or "AREA TOTAL" in x for x in meus)
            for a in re.findall(r"AREA (?:TOTAL|CONSTRUIDA)[ :=]*\n?\s*(\d[\d.]*(?:,\d+)?)\s*M", alvo):
                v = _num(a)
                if all(abs(v - t) > 1 for t in do_todo):   # a do carimbo é a do processo inteiro
                    e["area"] = (e["area"] or 0) + v
            if so_uma:
                tot = re.findall(r"POPULACAO TOTAL\s*[:=]\s*(\d+)", s) or re.findall(r"POPULACAO\s*[:=]\s*(\d+)", s) or re.findall(r"\b(\d{1,4}) PESSOAS\b", s)
                if tot:
                    e["pop"] = (e["pop"] or 0) + sum(map(int, tot))
                e["tipo"] |= bool(re.search(r"\bTIPO\b", _sa(rot)))
                e["divisoes"] |= set(re.findall(r"\b[A-M]-\d{1,2}\b", s)) & no_sol
    if len(no_sol) == 1:
        for e in out.values():
            e["divisoes"] = set(no_sol)
    return out


def exigidas(divisao, area, altura, situacao):
    """({medida: "x"|"nota N"}, tabela, {nota: texto}) da tabela de exigências, ou ({}, motivo, {})."""
    import tabelas as tb
    fonte, _exp = tb.fonte_por_situacao(situacao)
    if not fonte:
        return {}, "sem a situação de existência", {}
    r = tb.dados_linha(fonte, "5", divisao, None, altura) if area <= 750 and altura <= 12 else {"erro": "6X"}
    if r.get("erro"):
        ach = tb.acha_divisao(tb.carrega_indice(), fonte, divisao)
        if len(ach) != 1:
            return {}, "%s: %s" % (divisao, "o grau de risco decide entre as tabelas " + ", ".join(a[0] for a in ach) if ach else "não achei a tabela"), {}
        r = tb.dados_linha(fonte, ach[0][0], divisao, None, altura)
        if r.get("erro"):
            return {}, r["erro"], {}
    out = {}
    for x in r["linhas"]:
        k = medida(x["medida"])
        if k and x["situacao"] != "nao":
            out[k] = "x" if x["situacao"] == "x" else "nota " + ", ".join(x["notas"])
    return out, "Tabela %s, %s" % (r["tabela"], r["coluna"]), r["notas"]


def _falta(ex, tem):
    f = [(k, v) for k, v in ex.items() if k not in tem]
    return ", ".join(ROTULO[k] + ("" if v == "x" else " (%s)" % v) for k, v in f)


def quadro(ls, dados, api, situacao):
    """Linhas do quadro e das diferenças. ls: saída de listas(); dados: saída de dados_das_plantas()."""
    c = (api or {}).get("caracteristica") or {}
    alt = c.get("alturaDescendente")
    campo4 = {medida((m.get("tipo") or {}).get("nome")) for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []} - {None}
    L, sem_dado, com_lista, notas = [], [], set(), {}
    for x in ls:
        n = x["nome"]
        d = dados.get(n) or {}
        com_lista.add(n)
        divs = x["divisoes"] or sorted(d.get("divisoes") or [])
        area = d.get("area")
        nome = ("edificação " + n + " (%s)" % x["como"]) if n else ("\"%s\"" % x["titulo"] if x["titulo"] else "lista sem nome ligado, em x=%d y=%d" % tuple(x["caixa"][:2]))
        ini = "%s: divisão %s; área %s; população %s" % (nome, "/".join(divs) or "não achei", ("%.2f m²" % area).replace(".", ",") if area else "não achei",
                                                          "%d%s" % (d["pop"], " por pavimento tipo somado uma vez" if d.get("tipo") else "") if d.get("pop") else "não achei")
        if n and (not area or not divs):
            sem_dado.append(n)
        parcial = area and d.get("tit", 0) > d.get("tit_area", 0)
        if parcial:
            ini += "; área é a soma de %d dos %d níveis desenhados, conferir" % (d["tit_area"], d["tit"])
        achado, pedidas, conferiu = {}, set(), bool(divs) and len(divs) <= 4
        for dv in divs[:4]:
            if alt is None:
                achado["sem altura no SOL"], conferiu = [""], False
                break
            hip = [(area, "")] if area and not (parcial and area <= 750) else [(750, "até 750 m²"), (751, "acima de 750 m²")]
            for a, rot in hip:
                ex, tab, tx = exigidas(dv, a, alt, situacao)
                pedidas |= set(ex)
                conferiu &= bool(ex)
                f = _falta(ex, x["medidas"])
                for k, v in ex.items():
                    if k not in x["medidas"] and v != "x":
                        notas.update({"%s, nota %s" % (tab.split(",")[0], n): tx.get(n, "") for n in v[5:].split(", ")})
                achado.setdefault(("falta na lista " + f) if f else "lista completa" if ex else "não conferi", []).append(
                    "%s%s" % (dv + " " + rot if rot else dv, " (%s)" % tab))
        partes = ["%s: %s" % ("; ".join(q), r) if q != [""] else r for r, q in achado.items()]
        fora = [ROTULO[k] for k in x["medidas"] if k not in campo4]
        mais = [ROTULO[k] for k in x["medidas"] if conferiu and k not in pedidas]
        marca = "??" if any("falta na lista" in p for p in partes) or fora or not n else "  "
        L.append("%s   %s. Lista (%d): %s%s. %s%s%s" % (
            marca, ini, len(x["medidas"]), ", ".join(ROTULO[k] for k in x["medidas"]),
            "; e ainda: " + ", ".join(x["outros"][:4]) if x.get("outros") else "", " | ".join(partes) or "Sem divisão, não dá para achar a tabela",
            ". Na lista e fora do campo 4: " + ", ".join(fora) if fora else "",
            ". A mais que a tabela (só aviso): " + ", ".join(mais) if mais else ""))
    for n, t in sorted(notas.items()):
        L.append("     %s: %s" % (n, " ".join(t.split())))
    if any(not x["nome"] for x in ls):
        L.append("??   Lista sem edificação identificada: ligar na implantação e rodar `tabelas.py rota` com a área, a altura e a divisão dela.")
    faltam = sorted(set(dados) - com_lista)
    if ls and faltam:
        L.append("??   Edificação na planta baixa sem lista ligada a ela: %s. Olhar a implantação: se faltar mesmo, exigência pelo 6.3.3.1 (modelo do banco, "
                 "\"Elementos Gráficos\")." % ", ".join(faltam))
    nunca = sorted(ROTULO[k] for k in campo4 - {k for x in ls for k in x["medidas"]})
    if ls and nunca:
        L.append("??   No campo 4 e em nenhuma lista: %s. Aviso para conferir o cadastro." % ", ".join(nunca))
    return L, sem_dado


def linhas(api, implantacoes, textos_plantas, situacao):
    """Seção da pré-análise. Vazia sem isolamento de riscos no campo 4 ou com menos de duas edificações."""
    nm = [_sa((m.get("tipo") or {}).get("nome")) for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []]
    if not any("ISOLAMENTO" in m for m in nm):
        return []
    dados = dados_das_plantas(textos_plantas, api)
    ls, desenho = [], []
    for f in implantacoes:
        try:
            ls += listas(f)
        except Exception as e:  # noqa: BLE001
            desenho.append("%s (%s)" % (os.path.basename(f), e))
    cab = ("== Edificações isoladas: relação de medidas em vermelho × tabela × campo 4 (lição 68) ==",
           "Só vale para PPCI único. Altura usada: a descendente do SOL, que é a maior; a de cada edificação sai do corte. A nota da célula e a definidora são "
           "do analista. Reserva e bombas externas e central em guarita podem ser compartilhadas (RT 04/2022, 5.4.1.2), mas a medida fica na lista.")
    if not implantacoes:
        return [cab[0], "?? Não há prancha de implantação na pasta: conferir a relação das medidas no SOL (RT de Implantação, 6.3.3.1)."]
    if not ls:
        import camadas as cm
        cam = []  # 30/12/2026 (lição 227): a lista pode existir numa camada, com o texto virado em traço
        for f in implantacoes:
            try:
                por = cm.ler_pdf(f).get("por_camada") or {}
            except Exception:  # noqa: BLE001
                continue
            cam += ["%s (%d traços vermelhos)" % (n, c["vermelho"]) for n, c in por.items() if n and c.get("vermelho") and re.search(r"MEDIDA|ISOLA|\bPPCI\b|LINHA DE CHAMADA|EXIGENC", _sa(n))]
        if cam:
            return [cab[0], "?? A relação das medidas não saiu em texto, mas há camada com desenho em vermelho: %s. Olhar a prancha antes de dizer que falta (lição 227)." % "; ".join(cam[:6])]
        return [cab[0], "?? Não achei a relação das medidas em texto vermelho na implantação%s. Pode estar em desenho ou em outra cor: olhar a prancha. Se o PPCI "
                "for único e ela faltar, exigência pelo 6.3.3.1 (modelo do banco, \"Elementos Gráficos\")." % ("; não abriu: " + "; ".join(desenho) if desenho else "")]
    L, sem = quadro(ls, dados, api, situacao)
    L = list(cab) + L
    if any("falta na lista" in x for x in L):
        L.append("?? Medida que falta na lista é pergunta: a nota pode dispensá-la, e com mais de uma divisão vale a definidora. Confirmada, o texto é:" + TEXTO_LISTA)
    if sem:
        L.append("?? Não achei a área total ou a ocupação escrita com o nome de: %s. Olhar a planta: com área e ocupação em cada compartimento (Nota 02 do "
                 "6.3.6.1.2.4), somar, e nada a exigir. Se faltarem nos compartimentos, o texto é (faltando a altura, incluir a cota no corte, 6.3.6.1.2, c):%s" % (", ".join(sorted(set(sem))), TEXTO_DADOS))
    L.append("   Dados completos, mas fora da implantação: nada a exigir. Quadro resumo ali é recomendação, nunca REITERO.")
    return L


def da_pasta(pranchas, api, situacao):
    """Das pranchas ativas da pasta: separa a implantação das plantas baixas e devolve linhas()."""
    import licoes_reanalise as lr
    eh = lambda f, p: re.search(p, _sa(os.path.basename(f)))  # noqa: E731
    imp = [f for f in pranchas if eh(f, "IMPLANTA|LOCALIZA|SITUAC")]
    pb = [f for f in pranchas if f not in imp and not eh(f, "CORTE|FACHADA")]
    if not any("ISOLAMENTO" in _sa((m.get("tipo") or {}).get("nome")) for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []):
        return []
    return linhas(api, imp, [(re.sub(r"\(\d{4,}\)|\.pdf$", "", os.path.basename(f), flags=re.I), lr.texto_pdf(f)) for f in pb], situacao)


def secao(pasta, api, situacao):
    import licoes_reanalise as lr
    L = da_pasta(lr._plantas(pasta)[0], api, situacao)
    return "\n".join(L) + "\n\n" if L else ""


def main():
    import pre_analise as pa
    pasta = sys.argv[1]
    api = json.load(open(sorted(glob.glob(os.path.join(glob.escape(pasta), "licenciamento [0-9]*.json")))[-1], encoding="utf-8"))
    api = api.get("licenciamento") or api
    print(secao(pasta, api, pa.converter(api)["situacao_existencia"]))


if __name__ == "__main__":
    main()
