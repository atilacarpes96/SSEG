#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_reanalise.py — conferências da reanálise que saíram do aprendizado com as análises dos colegas (reanálises do
Sd Patrick, CA da Sd Faleiro no A00050906AA001 e treino às cegas com CIAs do Sd Carpes concluídas por outros
analistas). As 17 lições foram aprovadas pelo Átila em 20/12/2026, com três ressalvas:
  - a 13 é só aviso: a reanálise confere os itens da CIA (Portaria 010/2018, Art. 3º, § 2º; RT 05 P1.1, 6.4.4.2);
    achado novo vai ao analista, que decide se notifica por autotutela (Art. 2º, § 2º);
  - a 10 só com a parte que tem norma: população por compartimento na planta (RT de Implantação, 6.3.6.1.2.4,
    Nota 02); distribuir a população limitada por laudo entre os compartimentos é aviso, não regra;
  - a 4 cita o item 5.8.4.1 da RT 11; a 12 só entra com as medidas exigidas para a ocupação, cada uma com a norma dela.
Lições 24 a 36 (treino às cegas de 21/12: A00036904AA002 e A00017004AA001) aprovadas pelo Átila em 21/12/2026;
RT 14 (5.4.1.1, 5.4.3.2, Tabela 2) e RT 10/2024 (5.1.2, a) conferidas no PDF antes de aplicar.
Lições 20 a 23 (treino às cegas do A00045247AB001) aprovadas pelo Átila em 21/12/2026: item de desenho sem mudança de
texto vira "não dá para ver" com recorte; recorte em volta de cada ambiente citado na CIA; porta "mantida aberta"
(Anexo D) só no 5.5.4.9; F-8 com assentos fixos pela Nota N do Anexo A (as duas últimas conferidas no PDF da RT 11).
Lições 18 e 19 (treino às cegas do A00009804AB001) aprovadas pelo Átila em 20/12/2026: ressalva de dispensa na CIA e
o JSON do SOL não prova o que o RT consegue editar.

A pré-análise (pre_analise.py) chama secao() quando é reanálise. O que dá para conferir sem IA vira linha marcada
("!!" achado, "??" conferir); o resto vai como roteiro para o Claude da reanálise, que lê a pré-análise primeiro.
"""

import datetime
import glob
import os
import re
import subprocess

POP = re.compile(r"POPULA[ÇC][ÃA]O\s*(TOTAL)?[^=:\n]{0,20}[=:]\s*(\d{1,5})", re.I)
MEDIDA = re.compile(r"\b(\d{2,3}(?:[.,]\d)?)\s*[xX]\s*(\d{2,3}(?:[.,]\d)?)\b")
DESATIVADA = re.compile(r"desativad[ao]s?", re.I)
DESENHO = re.compile(r"linha de chamada|\bcor\b|na cor|em vermelho|fachada|sentido de abertura|hachur|representa[çc]",
                     re.I)
ABERTA = re.compile(r"perman\w+\s+(totalmente\s+)?abert|mantid\w+\s+(totalmente\s+)?abert|anexo\s+[\"“]?d\b", re.I)
AMBIENTES = ("copa", "cozinha", "refeitório", "tesouraria", "cofre", "SAO", "depósito", "almoxarifado", "estoque",
             "escritório", "recepção", "auditório", "vestiário", "lavanderia", "câmara fria", "casa de máquinas",
             "central de GLP", "subestação", "gerador", "CPD", "arquivo", "dormitório", "alojamento", "garagem",
             "salão de festas", "brinquedoteca", "academia", "sala de reunião", "sala de aula", "laboratório",
             "oficina", "despensa", "mezanino", "subsolo", "guarita")
CAPACIDADE = re.compile(r"\b(?:(\d{1,2})\s*-?\s*A\s*:\s*)?(\d{1,3})\s*-?\s*B\s*(?::\s*C)?\b")
AREA_QUADRO = re.compile(r"[ÁA]REA\s+(?:CONSTRU[ÍI]DA\s+)?TOTAL[^:=\n]{0,45}[:=]\s*(\d{1,3}(?:\.\d{3})*,\d{1,2}|\d+,\d{1,2})\s*m",
                         re.I)
TERMOS_ITEM = ("extintor", "hidrante", "mangotinho", "botoeira", "acionador", "alarme", "detector", "sprinkler",
               "chuveiro", "isolamento", "parede corta-fogo", "mezanino", "escada", "rampa", "corrimão", "guarda-corpo",
               "porta", "saída", "iluminação", "sinalização", "central de GLP", "GLP", "tanque", "IBC", "vaso de pressão",
               "recalque", "reservatório", "RTI", "viatura", "escala", "legenda", "quadro de áreas", "população")
RESSALVA = re.compile(r"desconsiderar\s+(est[ae]|a presente)\s+(notifica|exig|item|inconformidade)|"
                      r"caso o sistema n[ãa]o permit|se o sistema n[ãa]o permit", re.I)

ROTEIRO = [
    "Item que sumiu da planta ou do cadastro: antes de dar como cumprido, ver se a população mudou ou se houve laudo "
    "ou recurso deferido no meio (lição 1). Sumir por isso não é corrigir na planta: registrar o porquê.",
    "REITERO só quando o RT manteve a mesma solução. Solução diferente que também não atende vira exigência nova, "
    "com texto próprio (lição 2).",
    "Recorte que não mostra o assunto não prova nada: procurar o texto (rótulo, número, cota) na prancha inteira "
    "antes de concluir (lição 3).",
    "Saída de emergência: conferir a largura em cada rota de fuga até a porta que cada setor usa de fato, não só na "
    "saída que o RT alterou (lição 5; RT 11, 5.4.1.2 e 5.4.1.2.1).",
    "Escada que passou de 2,20 m de largura: corrimão intermediário com segmentos de 1,20 m a 1,80 m e lanços de no "
    "mínimo 1,10 m (lição 4; RT 11, 5.8.4.1, alíneas a e b). Correção de uma exigência pode criar outra.",
    "Cadastro (campo 3, 4 e 5) se confere pelo JSON, sem planta (lição 7). No campo 4, ler se a medida está marcada "
    "Sim ou Não (inclusive compartimentação), não só se ela aparece na lista (lição 15).",
    "Na legenda, vale o rótulo junto ao desenho, não o quadro padrão de simbologia (lição 15).",
    "Notificação diz onde está o problema: prancha, pavimento, ambiente ou número do equipamento (lição 9).",
    "Achado novo que toca um item já dado como cumprido reabre o item e ele é decidido de novo (lição 11).",
    "Compartimento novo ou redefinido: conferir nele as medidas exigidas para a ocupação (extintor, saídas e, se "
    "exigidas, iluminação e sinalização), cada exigência com o item da norma da medida (lição 12).",
    "Exigência de posição (extintor, porta, parede): olhar em volta do elemento citado mesmo sem mudança de texto na "
    "prancha; mudança só de desenho não aparece na comparação de texto (lição 14).",
    "Escopo: a reanálise confere os itens da CIA (Portaria 010/2018, Art. 3º, § 2º). Pode-se conferir o resto, mas "
    "achado novo é AVISO ao analista em \"Observações\"; se ele decidir notificar, é por autotutela (Art. 2º, § 2º) "
    "(lição 13).",
    "Exigência da CIA com ressalva de dispensa (\"caso o sistema não permita, desconsiderar\"): se o dado não mudou, "
    "o item conta como dispensado pela própria CIA e não vira REITERO; desconfiança de que o sistema permitia vai "
    "como aviso em \"Observações\" (lição 18, A00009804AB001).",
    "O JSON do SOL mostra o dado, não o que o RT consegue editar na tela: ter o campo (ex.: subsolo por ocupação "
    "subsidiária) não prova que o RT podia corrigi-lo. Não concluir pelo JSON o que o sistema permite (lição 19).",
    "Item de desenho (linha de chamada, cor, fachada, sentido de abertura) sem mudança no texto da planta: a "
    "comparação de texto não enxerga desenho. Marcar \"não dá para ver\" e olhar o recorte da região, nunca "
    "reiterar só porque o texto não mudou (lição 20).",
    "Ambiente citado na CIA (copa, tesouraria, SAO...): procurar o nome na planta nova e olhar o recorte em volta, "
    "mesmo sem mudança de texto (lição 21).",
    "Nota de porta \"permanece aberta\" / Anexo D: o 5.5.4.9 da RT 11 só vale para porta de saída em comunicação "
    "direta com o espaço livre exterior térreo (e, pela nota, acesso de ocupação autônoma em edificação mista), fora "
    "das divisões F-5, F-6, F-11, F-12, grupo L e M-2. Porta interna não cabe nele: exigência com esse fundamento "
    "(lição 22).",
    "Copa ou refeitório reclassificado como F-8: \"será admitido o layout dos assentos fixos (permanente) apresentado "
    "em planta baixa\" para a população (RT 11, Anexo A, Nota N); cozinha e apoio pela Nota H (1 pessoa/7 m²) "
    "(lição 23).",
    "Legenda: antes de escrever \"a legenda não indica\", buscar o termo no texto da prancha INTEIRA e mostrar ao "
    "analista o que achou; achando, perguntar se o símbolo usado é o da legenda (lição 25).",
    "Exigência com vários pedidos (tanques, IBCs, vasos...): decidir cada pedido separado, nunca um Ok para todos; o "
    "que seguir com o mesmo rótulo da planta anterior vem destacado (\"rótulo igual ao de antes, aceita?\") "
    "(lição 27).",
    "ART e procuração: julgar só pela mais recente de cada papel e dizer qual arquivo foi lido; a substituída não "
    "gera REITERO (lição 29).",
    "Antes de fechar a análise: listar as perguntas ligadas a itens da CIA anterior que ficaram sem resposta clara e "
    "pedir a decisão do analista em cada uma (lição 30).",
    "Item da CIA que ficou em \"não dá para ver\" não autoriza CA: com qualquer um deles a conclusão é "
    "\"indefinida\", com a lista do que falta conferir (lição 34).",
    "Exigência nova por autotutela: parágrafo inteiro, em linha própria, no fim do item (Portaria 010/2018, Art. 2º, "
    "§ 2º); a revisão da CIA acusa o parágrafo quebrado (lição 28).",
    "Exigência de documento: conferir na lista de documentos do processo (seção \"Documentos dos envolvidos\") "
    "antes de reiterar (lição 17). Cadastro da análise anterior: \"O que mudou no cadastro\" (lição 16).",
]


def _ms(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1000)
    except (TypeError, ValueError, OSError):
        return None


def entre_analises(marcos_lista):
    """Laudo de inviabilidade ou recurso concluído depois da última CIA de análise técnica (lição 1)."""
    ms = sorted((m for m in marcos_lista or [] if isinstance(m, dict)), key=lambda m: m.get("dthMarco") or 0)
    ult = max((m.get("dthMarco") or 0 for m in ms if (m.get("descricao") or "").startswith("Conclusão de análise técnica - CIA")),
              default=None)
    if ult is None:
        return []
    out = []
    for m in ms:
        d = (m.get("descricao") or "")
        if (m.get("dthMarco") or 0) > ult and re.search(r"inviabilidade|recurso", d, re.I) and re.search(r"Conclus|Finaliza|Deferi|Indeferi|Decis", d, re.I):
            q = _ms(m.get("dthMarco"))
            out.append("%s %s" % (q.strftime("%d/%m/%Y") if q else "?", d))
    return out


def texto_pdf(arq):
    try:
        r = subprocess.run(["pdftotext", "-layout", arq, "-"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def populacao_planta(txt):
    """(soma dos rótulos de compartimento, total declarado na planta ou None, nº de rótulos)."""
    soma, total, n = 0, None, 0
    for m in POP.finditer(txt or ""):
        if m.group(1):
            total = int(m.group(2))
        else:
            soma += int(m.group(2))
            n += 1
    return soma, total, n


def medidas_lxa(txt):
    return {"%sx%s" % (a.replace(",", "."), b.replace(",", ".")) for a, b in MEDIDA.findall(txt or "")}


def _plantas(pasta):
    pl = os.path.join(pasta, "plantas")
    todos = sorted(glob.glob(os.path.join(pl, "*.pdf")))
    antes = [f for f in todos if os.path.basename(f).lower().startswith("anterior")]
    return [f for f in todos if f not in antes], antes


def ressalvas(cia_txt):
    """Trechos da CIA anterior com ressalva de dispensa (lição 18, aprovada em 20/12/2026)."""
    out = []
    for par in re.split(r"\n\s*-\s+", cia_txt or ""):
        if RESSALVA.search(par):
            out.append(" ".join(par.split())[:140])
    return out


def ambientes_citados(cia_txt):
    """Ambientes da lista que a CIA cita (lição 21), na ordem da lista."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))  # noqa: E731
    txt = sa(cia_txt or "")
    return [a for a in AMBIENTES if re.search(r"\b%s\b" % re.escape(sa(a)), txt)]


def itens_desenho(cia_txt):
    """Trechos da CIA que pedem algo de desenho (lição 20)."""
    return [" ".join(p.split())[:120] for p in re.split(r"\n\s*-\s+", cia_txt or "") if DESENHO.search(p)]


def recortes_ambientes(pdfs, nomes, destino, maximo=8):
    """Recorta a planta em volta de cada ambiente citado (lição 21). Devolve [(nome, arquivo)] e [nomes sem rótulo]."""
    import palpite_local as pl
    feitos, sem = [], []
    for nome in nomes:
        achou = False
        for pdf in pdfs:
            try:
                ws, tam = pl.palavras(pdf)
            except Exception:  # noqa: BLE001
                continue
            for pg in sorted(ws):
                for (x, y) in pl.ocorrencias(ws[pg], nome)[:2]:
                    if sum(1 for n, _ in feitos if n == nome) >= 2:
                        break
                    if len(feitos) >= maximo:
                        return feitos, sem
                    os.makedirs(destino, exist_ok=True)
                    arq = os.path.join(destino, "amb%02d_%s.jpg" % (len(feitos) + 1, re.sub(r"\W+", "_", nome)[:20]))
                    try:
                        open(arq, "wb").write(pl.recorte(pdf, pg, pl._caixa(x, y, tam[pg]), 0, dpi=110, jpeg=True))
                        feitos.append((nome, arq))
                        achou = True
                    except Exception:  # noqa: BLE001
                        pass
        if not achou:
            sem.append(nome)
    return feitos, sem


def extintores_fracos(txt):
    """Capacidades de extintor na planta com parte B abaixo de 10-B (lição 24): RT 14, 5.4.1.1 (unidade extintora) e
    5.4.3.2 (abaixo do risco baixo da Tabela 2, 10-B, não conta para a Tabela 2). Aviso: o agente e a classe de risco
    são do analista (CO2 2-B:C ainda é unidade extintora pelo 5.4.1.1, c)."""
    out = set()
    for m in CAPACIDADE.finditer(txt or ""):
        b = int(m.group(2))
        if 0 < b < 10:
            out.add(re.sub(r"\s+", "", m.group(0)).upper())
    return sorted(out)


def area_quadro(txt):
    """Maior 'ÁREA (CONSTRUÍDA) TOTAL ...: n m²' do texto da planta (lição 26), em m²; None sem rótulo."""
    v = [float(x.replace(".", "").replace(",", ".")) for x in AREA_QUADRO.findall(txt or "")]
    return max(v) if v else None


def termos_dos_itens(cia_txt):
    """Termos de equipamento/ambiente citados nos itens da CIA (lições 32 e 35)."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))  # noqa: E731
    txt = sa(cia_txt or "")
    out = [x for x in TERMOS_ITEM if re.search(r"\b%s" % re.escape(sa(x)), txt)] + ambientes_citados(cia_txt)
    return list(dict.fromkeys(out))


def busca_termos(termos, txt_antes, txt_depois):
    """Ocorrências de cada termo no texto inteiro das pranchas antes e depois (lição 32: não depender da lista de
    mudanças, que pode vir cortada)."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", (s or "").lower()) if not unicodedata.combining(c))  # noqa: E731
    a, d = sa(txt_antes), sa(txt_depois)
    return [(x, len(re.findall(r"\b%s" % re.escape(sa(x)), a)), len(re.findall(r"\b%s" % re.escape(sa(x)), d)))
            for x in termos]


def razao_escala(ws_a, ws_d):
    """Razão (depois/antes) das distâncias entre os mesmos rótulos que aparecem uma única vez nas duas páginas
    (lição 33). Perto de 0,5 sugere 1:50 → 1:100. Indício, não prova. None sem pares suficientes."""
    import itertools
    import statistics
    def unicos(ws):
        c = {}
        for w in ws:
            if len(w[0]) >= 3 and not w[0].isdigit():
                c.setdefault(w[0], []).append(((w[1] + w[3]) / 2, (w[2] + w[4]) / 2))
        return {k: v[0] for k, v in c.items() if len(v) == 1}
    ua, ud = unicos(ws_a), unicos(ws_d)
    comuns = sorted(set(ua) & set(ud))[:40]
    r = []
    for p, q in itertools.combinations(comuns, 2):
        da = ((ua[p][0] - ua[q][0]) ** 2 + (ua[p][1] - ua[q][1]) ** 2) ** 0.5
        dd = ((ud[p][0] - ud[q][0]) ** 2 + (ud[p][1] - ud[q][1]) ** 2) ** 0.5
        if da > 50:
            r.append(dd / da)
    return round(statistics.median(r), 2) if len(r) >= 10 else None


def docs_resumo(api):
    """ARTs e documentos/procurações dos envolvidos, sem nome de pessoa (lições 29 e 36). O mais recente de cada papel
    é o de maior id de arquivo (o SOL numera em ordem de inclusão)."""
    import documentos
    out, maior = [], {}
    for d in documentos.lista(api):
        out.append({"papel": d["papel"], "arquivo": d["nome"], "id": d["id"]})
        maior[d["papel"]] = max(maior.get(d["papel"], 0), d["id"])
    for a in ((api or {}).get("especSeguranca") or {}).get("arts") or []:
        arq = a.get("arquivo") if isinstance(a, dict) else None
        if isinstance(arq, dict) and arq.get("id"):
            out.append({"papel": "ART", "arquivo": arq.get("nomeArquivo") or "", "id": int(arq["id"])})
            maior["ART"] = max(maior.get("ART", 0), int(arq["id"]))
    for d in out:
        d["mais_recente"] = d["id"] == maior.get(d["papel"])
    return out


def secao(pasta, api, marcos_lista=None, cia_txt=""):
    L = ["== Conferências da reanálise (lições aprovadas em 20/12/2026, licoes_reanalise.py) =="]
    meio = entre_analises(marcos_lista)
    if meio:
        L.append("!! Entre a última CIA e esta análise: %s. Item que sumiu pode ter saído por isso, e não por correção "
                 "na planta (lição 1)." % "; ".join(meio))
    atuais, antes = _plantas(pasta)
    if atuais:
        txt = "\n".join(texto_pdf(f) for f in atuais)
        des = sorted({m.group(0).lower() for m in DESATIVADA.finditer(txt)})
        if des:
            L.append("!! A planta tem área marcada \"%s\": área desativada continua sendo da edificação; conferir as "
                     "medidas dela (lição 8)." % ", ".join(des))
        soma, total, n = populacao_planta(txt)
        pop_sol = ((api or {}).get("caracteristica") or {}).get("populacaoTotal")
        if n:
            linha = "Rótulos de população na planta: %d, somando %d%s; campo 3 do SOL: %s." % (
                n, soma, (" (a planta declara total %d)" % total) if total is not None else "", pop_sol)
            dif = pop_sol is not None and soma != pop_sol and (total is None or total != pop_sol)
            L.append(("?? " if dif else "   ") + linha + (" Não batem: conferir antes de aceitar a população (lição 10)."
                                                          if dif else ""))
            if meio and any("inviabilidade" in x.lower() for x in meio):
                L.append("?? Há laudo no meio: se ele limitou a população, a planta deve mostrar a população de cada "
                         "compartimento (RT de Implantação, 6.3.6.1.2.4, Nota 02). Distribuir o total limitado entre os "
                         "compartimentos é critério do analista, não regra (aviso).")
        else:
            L.append("?? Não achei rótulos \"POPULAÇÃO = n\" na planta: a população de cada compartimento é exigida na "
                     "camada de saída de emergência (RT de Implantação, 6.3.6.1.2.4, Nota 02). Conferir na planta.")
        if antes:
            a, d = medidas_lxa("\n".join(texto_pdf(f) for f in antes)), medidas_lxa(txt)
            sai, entra = sorted(a - d), sorted(d - a)
            if sai or entra:
                L.append("   Medidas LxA (portas, vãos) que mudaram no texto da planta: saíram %s; entraram %s. Medida nova "
                         "no lugar da notificada confirma a correção (lição 6)." % (", ".join(sai[:12]) or "—",
                                                                                 ", ".join(entra[:12]) or "—"))
    else:
        L.append("   Plantas desta análise não estão na pasta: as conferências de texto da planta (população, "
                 "\"desativada\", medidas de porta) ficam para quando elas chegarem.")
    if atuais:
        if ABERTA.search(txt):
            L.append("?? A planta tem porta \"mantida aberta\" / Anexo D: só vale se for saída em comunicação direta com o "
                     "exterior térreo (ou acesso de ocupação autônoma em mista) e fora de F-5, F-6, F-11, F-12, L e M-2 "
                     "(RT 11, 5.5.4.9 e nota). Porta interna: exigência (lição 22).")
        divs = {((o.get("cnae") or {}).get("divisao") or "") for o in ((api or {}).get("caracteristica") or {}).get("ocupacoes") or []}
        if ("F-8" in divs or re.search(r"\bF-8\b", txt)) and re.search(r"copa|refeit", (cia_txt or "") + txt, re.I):
            L.append("?? Copa/refeitório em F-8: a população pode sair dos assentos fixos desenhados (RT 11, Anexo A, "
                     "Nota N: \"será admitido o layout dos assentos fixos\"); contar os assentos na planta (lição 23).")
        amb = ambientes_citados(cia_txt)
        if amb:
            feitos, sem = recortes_ambientes(atuais, amb, os.path.join(pasta, "recortes-licoes"))
            if feitos:
                L.append("   Recortes dos ambientes citados na CIA (lição 21): %s." % "; ".join(
                    "%s → %s" % (n, os.path.relpath(a, pasta)) for n, a in feitos))
            if sem:
                L.append("?? Ambiente citado na CIA sem rótulo no texto da planta nova: %s. Procurar no desenho (lição 21)."
                         % ", ".join(sem))
    car = (api or {}).get("caracteristica") or {}
    if atuais:
        if re.search(r"extint", cia_txt or "", re.I):
            fr = extintores_fracos(txt)
            if fr:
                L.append("?? Extintores na planta com capacidade abaixo de 10-B: %s. Abaixo do risco baixo da Tabela 2 não "
                         "contam para ela (RT 14, 5.4.3.2); unidade extintora pelo 5.4.1.1. Aviso: conferir agente e classe "
                         "de risco (lição 24)." % ", ".join(fr))
        aq = area_quadro(txt)
        ac, ap = car.get("areaConstruida"), car.get("areaProtegida")
        if aq and ac and abs(aq - float(ac)) > 0.5:
            L.append("?? Quadro de áreas da planta nova: %.2f m²; SOL: construída %.2f m², protegida %s m² (diferença %.2f m²). "
                     "Decidir: aceito, notifico ou outro motivo (lição 26)." % (aq, float(ac), ap, aq - float(ac)))
        med = [((m.get("tipo") or {}).get("nome") or "") for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []]
        if any("viatura" in m.lower() for m in med):
            impl = [f for f in atuais if re.search(r"implanta|situa", os.path.basename(f), re.I)] or atuais
            feitos, _ = recortes_ambientes(impl, ["viaturas", "viatura", "acesso"], os.path.join(pasta, "recortes-licoes"), maximo=3)
            L.append("?? Campo 4 tem Acesso de Viaturas: o quadro não prova a via. Conferir a largura livre do arruamento "
                     "interno, mínimo 6 m (RT 10/2024, 5.1.2, a); sem cota legível, \"largura do arruamento interno não "
                     "conferida\". Fora da CIA anterior é aviso (lição 31)%s." % (
                         (": " + ", ".join(os.path.relpath(a, pasta) for _, a in feitos)) if feitos else ""))
        if antes:
            ta = "\n".join(texto_pdf(f) for f in antes)
            b = [x for x in busca_termos(termos_dos_itens(cia_txt), ta, txt) if x[1] or x[2]]
            if b:
                L.append("   Termos dos itens da CIA no texto inteiro das pranchas (antes → depois): %s (lição 32)."
                         % "; ".join("%s %d→%d" % x for x in b))
            if re.search(r"\bescala\b", cia_txt or "", re.I):
                try:
                    import palpite_local as pl
                    wa, wd = pl.palavras(antes[0])[0], pl.palavras(atuais[0])[0]
                    r = razao_escala(wa.get(min(wa)) or [], wd.get(min(wd)) or []) if wa and wd else None
                except Exception:  # noqa: BLE001
                    r = None
                if r:
                    L.append("?? Item de escala: distância entre os mesmos rótulos mudou na razão %.2f (depois/antes); perto "
                             "de 0,5 indica 1:50 → 1:100. Indício, não prova: confirmar por cota (lição 33)." % r)
    docs = []
    try:
        docs = docs_resumo(api)
    except Exception:  # noqa: BLE001
        pass
    if docs:
        L.append("   ARTs e documentos dos envolvidos (o mais recente de cada papel vale; lição 29): %s." % "; ".join(
            "%s %s%s" % (d["papel"], d["arquivo"] or d["id"], " (mais recente)" if d["mais_recente"] else " (anterior)")
            for d in docs))
    for d in itens_desenho(cia_txt):
        L.append("?? Item de desenho: \"%s...\". Sem mudança de texto não prova nada: \"não dá para ver\" + recorte "
                 "(lição 20)." % d)
    if re.search(r"escada", cia_txt or "", re.I):
        L.append("?? A CIA anterior trata de escada: se a largura passou de 2,20 m, conferir o corrimão intermediário "
                 "(RT 11, 5.8.4.1, a e b) (lição 4).")
    for r in ressalvas(cia_txt):
        L.append("?? Item da CIA anterior com ressalva de dispensa: \"%s...\". Dado sem mudança = dispensado pela própria "
                 "CIA, não REITERO; o resto é aviso (lição 18)." % r)
    L += ["", "Roteiro da reanálise:"] + ["  - " + r for r in ROTEIRO]
    return "\n".join(L) + "\n\n"
