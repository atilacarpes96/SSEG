#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_46_67.py — conferências da reanálise tiradas das rodadas às cegas de 22/12/2026 (A00050826AA001, A00026548AB001,
A00050262AA001, A00049926AA001 e A00051764AA001), aprovadas pelo Átila em 23/12/2026. Continua o licoes_reanalise.py, que
chama daqui, tanto na pré-análise quanto no treino às cegas.

Conferido no PDF em 23/12/2026, antes de aplicar:
  49  RT 05 P1.1, Anexo L, Tabela L.3: "Identificação e localização em planta" e medidas da coluna "A" da L.1; a letra não pede
      o nome da loja
  50  RT 01/2024, 5.3.1, d: munição comercializada ou armazenada é local de elevado risco "para fins de validade do APPCI"
  56, 59  RT de Implantação, 6.3.6.1.2.4, Notas 01 e 02; RT 11, 5.5.2.1: a distância vai até "um local seguro"
  58  RT de Implantação, 6.3.6.1.2 ("contendo somente os itens ... da coluna 'A', da tabela L.1") e 6.3.6.1.2.6.1
  61  RT 11, 5.3.6 e Anexo A, Nota B ("mínimos aceitáveis"): nada pune declarar mais que a soma
  62  RT 12/2021, Anexo B, 3: a S3 tem DOIS usos (seguir em frente; acima de vão sem porta); com porta é S12 ou S14
  63, 64  RT 05 P07, 5.6.2 e Anexo C (limitar a população é compensatória); RT de Implantação, 6.3.6.1.2.4, Nota 02
Ficou de fora: "área, ocupação e população de cada edificação isolada na implantação". O 6.3.3.1 só pede ali a relação das
medidas de cada uma; a Nota 02 pede esses dados na camada da saída de emergência.

Tudo aqui é fato ou pergunta para o analista. Nada vira exigência sozinho.
"""

import datetime
import glob
import html
import os
import re
import time
import unicodedata

PREMISSA = re.compile(r"\b(?:como|j[áa] que|uma vez que|tendo em vista que)\s+(?:foi|houve|foram)\s+(?:alterad|mudan[çc]a|altera[çc])|"
                      r"\bse (?:for )?mantiver\b|\bse for mantid|(?:^|[.;]\s*)caso (?!o sistema)", re.I)
INCLUIR_POP = re.compile(r"(?:inclu|consider|comput)\w*[^.;]{0,160}?(?:c[áa]lculo (?:da )?popula|popula[çc][ãa]o)", re.I)
POSICAO = re.compile(r"(?:extintor|hidrante|mangotinho|acionador|botoeira)[^.;]{0,120}?(?:reposicion|posicion|realoc|reloc|desloc|remanej)|"
                     r"(?:reposicion|posicion|realoc|reloc|desloc|remanej)[^.;]{0,120}?(?:extintor|hidrante|mangotinho|acionador|botoeira)", re.I)
MUNICAO = re.compile(r"muni[çc]|explosiv|fogos de artif|pirot[ée]cn", re.I)
LAYER = re.compile(r"\blayer|\bcamadas?\b", re.I)
LOCALIZACAO = re.compile(r"planta de localiza|localiza[çc][ãa]o|implanta[çc][ãa]o", re.I)
LIMITE_POP = re.compile(r"(?:redu[çz]|limit)\w*[^.;]{0,90}?(?:popula|lota)[^.;]{0,90}?(?:\bde\s+(\d[\d.]*)\s*(?:\([^)]*\)\s*)?(?:pessoas\s+)?)?"
                        r"\b(?:para|a|em)\s+(\d[\d.]*)\s*(?:\([^)]*\)\s*)?pessoas([^.;]{0,60})", re.I)
LOCAL = re.compile(r"[áa]rea d|c[ôo]modo|sala|sal[ãa]o|gin[áa]sio|refeit[óo]rio|restaurante|audit[óo]rio|mezanino|pavimento|andar|ambiente|compartimento|"
                   r"cozinha|loja|escada|arquibancada|terra[çc]o|dep[óo]sito|setor|bloco|pr[ée]dio|pavilh[ãa]o|capacidade", re.I)
DOCUMENTO = (("CNH", r"CARTEIRA NACIONAL DE HABILITA|SENATRAN|SERPRO\W+/?\W*SENATRAN|DRIVER LICENSE"), ("procuração", r"\bPROCURACAO\b|\bOUTORGANTE\b"),
             ("resposta à notificação", r"RESPOSTAS? A(?:S)? (?:NOTIFICA|CIA\b)|RESPOSTAS? AO COMUNICADO"),
             ("quadro ou certificado de brigada", r"QUADRO D[AE] BRIGAD|CERTIFICADO D[EO] (?:TREINAMENTO|CONCLUSAO|BRIGAD)"))
PLACA = re.compile(r"(?<![A-Z0-9-])([SEPAC])\s?-?(\d{1,2})(?![0-9²])")
ESSENCIAIS = ("envolvidos", "especSeguranca", "caracteristica", "elemGraficos")


def _sa(t):
    return "".join(c for c in unicodedata.normalize("NFKD", str(t or "")) if not unicodedata.combining(c))


def itens(cia_txt):
    """Exigências da CIA, uma por item: [(seção, texto)]."""
    try:
        import palpite_local as pl
        # a seção de envolvido traz o nome da pessoa depois dos dois-pontos: fica só o papel dela
        return [(" / ".join(re.sub(r"(?i)(procura[çc][ãa]o|cnh|identidade).*", r"\1", x.split(":")[0].strip()) for x in (s, sub) if x), " ".join(t.split())) for s, sub, t in pl.partir(cia_txt or "") if len(t.split()) >= 3]
    except Exception:  # noqa: BLE001 — o parser não pode derrubar a pré-análise
        return []


def _curto(t, n=110):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "..."


def itens_repetidos(cia_txt):
    """[(seção A, seção B, resumo)] de exigências que pedem a mesma coisa em dois lugares da CIA (lição 46)."""
    vazias = {"dever", "confor", "rtcbmr", "resolu", "tecnic", "cbmrs", "parte", "item", "segura", "incend", "contra", "medida", "planta",
              "aprese", "observ", "repres", "aplica", "edific", "norma", "anexo", "tabela", "area", "areas", "risco", "riscos", "sendo", "como",
              "locali", "implan", "identi", "indica", "exigid", "ppci", "demais", "para", "pela", "pelo"}
    def raizes(t):
        t = re.sub(r"\bconforme\b.*?(?:\.\s+(?=[A-Z])|$)", " ", _sa(t))   # a citação da norma não é o pedido
        return {w[:6] for w in re.findall(r"[a-z]{4,}", t.lower())} - vazias
    def alvo(t):  # alarme e extintor com o mesmo texto padrão são pedidos diferentes
        return {k for k in ("alarme", "acionador", "extintor", "hidrante", "sinaliza", "ilumina", "brigada") if k in _sa(t).lower()}
    geral = re.compile(r"elemento|corre[çc]|geral|ocupa|risco|localiza", re.I)
    pedido = lambda t: re.split(r"\bconforme\b|\.\s+(?=[A-ZÀ-Ú])", t)[0]  # noqa: E731 — só o primeiro pedido do item
    its = [(s, t, raizes(t), raizes(pedido(t))) for s, t in itens(cia_txt) if not re.search(r"j[áa] citad|devem ser inativad", t, re.I)]
    out = []
    for i, (sa, ta, ra, pa) in enumerate(its):
        for sb, tb, rb, pb in its[i + 1:]:
            if sa != sb and not geral.search(sa) and not geral.search(sb):   # duas medidas ou duas pessoas diferentes
                continue
            if alvo(sa + ta) != alvo(sb + tb) and alvo(sa + ta) and alvo(sb + tb):
                continue
            corte = 0.6 if sa != sb else 0.85
            if any(len(x & y) >= max(3, corte * min(len(x), len(y))) for x, y in ((ra, rb), (pa, pb))):
                out.append((sa or "?", sb or "?", _curto(tb)))
    return out


def medidas_refeitas(api):
    """Medidas do campo 4 com id bem acima do bloco das demais: foram refeitas no cadastro (lição 53)."""
    ms = sorted((int(m["id"]), ((m.get("tipo") or {}).get("nome") or "?")) for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []
                if m.get("id"))
    grupos = []
    for i, nome in ms:
        if grupos and i - grupos[-1][-1][0] <= 200:
            grupos[-1].append((i, nome))
        else:
            grupos.append([(i, nome)])
    if len(grupos) < 2:
        return []
    maior = max(grupos, key=len)
    if len(maior) < 0.5 * len(ms):
        return []
    return [n for g in grupos if g[0][0] > maior[-1][0] for _, n in g]


def compara_populacao(soma, sol, lim=None):
    """(marca, frase) da soma dos rótulos da planta contra o campo 3 (lições 39, 61 e 67). lim: limite de população do
    prédio todo no laudo (lição 63)."""
    if not sol or not soma or soma == sol:
        return "  ", ""
    if soma % sol == 0:
        return "  ", " A soma é %d vezes o campo 3: rótulo repetido em várias pranchas, não é diferença (lição 67)." % (soma // sol)
    if soma < sol:
        return "  ", (" Campo 3 maior que a planta: só aviso, sem exigência; os valores da Tabela 1 são os \"mínimos aceitáveis\" (RT 11, "
                      "Anexo A, Nota B). Antes, ver se falta rótulo em algum compartimento (lição 61).")
    if lim == sol:
        return "??", " O campo 3 é o limite do laudo: não pedir para aumentá-lo; quem tem de mudar é o memorial e a planta (lição 63)."
    return "??", " Campo 3 menor que a soma da planta: se não for rótulo repetido, um item só, com a soma total (lição 39)."


def limites_do_laudo(api):
    """(limite do prédio todo ou None, [limites de um ambiente, no trecho do laudo]) da inviabilidade (lição 63). Na maioria dos laudos o
    limite é de um ambiente (refeitório, ginásio, cômodo): esse nunca se compara com o total. Prédio todo = um limite só, sem ambiente citado."""
    laudo = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (((api or {}).get("especSeguranca") or {}).get("laudo") or {}).get("txtClob") or "")).split())
    ms = list(LIMITE_POP.finditer(laudo))
    if len(ms) == 1 and not LOCAL.search(ms[0].group(0)):
        return int(ms[0].group(2).replace(".", "")), []
    return None, [ms_.group(0).strip() for ms_ in ms]


def populacao_memorial(api):
    v = [a.get("populacao") for a in ((api or {}).get("caracteristica") or {}).get("areasMemorial") or [] if a.get("populacao") is not None]
    return sum(v) if v else None


def arquivos_do_processo(api):
    """([(tipo, id, data ou "", ativo)], lista completa?) de todos os arquivos do licenciamento no SOL, sem nome de arquivo nem de
    pessoa (lição 65). Completa = o JSON trouxe todos os blocos que guardam arquivo."""
    rot = (("envolvidos.rts", "documento do RT"), ("envolvidos.rus", "documento do responsável pelo uso"), ("envolvidos.proprietarios", "documento do proprietário"),
           ("procurador", "procuração"), ("caracteristica", "comprovante da edificação"), ("especSeguranca.arts", "ART"), ("especSeguranca.docs", "documento da segurança"),
           ("especSeguranca", "documento da segurança"), ("localizacao", "documento da localização"), ("comprovantesIsencao", "comprovante de isenção"))
    out, vistos = [], set()

    def anda(o, cam, pai):
        if isinstance(o, dict):
            if o.get("id") and "nomeArquivo" in o:
                if o["id"] not in vistos:
                    vistos.add(o["id"])
                    if cam.startswith("elemGraficos"):
                        tipo = (pai.get("tipo") or "elemento gráfico").replace("_", " ").lower()
                    else:
                        tipo = "procuração" if "procurador" in cam else next((r for k, r in rot if cam.startswith(k)), cam.split(".")[0])
                    ms = pai.get("dthInclusao") or o.get("dataInclusao")
                    try:
                        data = datetime.datetime.fromtimestamp(int(ms) / 1000).strftime("%d/%m/%Y")
                    except (TypeError, ValueError, OSError):
                        data = ""
                    out.append((tipo, int(o["id"]), data, not pai.get("dthExclusao") and pai.get("situacao") != "INATIVO"))
                return
            for k, v in o.items():
                anda(v, (cam + "." + k).strip("."), o)
        elif isinstance(o, list):
            for v in o:
                anda(v, cam, pai)
    anda(api or {}, "", {})
    return sorted(out, key=lambda x: (x[0], x[1])), all(isinstance((api or {}).get(k), (dict, list)) for k in ESSENCIAIS)


def linhas_texto(cia_txt, txt_depois, api, tem_anterior=False):
    """Linhas que saem só da CIA, do JSON do SOL e do texto da planta."""
    L, api, cia = [], api or {}, cia_txt or ""
    its = itens(cia)
    for a, b, res in itens_repetidos(cia)[:4]:
        L.append("?? A CIA parece pedir a mesma coisa em \"%s\" e em \"%s\" (\"%s\"): se for o mesmo pedido, uma decisão só, com a mesma evidência "
                 "(lição 46)." % (a, b, res))
    riscos = [((r.get("risco") or {}).get("descricao") or "") for r in api.get("especsRiscos") or []]
    if any(MUNICAO.search(t) for _, t in its):
        n = len(re.findall(r"\bcofre\b|muni[çc][õoãa]", txt_depois or "", re.I))
        L.append("?? Munições: nota com seta para onde elas ficam (cofre, por exemplo) e extintor junto contam como área identificada e "
                 "localizada; nome da loja só se a CIA pediu (RT 05 Parte 1.1, Anexo L, Tabela L.3). \"Cofre\" ou \"munição\" no texto da planta nova: "
                 "%d vez(es); com 0, olhar o recorte (lição 49)." % n)
    if any(re.search(r"elevado risco", t, re.I) and re.search(r"observ", t, re.I) for _, t in its):
        m = [r for r in riscos if r]
        L.append("%s A CIA manda \"observar\" o enquadramento de elevado risco: %s. Não é pedido de planta (RT 01/2024, 5.3.1) (lição 50)." % (
            "  " if m else "??", "risco específico marcado no SOL (%s), essa parte está cumprida; lembrar o analista da validade do APPCI" % "; ".join(m) if m
            else "não há risco específico marcado no SOL, conferir"))
    from licoes_reanalise import RESSALVA
    for s, t in its:
        m = PREMISSA.search(t)
        if m and not RESSALVA.search(t):
            L.append("?? Item condicionado (\"%s\"): ver primeiro se a premissa ainda existe na ficha nova. Se o RT voltou ao dado anterior, "
                     "\"cumprido por retirada da premissa\", não REITERO (lição 51)." % _curto(t[max(0, m.start() - 10):].strip(), 90))
    if not tem_anterior:
        ref = medidas_refeitas(api)
        if ref:
            L.append("?? Medida refeita no cadastro (id fora do bloco das demais): %s. Sem a ficha da análise anterior não se sabe o que mudou: "
                     "item ligado a ela fica indefinido, não REITERO (lição 53)." % ", ".join(ref))
    for s, t in its:
        if INCLUIR_POP.search(t):
            L.append("   Item manda incluir ambiente no cálculo da população (\"%s\"): se ele aparece na planta nova com ocupação e população "
                     "próprias, cumprido. Dúvida sobre a densidade é pergunta ao analista (RT 11, 5.3.3 e Anexo A, Tabela 1) (lição 54)." % _curto(t, 80))
            break
    if any(POSICAO.search(t) for _, t in its):
        L.append("?? Item de posição de equipamento: mesmo ponto no antes e no depois, sem nota nova junto, é REITERO com pergunta de confirmação. "
                 "\"Não dá para ver\" só se o recorte não mostrar o equipamento (lição 55).")
    lim, locais = limites_do_laudo(api)
    if locais:
        L.append("?? O laudo limita a população de ambiente: %s. Conferir a população de cada um no memorial e na planta; não é o total do campo 3 "
                 "(RT 05 Parte 07, 5.6.2 e Anexo C) (lição 63)." % "; ".join("\"%s\"" % _curto(x, 150) for x in locais[:8]))
    if lim:
        from licoes_reanalise import pessoas_planta, populacao_planta
        sol, mem = (api.get("caracteristica") or {}).get("populacaoTotal"), populacao_memorial(api)
        pl = sum(pessoas_planta(txt_depois)) or populacao_planta(txt_depois)[0] or None
        fora = [n for n, v in (("campo 3", sol), ("memorial", mem), ("planta", pl)) if v is not None and v != lim and not (n == "planta" and v % lim == 0)]
        L.append("%s O laudo limita a população a %d. Campo 3: %s; memorial: %s; soma da planta: %s. %s (RT 05 Parte 07, 5.6.2 e Anexo C; RT de "
                 "Implantação, 6.3.6.1.2.4, Nota 02) (lição 63)." % (
                     "??" if fora else "  ", lim, sol, mem if mem is not None else "sem dado", pl if pl is not None else "sem dado",
                     "Se o laudo foi deferido, com %s fora do valor o item de população não está cumprido: propor REITERO ao analista. Como dividir o total entre os "
                     "compartimentos é critério dele" % " e ".join(fora) if fora else "Os valores batem"))
    med = [((m.get("tipo") or {}).get("nome") or "") for m in (api.get("especSeguranca") or {}).get("medidas") or []]
    if any("isolamento" in m.lower() for m in med):
        eds = sorted({" ".join(x.upper().split()) for x in re.findall(r"\b(?:edifica[çc][ãa]o|bloco|pr[ée]dio|pavilh[ãa]o)[ \t]+(?:n[º°.o]*[ \t]*)?(?:\d{1,2}|[A-H])\b",
                                                                     txt_depois or "", re.I)})
        L.append("?? Isolamento de riscos no campo 4: as medidas se conferem por edificação isolada, cada uma com a área, a ocupação e a altura dela "
                 "(`tabelas.py rota --situacao ... --area ... --altura ... --divisao ...`), e se comparam com a relação da implantação (RT de Implantação, "
                 "6.3.3.1). Edificações com nome no texto: %s. Faltando a área de alguma, avisar (lição 60)." % (", ".join(eds[:10]) or "nenhuma"))
    return L


def linhas_arquivos(api):
    arqs, ok = arquivos_do_processo(api)
    if not arqs:
        return []
    ativos = {}
    for t, _i, d, vivo in arqs:
        if vivo:
            ativos.setdefault(t, []).append(d)
    return ["   Arquivos do processo no SOL (lista completa: %s): %s. Documento pedido na CIA que não está aqui não foi anexado, se a lista for completa "
            "(lição 65)." % ("sim" if ok else "não", "; ".join("%s %d%s" % (t, len(ds), (" (último " + max((x for x in ds if x), key=lambda s: s[6:] + s[3:5] + s[:2]) + ")")
                                                                                       if any(ds) else "") for t, ds in ativos.items()))]


def documentos_nas_pranchas(textos):
    """[(prancha, [marcas])] das pranchas com cara de documento (lição 58). textos: [(rótulo, texto)]."""
    out = []
    for rot, t in textos:
        s = _sa(t).upper()
        m = [n for n, p in DOCUMENTO if re.search(p, s)]
        if m:
            out.append((rot, m))
    return out


def linhas_camadas(cia_txt, invs):
    """Símbolos por camada, placas e cota de DMP, do inventário das pranchas (camadas.ler_pdf): invs = [(rótulo, inventário)]."""
    import camadas as cm
    L, cia = [], cia_txt or ""
    fora, legiveis, placas, dmp, com_camada = [], 0, {}, {}, set()
    for rot, inv in invs:
        for nome, c in (inv.get("por_camada") or {}).items():
            txt = c.get("texto") or ""
            k, _dist = cm.medida_da_camada(nome)
            if k in cm.MEDIDAS:
                com_camada.add(k)
            legiveis += len(txt) > 0
            s = cm.sinais(txt)
            if k in cm.COM_DISTANCIA and s["dmp"]:
                dmp[k] = dmp.get(k, 0) + s["dmp"]
            elif k == "distancia" and s["dmp"]:
                dmp["*"] = dmp.get("*", 0) + s["dmp"]
            if k in ("sinalizacao", "saida"):
                for a, b in PLACA.findall(_sa(txt).upper()):
                    if a == "S" or k == "sinalizacao":
                        placas[a + str(int(b))] = placas.get(a + str(int(b)), 0) + 1
            if re.search(cm.LEGENDA, cm.sem_acento(nome)):
                continue
            if re.search(r"implanta|localiza|situa[çc]", _sa(rot), re.I):  # ali fica a relação das medidas (6.3.3.1)
                continue
            for med, sinal in cm.SINAL_DA_MEDIDA.items():
                if s[sinal] >= 3 and k != med and not (med == "sinalizacao" and k == "saida"):
                    fora.append((med, s[sinal], nome or "sem camada", rot))
    if fora:
        L.append("?? Texto de medida fora da camada dela, por prancha (símbolo sem texto não entra na conta; pode ser legenda ou quadro): %s. Aviso em \"Observações\"; "
                 "exigir é decisão do analista (RT de Implantação, 6.3.6.1.2.4) (lição 56)." % "; ".join(
                     "%s %d× em \"%s\" (%s)" % (cm.MEDIDAS[m][0].split(" (")[0], n, _curto(c, 30), _curto(r, 30)) for m, n, c, r in
                     sorted(fora, key=lambda x: -x[1])[:8]))
    if LAYER.search(cia) and legiveis:
        pede = [k for k, p in (("alarme", r"alarme|acionador"), ("extintores", r"extintor"), ("hidrantes", r"hidrante|mangotinho"), ("saida", r"sa[íi]da")) if
                re.search(p, cia, re.I)]
        if pede:
            L.append("?? A CIA pede camadas. O item só está cumprido com a distância máxima a percorrer cotada: até o extintor, acionador ou hidrante e, na "
                     "saída, até local seguro (cota que para na escada comum é aviso) (RT de Implantação, 6.3.6.1.2.4, Nota 01; RT 11, 5.5.2.1). Texto de DMP nas "
                     "camadas: %s%s. Sem texto, a cota pode estar só desenhada: olhar o recorte (lição 59)." % (
                         ", ".join("%s %s" % (cm.MEDIDAS[k][0].lower(), dmp.get(k) or ("não achei" if k in com_camada else "sem camada")) for k in pede),
                         "; camada só de distância %d" % dmp["*"] if dmp.get("*") else ""))
    if placas and re.search(r"sinaliza", cia, re.I):
        outras = [p for p in placas if p[0] != "S"]
        L.append("?? Placas nas camadas de sinalização e saída: %s. %s%s(lição 62)." % (
            ", ".join("%s ×%d" % (p, n) for p, n in sorted(placas.items(), key=lambda x: (x[0][0] != "S", x[0][0], int(x[0][1:])))),
            ("Não são de orientação e salvamento: %s; na análise só essas vão em planta (RT 05 Parte 1.1, Tabela L.1; RT de Implantação, 6.3.6.1.2.6.1). "
             % ", ".join(sorted(outras))) if outras else "",
            "S3: seguir em frente ou acima de vão SEM porta; acima de porta é S12 ou S14; conferir também a dimensão (RT 12, Anexo B, 3 e 5.4.1.3.1) "
            if "S3" in placas else ""))
    return L


def area_de_desenho(pdf, pagina=1):
    """Caixa [x0, y0, x1, y1] do pedaço da folha com mais desenho, fora da faixa do carimbo (canto inferior direito) e da legenda
    (lição 48). None sem PyMuPDF ou sem desenho vetorial."""
    import camadas as cm
    fitz = cm.tem_pymupdf()
    pag = fitz.open(pdf)[pagina - 1]
    W, H = pag.rect.width, pag.rect.height
    sel_w = 525.0 if W > 900 else 0.45 * W   # carimbo: 185 mm na ABNT; folha pequena, menos
    try:
        desenhos = pag.get_cdrawings()
    except AttributeError:
        desenhos = pag.get_drawings()
    m = pag.rotation_matrix
    baixo = 0.5 * H if H > W else 0.72 * H   # folha pequena: carimbo em toda a largura, embaixo
    pts = []
    for d in desenhos:
        r = fitz.Rect(d["rect"]) * m
        if r.width > 0.8 * W or r.height > 0.8 * H or re.search(cm.LEGENDA, cm.sem_acento(d.get("layer") or "")):
            continue
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if (x > W - sel_w and (y > 0.45 * H or W > 900)) or (W <= 900 and y > baixo):
            continue
        pts.append((x, y, max(1.0, min(r.width + r.height, 300.0))))
    if len(pts) < 20:
        return None
    lado = min(1000.0 if W > 2000 else 760.0, 0.9 * W, 0.9 * H)
    melhor = None
    passo = lado / 4
    lim_x = max(0.0, (W - sel_w if W > 900 else W) - lado)
    x = 0.0
    while x <= lim_x + 1:
        y = 0.0
        while y <= max(0.0, H - lado) + 1:
            n = sum(p for a, b, p in pts if x <= a <= x + lado and y <= b <= y + lado)
            if melhor is None or n > melhor[0]:
                melhor = (n, x, y)
            y += passo
        x += passo
    _n, x, y = melhor
    x1 = min(x + lado, W - sel_w if W > 900 else W)
    y1 = min(y + lado, H if W > 900 else baixo)
    return [round(x), round(y), round(x1), round(y1)]


def recorte_localizacao(pdfs, destino):
    """Recorte do desenho da implantação trocada (lição 48). pdfs: caminhos das pranchas de implantação. Devolve [arquivo]."""
    import palpite_local as pl
    out = []
    for pdf in pdfs[:2]:
        try:
            cx = area_de_desenho(pdf)
            if not cx:
                continue
            os.makedirs(destino, exist_ok=True)
            arq = os.path.join(destino, "localizacao_%02d.jpg" % (len(out) + 1))
            dados = pl.recorte(pdf, 1, cx, 0, dpi=110, jpeg=True)
            with open(arq, "wb") as fh:
                fh.write(dados)
            out.append(arq)
        except Exception:  # noqa: BLE001 — sem recorte o item fica "não dá para ver"
            continue
    return out


def texto_virou_desenho(textos):
    """A prancha nova quase não tem texto legível: menos de 60 palavras por prancha, em média (lição 47)."""
    return bool(textos) and sum(len(t.split()) for t in textos) < 60 * len(textos)


def ler_recortes(imagens, limite=90, maximo=8):
    """(textos lidos pela IA local, nº de recortes lidos, motivo se nenhum). Ela só transcreve. Para no limite de tempo; PC de casa
    desligado não segura a pré-análise."""
    import camadas as cm
    import palpite_local as pl
    if not os.environ.get("SSEG_OLLAMA"):
        try:
            with open(os.path.expanduser("~/sseg-acesso/ollama.txt"), encoding="utf-8") as fh:
                pl.OLLAMA = fh.readline().strip() or pl.OLLAMA
        except OSError:
            pass
    ok, motivo = pl.ia_local()
    if not ok:
        return [], 0, motivo
    textos, n, fim = [], 0, time.time() + limite
    chamar = pl._ollama
    pl._ollama = lambda c, d=None, timeout=900: chamar(c, d, timeout=max(5, min(timeout, fim - time.time())))
    try:
        for f in imagens[:maximo]:
            if time.time() > fim:
                break
            try:
                with open(f, "rb") as fh:
                    textos += cm.transcrever(fh.read(), pl)
                n += 1
            except Exception:  # noqa: BLE001
                continue
    finally:
        pl._ollama = chamar
    return textos, n, "" if n else "a IA local não respondeu a tempo"


def linhas_pranchas(cia_txt, pdfs, destino, trocadas=None, rel=lambda a: a, imagens=(), ia=True):
    """Linhas que leem o PDF das pranchas novas. trocadas: as que não estavam na análise anterior (None = todas)."""
    import licoes_reanalise as lr
    L, cia = [], cia_txt or ""
    base = lambda f: re.sub(r"\.pdf$", "", os.path.basename(f), flags=re.I)  # noqa: E731
    textos = [(base(f), lr.texto_pdf(f)) for f in pdfs]
    docs = documentos_nas_pranchas(textos)
    for rot, marcas in docs:
        L.append("!! \"%s\" está no campo de plantas e tem cara de documento (%s): não cumpre exigência de documento, que fica pendente até estar nos "
                 "documentos dos envolvidos. Se a prancha for só isso, propor ao analista retirá-la; se for quadro dentro de planta, avisar (RT de Implantação, "
                 "6.3.6.1.2 e 6.3.6.1.2.6.1) (lição 58)." % (_curto(rot, 60), ", ".join(marcas)))
    impl = [f for f in (pdfs if trocadas is None else trocadas) if re.search(r"implanta|localiza|situa[çc]", _sa(os.path.basename(f)), re.I)]
    if impl and any(LOCALIZACAO.search(t) for _, t in itens(cia)):
        r = recorte_localizacao(impl, destino)
        L.append("?? Item da planta de localização, com a prancha trocada: %s (RT de Implantação, 6.3.6.1.2, a) (lição 48)." % (
            "olhar o desenho em " + ", ".join(rel(a) for a in r) if r else "não consegui recortar o desenho, então \"não dá para ver\""))
    if ia and texto_virou_desenho([t for _, t in textos]):
        termos = lr.termos_dos_itens(cia)
        lidos, n, motivo = ler_recortes(list(imagens)) if imagens else ([], 0, "não há recorte da planta nova")
        if n:
            ach = [x for x in lr.busca_termos(termos + ["cofre", "munição"] if MUNICAO.search(cia) else termos, "", "\n".join(lidos)) if x[2]]
            L.append("?? O texto da planta virou desenho. A IA local leu %d recorte(s): termos dos itens da CIA que ela achou: %s. É palpite de leitura, "
                     "conferir no recorte (lição 47)." % (n, "; ".join("%s %d" % (a, c) for a, _b, c in ach) or "nenhum"))
        else:
            L.append("?? O texto da planta virou desenho e a IA local não leu os recortes (%s): \"0 vezes\" nas buscas acima não prova ausência (lição 47)." % motivo)
    invs, fim = [], time.time() + 60
    try:
        import camadas as cm
        ficou = [r for r, _m in docs]
        for f in pdfs:
            if time.time() > fim:
                L.append("   Camadas: parei em %d de %d pranchas (tempo)." % (len(invs), len(pdfs)))
                break
            if base(f) in ficou:
                continue
            try:
                invs.append((base(f), cm.ler_pdf(f)))
            except Exception:  # noqa: BLE001 — PDF que o PyMuPDF não abre
                continue
        L += linhas_camadas(cia, invs)
    except (ImportError, SystemExit):
        L.append("   Camadas não lidas: falta o PyMuPDF.")
    return L


def imagens_novas(pasta):
    """Recortes da planta nova que a pasta do processo já tem, para a IA local ler (lição 47)."""
    return sorted(glob.glob(os.path.join(glob.escape(pasta), "recortes-licoes", "*.jpg")))


ROTEIRO = [
    "Itens da CIA que pedem a mesma coisa em lugares diferentes: decidir juntos, com a mesma evidência (lição 46).",
    "Texto da planta que virou desenho: a busca de texto dá zero e não prova nada; valem os recortes (lição 47).",
    "Item da planta de localização: olhar o recorte do desenho do lote, não a legenda; sem ele, \"não dá para ver\" (lição 48).",
    "Exigência condicionada (\"como foi alterada a norma\", \"caso\", \"se mantiver\"): conferir primeiro se a premissa ainda existe. Desfeita "
    "pelo RT, o item é \"cumprido por retirada da premissa\", com o porquê (lição 51).",
    "Medida cuja norma mudou: ler \"O que mudou no cadastro\" (norma A → B) antes de decidir (lição 52). Sem a ficha anterior e com a medida "
    "refeita, o item fica indefinido (lição 53).",
    "Ambiente que a CIA mandou incluir na população e aparece com ocupação e população próprias: cumprido; densidade é pergunta (lição 54).",
    "Equipamento que ficou no mesmo ponto, sem nota nova: REITERO com pergunta de confirmação (lição 55).",
    "Documento (CNH, procuração, resposta à notificação) no campo de plantas não cumpre exigência de documento (lição 58).",
    "Item de camada de extintores, alarme, hidrantes ou saída: só cumprido com a distância máxima a percorrer cotada; na saída, até local "
    "seguro (lição 59).",
    "Edificações isoladas: medidas pela tabela de cada uma, com a área, a ocupação e a altura dela (lição 60).",
    "Placas: ler o código, não só contar. S3 é para seguir em frente ou para vão sem porta; com porta é S12 ou S14 (lição 62).",
    "Laudo deferido: montar o quadro \"exigência que o laudo afasta | compensatória e onde ela aparece\". Limite de população vale igual no "
    "campo 3, no memorial e na planta. \"A diferença vem do laudo\" não cumpre o item sozinha (lições 63 e 64).",
]
