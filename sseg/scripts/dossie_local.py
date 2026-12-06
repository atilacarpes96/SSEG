#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dossie_local.py — segundo palpite da IA local na reanálise, em 4 passos e com tudo junto (01/12/2026, ideia do Átila:
"tem que ter um tudão, por isso o tempo não importa muito"). Palpite, nunca decisão: não mexe na cor do quadro azul
nem no julgamento do Claude. Grava à parte, em itens[].ia_local do palpites.json, para o analista ver como a IA foi.

  1 plano     (texto)   exigência + fatos/histórico → 1 a 3 elementos da planta, palavras escritas, o que deve aparecer
  2 localizar           recorte pelo termo; senão, onde as palavras do plano estão escritas (script); senão, a IA olha
                        cada página inteira com grade → célula → subcélula
  3 observar  (imagens) prancha inteira com o lugar marcado + trecho ampliado + mesmo trecho da planta anterior;
                        só transcreve, não julga
  4 julgar    (texto)   tudo junto → cumpriu / nao_cumpriu / nao_sei, com confiança

Medido em 01/12/2026 (Bonsai 2.5, 25 exigências de planta com a conferência do Átila: 20 cumpriu, 5 não): 6 "cumpriu"
com confiança alta, todos certos; nenhum "cumpriu" nos 5 que não cumpriram; o resto "não sei". ~65 s por exigência.
A produção de antes, nos mesmos 25: nenhum verde. Detalhe em ~/ia-local/PROJETO.md (servidor).

Roda no servidor, no fim do preparar_caixa.py (Ollama do PC de casa). Pede Pillow e Poppler.
  python3 dossie_local.py <pasta do processo> [n ...] [--de-novo]
"""
import base64
import io
import hashlib
import json
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palpite_local as pl  # noqa: E402

VERSAO = "dossie-2"   # 2: texto dos despachos no julgamento (01/12/2026)
FORA = {"fora_da_planta", "remissiva"}   # cadastro, memorial, documento, remissiva: a IA não tem o que ver na prancha
LADO_MIN = 360.0                         # lado mínimo do trecho, em pt (o do recorte da produção)
MAX_PAGINAS = 15                         # páginas olhadas por elemento quando nem termo nem palavra acham o lugar
TEMPO = 300                              # segundos por pergunta (uma de 911 s travou a rodada no teste)
TENTATIVAS = 2


def _fonte(t):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            continue
    return ImageFont.load_default()


def chat(texto, imagens=(), esquema=None, predict=500):
    msg = {"role": "user", "content": texto}
    if imagens:
        msg["images"] = [base64.b64encode(b).decode() for b in imagens]
    d = {"model": pl.MODELO, "stream": False, "think": False, "keep_alive": "30m", "messages": [msg],
         "options": {"temperature": 0, "seed": 0, "num_ctx": 16384, "num_predict": predict}}
    if esquema:
        d["format"] = esquema
    t0 = time.time()
    c = (pl._ollama("/api/chat", d, timeout=TEMPO).get("message") or {}).get("content", "")
    try:
        return json.loads(c), round(time.time() - t0, 1)
    except ValueError:  # resposta cortada pelo teto: o que veio antes do corte ainda serve
        r = {"_bruto": c[:2000]}
        r.update(dict(re.findall(r'"(veredito|confianca|celula|elemento_aparece|mudou)"\s*:\s*"(\w+)"', c)))
        m = re.search(r'"porque"\s*:\s*"(.*)', c, re.S)
        if m:
            r["porque"] = m.group(1)[:600] + " [cortado]"
        return r, round(time.time() - t0, 1)


def _jpg(im, lado=1600):
    if max(im.size) > lado:
        k = lado / max(im.size)
        im = im.resize((int(im.width * k), int(im.height * k)))
    b = io.BytesIO()
    im.convert("RGB").save(b, "JPEG", quality=85)
    return b.getvalue()


def _render(pdf, pag, caixa, lado=1600):
    from PIL import Image
    dpi = max(20, min(400, lado * 72.0 / max(caixa[2] - caixa[0], caixa[3] - caixa[1])))
    return Image.open(io.BytesIO(pl.recorte(pdf, pag, caixa, 0, dpi=round(dpi), jpeg=True))).convert("RGB")


def _grade(im, cols, rows):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    w, h = im.size
    f = _fonte(max(18, int(min(w / cols, h / rows) / 7)))
    nomes = []
    for j in range(rows):
        for i in range(cols):
            nome = "%s%d" % ("ABCDEFGHIJ"[i], j + 1)
            nomes.append(nome)
            x, y = i * w / cols, j * h / rows
            d.rectangle([x, y, x + w / cols, y + h / rows], outline=(230, 0, 160), width=3)
            d.rectangle([x + 4, y + 4, x + 4 + f.size * 1.6, y + 4 + f.size * 1.15], fill=(230, 0, 160))
            d.text((x + 8, y + 4), nome, fill=(255, 255, 255), font=f)
    return nomes


def _celula(nome, caixa, cols, rows):
    i, j = "ABCDEFGHIJ".index(nome[0]), int(nome[1:]) - 1
    w, h = (caixa[2] - caixa[0]) / cols, (caixa[3] - caixa[1]) / rows
    return (caixa[0] + i * w, caixa[1] + j * h, caixa[0] + (i + 1) * w, caixa[1] + (j + 1) * h)


def _esq_cel(nomes):
    return {"type": "object", "properties": {"celula": {"type": "string", "enum": nomes}, "o_que_vi": {"type": "string"}},
            "required": ["celula", "o_que_vi"]}


# ------------------------------------------------------------------ passo 1: plano
P1 = """Você é analista de PPCI (prevenção de incêndio) do Corpo de Bombeiros, conferindo uma reanálise.
Exigência feita na análise anterior (seção {secao}):
"{exig}"
{esperado}
O que já se sabe sem olhar a planta (fatos levantados pelo programa e histórico do processo):
{fatos}

Liste de 1 a 3 elementos DESENHADOS ou ESCRITOS nas pranchas que é preciso ver para saber se a exigência foi cumprida
(laudo, memorial e cadastro não estão nas pranchas: não os liste). Para cada um:
- elemento: curto, como está na planta (ex.: "cota da distância máxima até o extintor", "placa nº 42", "portas do hall de entrada");
- palavras: 1 a 3 palavras que provavelmente estão ESCRITAS na planta junto dele, em maiúsculas, sem acento
  (ex.: ["DISTANCIA", "EXTINTOR"], ["HALL"], ["RAMPA", "CORRIMAO"]);
- deve_aparecer: o valor, texto ou desenho que a exigência pede (ex.: "cota escrita com o valor em metros", "abrindo no sentido da fuga")."""
E1 = {"type": "object", "properties": {
    "procurar": {"type": "array", "items": {"type": "object", "properties": {
        "elemento": {"type": "string"}, "palavras": {"type": "array", "items": {"type": "string"}},
        "deve_aparecer": {"type": "string", "minLength": 5}},
        "required": ["elemento", "palavras", "deve_aparecer"]}},
    "fora_da_planta": {"type": "boolean"}}, "required": ["procurar", "fora_da_planta"]}

# ------------------------------------------------------------------ passo 2: localizar
P2A = ("Planta de PPCI. A imagem é uma página inteira de prancha, com grade de células nomeadas (letra = coluna, número = "
       "linha). Procuro: {el} (deve aparecer: {dev}). Exigência: \"{exig}\". Em qual célula está esse elemento? Se esta "
       "página não mostra o elemento (outra prancha, só legenda, carimbo, corte que não trata disso), responda \"nenhuma\".")
P2B = ("Planta de PPCI. A imagem é um trecho ampliado da prancha, com grade 3x3. Procuro: {el} (deve aparecer: {dev}). "
       "Em qual célula ele está?")


def pela_visao(pasta, novas, el, exig, log):
    achados, vistas = [], 0
    for p in novas:
        pdf = os.path.join(pasta, pl.SUB, p["arquivo"])
        _ws, tam = pl.palavras(pdf)
        for pag in sorted(tam):
            if vistas >= MAX_PAGINAS:
                return achados[:3]
            vistas += 1
            W, H = tam[pag]
            cols = max(2, round(math.sqrt(12 * W / H)))
            rows = max(2, round(12 / cols))
            im = _render(pdf, pag, (0, 0, W, H))
            nomes = _grade(im, cols, rows)
            r, t = chat(P2A.format(el=el["elemento"], dev=el["deve_aparecer"], exig=exig), [_jpg(im)], _esq_cel(nomes + ["nenhuma"]), 200)
            log.append({"passo": "2a", "pdf": p["arquivo"], "pagina": pag, "r": r, "t": t})
            c = r.get("celula")
            if not c or c == "nenhuma":
                continue
            cx = _celula(c, (0, 0, W, H), cols, rows)
            m = 0.1 * max(cx[2] - cx[0], cx[3] - cx[1])
            z = (max(0, cx[0] - m), max(0, cx[1] - m), min(W, cx[2] + m), min(H, cx[3] + m))
            im2 = _render(pdf, pag, z)
            n2 = _grade(im2, 3, 3)
            r2, t2 = chat(P2B.format(el=el["elemento"], dev=el["deve_aparecer"]), [_jpg(im2)], _esq_cel(n2), 200)
            log.append({"passo": "2b", "pdf": p["arquivo"], "pagina": pag, "r": r2, "t": t2})
            sc = _celula(r2.get("celula") or "B2", z, 3, 3)
            mx, my = (sc[0] + sc[2]) / 2, (sc[1] + sc[3]) / 2
            lx, ly = max(LADO_MIN, sc[2] - sc[0]) / 2, max(LADO_MIN, sc[3] - sc[1]) / 2
            achados.append({"pdf": p["arquivo"], "pagina": pag, "origem": "lugar apontado pela IA",
                            "caixa": [max(0, mx - lx), max(0, my - ly), min(W, mx + lx), min(H, my + ly)]})
    return achados[:3]


def pelas_palavras(pasta, novas, el):
    """Onde as palavras do plano estão escritas: até 3 lugares, o que junta mais palavras diferentes primeiro. Espalhado
    demais (o 1º empata com o 4º) → None, e a visão escolhe."""
    pts = []
    for p in novas:
        ws, tam = pl.palavras(os.path.join(pasta, pl.SUB, p["arquivo"]))
        for pag in ws:
            for w in [x for x in (el.get("palavras") or []) if len(x) >= 3][:3]:
                for x, y in pl.ocorrencias(ws[pag], pl.sem_acento(w).lower()):
                    pts.append((p["arquivo"], pag, x, y, tam[pag], w))
    grupos = []
    for a, pag, x, y, t, w in pts:
        g = next((g for g in grupos if g[0] == a and g[1] == pag and abs(g[2] - x) < 150 and abs(g[3] - y) < 150), None)
        if g:
            g[5].add(w)
        else:
            grupos.append([a, pag, x, y, t, {w}])
    if not grupos:
        return None
    grupos.sort(key=lambda g: -len(g[5]))
    if len(grupos) > 3 and len(grupos[0][5]) == len(grupos[3][5]):
        return None
    out = []
    for a, pag, x, y, (W, H), _n in grupos[:3]:
        cx = [max(0, x - 180), max(0, y - 180), min(W, x + 180), min(H, y + 180)]
        if cx[2] - cx[0] > 60 and cx[3] - cx[1] > 60:   # palavra fora da página (prancha girada): lugar descartado
            out.append({"pdf": a, "pagina": pag, "origem": "palavra escrita", "caixa": cx})
    return out or None


def antes_de(pasta, todas, arquivo, pag, caixa):
    """O mesmo trecho na planta que a última CIA analisou, se a página alinhar."""
    p = next((x for x in todas if x["arquivo"] == arquivo and x["lado"] == "depois"), None)
    if not p or p.get("nao_reenviada"):
        return None
    a = pl.par_anterior(todas, p)
    if not a or not a["tem"]:
        return None
    ws, _t = pl.palavras(os.path.join(pasta, pl.SUB, arquivo))
    a2, pag_a = pl.anterior_da_pagina(pasta, todas, p, pag, ws[pag])
    if not a2:
        return None
    wa, _t = pl.palavras(os.path.join(pasta, pl.SUB, a2["arquivo"]))
    ent, _s, (ox, oy) = pl.mudancas(wa.get(pag_a, []), ws[pag])
    if not pl.alinhou(ent, ws[pag]):
        return None
    return {"pdf": a2["arquivo"], "pagina": pag_a, "caixa": [caixa[0] - ox, caixa[1] - oy, caixa[2] - ox, caixa[3] - oy]}


# ------------------------------------------------------------------ passo 3: observar
P3 = """Planta de PPCI, reanálise. Procuro: {el} (deve aparecer: {dev}).
Exigência da análise anterior: "{exig}"
Imagem 1: a prancha nova inteira, com um retângulo vermelho grosso marcando o trecho ampliado.
Imagem 2: o trecho ampliado da prancha nova.
{img3}
NÃO julgue se a exigência foi cumprida. Só descreva:
- elemento_aparece: o elemento procurado está no trecho ampliado?
- novo: transcreva LITERALMENTE os textos, cotas e números do trecho ampliado ligados ao elemento (ex.: "DIST. MAX. A
  PERCORRER ATE O EXTINTOR = 18,33 m"); se for desenho, descreva-o (ex.: "porta de 0,80 abrindo para fora"); se o elemento
  não está lá, diga o que há no trecho.
{pede_antes}"""
E3 = {"type": "object", "properties": {
    "elemento_aparece": {"type": "string", "enum": ["sim", "nao", "incerto"]},
    "novo": {"type": "string", "minLength": 15}, "antes": {"type": "string"},
    "mudou": {"type": "string", "enum": ["sim", "nao", "sem_anterior"]}},
    "required": ["elemento_aparece", "novo", "antes", "mudou"]}


def observar(pasta, todas, loc, el, exig, log):
    from PIL import ImageDraw
    pdf = os.path.join(pasta, pl.SUB, loc["pdf"])
    W, H = pl.palavras(pdf)[1][loc["pagina"]]
    cx, m = loc["caixa"], 40
    z = [max(0, cx[0] - m), max(0, cx[1] - m), min(W, cx[2] + m), min(H, cx[3] + m)]
    if z[2] - z[0] < 40 or z[3] - z[1] < 40:
        raise ValueError("lugar fora da página")
    geral = _render(pdf, loc["pagina"], (0, 0, W, H), 1400)
    k = geral.width / W
    ImageDraw.Draw(geral).rectangle([z[0] * k, z[1] * k, z[2] * k, z[3] * k], outline=(255, 0, 0), width=8)
    imgs = [_jpg(geral, 1400), _jpg(_render(pdf, loc["pagina"], z, 1400), 1400)]
    an = loc.get("antes") or antes_de(pasta, todas, loc["pdf"], loc["pagina"], z)
    if an:
        try:
            pa = os.path.join(pasta, pl.SUB, an["pdf"])
            Wa, Ha = pl.palavras(pa)[1][an["pagina"]]
            ca = an["caixa"]
            ca = [max(0, ca[0]), max(0, ca[1]), min(Wa, ca[2]), min(Ha, ca[3])]
            if ca[2] - ca[0] > 40 and ca[3] - ca[1] > 40:
                imgs.append(_jpg(_render(pa, an["pagina"], ca, 1400), 1400))
        except Exception:  # noqa: BLE001 — sem o trecho anterior a observação segue com duas imagens
            pass
    tem_antes = len(imgs) == 3
    r, t = chat(P3.format(
        el=el["elemento"], dev=el["deve_aparecer"], exig=exig,
        img3="Imagem 3: o MESMO trecho na planta da análise anterior (a que recebeu a exigência)." if tem_antes else "Não há a planta anterior deste trecho.",
        pede_antes=("- antes: o que estava escrito/desenhado no mesmo trecho da planta anterior (Imagem 3); mudou: se mudou."
                    if tem_antes else "Em antes, escreva \"sem anterior\" e em mudou \"sem_anterior\".")), imgs, E3, 1000)
    log.append({"passo": "3", "pdf": loc["pdf"], "pagina": loc["pagina"], "caixa": [round(v) for v in loc["caixa"]],
                "origem": loc.get("origem"), "imagens": len(imgs), "t": t})
    return {"onde": "%s, p. %d (%s)" % (loc["pdf"], loc["pagina"], loc.get("origem")), "caixa": [round(v) for v in loc["caixa"]],
            "pdf": loc["pdf"], "pagina": loc["pagina"], "aparece": r.get("elemento_aparece", ""), "novo": r.get("novo", ""),
            "antes": r.get("antes", ""), "mudou": r.get("mudou", "")}


# ------------------------------------------------------------------ passo 4: julgar
P4 = """Você é analista de PPCI do Corpo de Bombeiros, conferindo uma reanálise. Decida se a exigência da análise anterior
foi cumprida na documentação nova.
Exigência (seção {secao}): "{exig}"
{esperado}
Fatos levantados pelo programa e histórico do processo:
{fatos}
{despachos}
O que foi observado nas pranchas novas, elemento por elemento:
{obs}

Regras: os trechos são lugares diferentes da planta. Se o elemento aparece em algum trecho, ele está na planta; trecho em
que ele não aparece é outro lugar, não contradição. Falta de planta anterior não impede decidir pelo que está na nova.
Aviso geral de laudo ou recurso só conta se trata do mesmo assunto desta exigência. O responsável técnico só reenvia
depois de corrigir (raramente reenvia errado de propósito), então a pergunta é "corrigiu certo e completo?". Se houve
laudo de inviabilidade ou recurso deferido sobre o assunto, isso pode resolver a exigência: se um despacho DEFERIDO
acima trata exatamente do mesmo elemento e da mesma falta (a mesma porta, o mesmo desnível), a exigência está resolvida
pelo despacho mesmo que a planta continue igual (cumpriu). Despacho indeferido, ou de outro elemento, não resolve. Responda nao_sei se o
elemento não foi encontrado ou se o que foi observado não basta para decidir; não chute.
Confiança alta só quando o observado mostra claramente o que a exigência pede (ou claramente que falta)."""
E4 = {"type": "object", "properties": {
    "veredito": {"type": "string", "enum": ["cumpriu", "nao_cumpriu", "nao_sei"]},
    "confianca": {"type": "string", "enum": ["alta", "media", "baixa"]},
    "porque": {"type": "string", "maxLength": 600}}, "required": ["veredito", "confianca", "porque"]}


def _fatos(it):
    f = [x for x in (it.get("fatos") or []) if x]
    return "\n".join("- " + str(x) for x in f) if f else "(nenhum)"


def _despachos(pasta):
    """Texto dos despachos de inviabilidade/recurso baixados (despachos.py), já sem dado pessoal: o Claude decide por eles."""
    import glob
    out = []
    for f in sorted(glob.glob(os.path.join(glob.escape(pasta), "despacho-*.txt")))[-3:]:
        try:
            with open(f, encoding="utf-8") as fh:
                cab, _, corpo = fh.read().partition("\n")
            c = json.loads(cab)
            out.append("Despacho de %s de %s: %s\n%s" % (c.get("tipo", "?"), c.get("data", "?"), (c.get("resultado") or "?").upper(), corpo.strip()[:2500]))
        except (OSError, ValueError):
            continue
    return ("\nDespachos do processo depois da análise anterior (laudo de inviabilidade / recurso):\n" + "\n\n".join(out) + "\n") if out else ""


def dossie(pasta, it, exig):
    """→ dict para itens[].ia_local (sem 'feito_em'), com o registro de cada pergunta em 'passos'."""
    t0 = time.time()
    log = []
    esperado = ("Para estar cumprida, tem de aparecer: %s" % it["esperado"]) if it.get("esperado") else ""
    todas = pl.plantas(pasta)
    novas = [p for p in todas if p["lado"] == "depois" and p["tem"]]
    if not novas:
        return {"veredito": "nao_sei", "confianca": "baixa", "porque": "Sem prancha nova baixada para olhar.", "observado": [],
                "passos": log, "segundos": 0}
    r1, t1 = chat(P1.format(secao=it.get("secao") or "", exig=exig, esperado=esperado, fatos=_fatos(it)), esquema=E1, predict=500)
    log.append({"passo": "1", "r": r1, "t": t1})
    procurar = (r1.get("procurar") or [])[:3] or [{"elemento": "o que a exigência cita", "palavras": [],
                                                   "deve_aparecer": it.get("esperado") or exig[:200]}]
    obs = []
    for el in procurar:
        locs = [dict(r, origem="recorte pelo termo") for r in (it.get("recortes") or [])][:3]
        if locs and it.get("par"):  # 06/12/2026: a outra vista que a exigência manda comparar
            locs.append(dict(it["par"], origem="vista para comparar: " + (it["par"].get("vista") or "")))
        if not locs:
            locs = pelas_palavras(pasta, novas, el) or []
        if not locs:
            locs = pela_visao(pasta, novas, el, exig, log)
        if not locs:
            obs.append({"elemento": el["elemento"], "deve_aparecer": el["deve_aparecer"], "onde": "",
                        "aparece": "nao", "novo": "não encontrado em nenhuma prancha nova", "antes": "", "mudou": ""})
        for loc in locs:
            try:
                o = observar(pasta, todas, loc, el, exig, log)
            except Exception as e:  # noqa: BLE001 — o trecho que falha fica só no registro; os outros seguem
                log.append({"passo": "3", "pdf": loc.get("pdf"), "pagina": loc.get("pagina"), "erro": str(e)[:150]})
                continue
            obs.append(dict(o, elemento=el["elemento"], deve_aparecer=el["deve_aparecer"]))
    otxt = "\n".join("- %s (deve aparecer: %s) em %s: aparece=%s; novo: %s; antes: %s; mudou: %s" % (
        o["elemento"], o["deve_aparecer"], o.get("onde") or "-", o.get("aparece") or "-", o.get("novo") or "",
        o.get("antes") or "-", o.get("mudou") or "-") for o in obs)
    r4, t4 = chat(P4.format(secao=it.get("secao") or "", exig=exig, esperado=esperado, fatos=_fatos(it), obs=otxt or "(nada)",
                            despachos=_despachos(pasta)),
                  esquema=E4, predict=900)
    log.append({"passo": "4", "t": t4})
    v = r4.get("veredito") if r4.get("veredito") in ("cumpriu", "nao_cumpriu", "nao_sei") else "nao_sei"
    return {"veredito": v, "confianca": r4.get("confianca") or "baixa", "porque": (r4.get("porque") or "").strip(),
            "observado": obs, "passos": log, "segundos": round(time.time() - t0)}


def onde(it):
    """Assinatura de onde o dossiê olhou (recortes e vista comparada): mudou, o dossiê refaz (06/12/2026 — no
    A00020975AA002 o recorte foi corrigido para a fachada certa e o dossiê velho, da fachada errada, ficava)."""
    base = [[r.get("pdf"), r.get("pagina"), r.get("caixa")] for r in it.get("recortes") or []]
    if it.get("par"):
        base.append([it["par"].get("pdf"), it["par"].get("pagina"), it["par"].get("caixa")])
    return hashlib.sha1(json.dumps(base, ensure_ascii=False).encode()).hexdigest()[:12]


def pendentes(d, de_novo=False):
    out = []
    for it in d.get("itens") or []:
        if it.get("tipo") in FORA:
            continue
        ja = it.get("ia_local") or {}
        if (ja.get("versao") == VERSAO and ja.get("modelo") == pl.MODELO and ja.get("onde", onde(it)) == onde(it)
                and not de_novo):
            if not ja.get("erro") or ja.get("tentativas", 1) >= TENTATIVAS:
                continue
        out.append(it["n"])
    return out


def rodar(pasta, so=None, de_novo=False, aviso=print):
    """Roda nas exigências de planta que ainda não têm o palpite desta versão. Devolve quantas fez."""
    ok, motivo = pl.ia_local()
    if not ok:
        aviso("dossiê: " + motivo)
        return 0
    d = pl.ler(pasta)
    if not d.get("itens") or pl.valido(pasta, d):
        return 0
    ex = pl.exigencias(pasta)
    feitos = 0
    for n in pendentes(d, de_novo):
        if so and n not in so:
            continue
        it = pl._item(pl.ler(pasta), n)
        if it is None:
            continue
        exig = it.get("exigencia") or (ex[n - 1] if 0 < n <= len(ex) else "")
        antes = (it.get("ia_local") or {}).get("tentativas", 0) if (it.get("ia_local") or {}).get("erro") else 0
        try:
            r = dossie(pasta, it, exig)
        except Exception as e:  # noqa: BLE001 — uma exigência que falha não para as outras
            r = {"erro": str(e)[:200], "tentativas": antes + 1}
        r.update(versao=VERSAO, modelo=pl.MODELO, feito_em=time.strftime("%Y-%m-%dT%H:%M:%S"), onde=onde(it))

        def gravar(dd, n=n, r=r):
            x = pl._item(dd, n)
            if x is not None:
                x["ia_local"] = r
        pl._atualizar(pasta, gravar)
        feitos += 1
        aviso("dossiê %d: %s" % (n, r.get("erro") or "%s (%s) em %d s" % (r["veredito"], r["confianca"], r["segundos"])))
    return feitos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        print(__doc__)
        sys.exit(2)
    print("%d exigência(s)" % rodar(a[0], so=[int(x) for x in a[1:]] or None, de_novo="--de-novo" in sys.argv))
