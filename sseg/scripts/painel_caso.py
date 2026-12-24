"""painel_caso.py — os quadros do checklist do SSEG.exe (2.20.0), montados só de dados, sem Claude.

Entrada: o pre-analise.json do processo (o que o RT declarou no SOL) e o marcos-resumo.json. Saída: um dicionário
que o index.html desenha. Nenhuma regra nova aqui: a rota é a rota_tabela do sseg.py, a comparação com o campo 4
usa a canon_medida do sseg.py e as células saem de tabelas.dados_linha (transcrição conferida).

Quadros:
  rota       por que esta tabela: área, altura, situação → tabela e coluna (o analista pode corrigir área e altura)
  campo4     cada medida da linha × campo 4: ok / falta / nota (analista decide) / a mais (não se notifica)
  definidora predominantes e grau de risco; empate → as linhas de cada hipótese, com as medidas que mudam
  laudo      medidas marcadas com inviabilidade e o texto do laudo
  linha      protocolo, análises, CIAs, recursos; a RT 01 e a norma de hidrantes que valem pela data de protocolo

Uso: python3 painel_caso.py <pasta do processo> [--area N] [--altura N] [--ascendente N]
"""
import json
import re
import os
import sys

import sseg
import tabelas

RISCO = {"BAIXO": 1, "MEDIO": 2, "ALTO": 3}


def _ler(pasta, nome):
    try:
        with open(os.path.join(pasta, nome), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _fonte(p):
    sit = sseg._norm(p.get("situacao_existencia"))
    return "rt05" if ("regularizada" in sit and "nao" not in sit) else "b"


# O SOL lança o depósito como "J-1 a J-4" e põe o grau de risco ao lado; a tabela (6J.1 / 6J.2) só conhece J-1…J-4.
# Pelo grau de risco: ALTO → J-4, MEDIO → J-3, BAIXO → J-2 (J-1, material incombustível, também cai na 6J.1).
# É leitura do campo do SOL, não enquadramento: o passo manda conferir a carga de incêndio (A00046913AA002, 05/12/2026).
J_POR_RISCO = {"ALTO": "J-4", "MEDIO": "J-3", "BAIXO": "J-2"}


def _divisao_tabela(p, divisao):
    """Código que a tabela conhece para a divisão do SOL, e o passo que explica a troca (ou None)."""
    if not re.match(r"^\s*J-1\s*a\s*J-4\s*$", divisao or "", re.I):
        return divisao, None
    risco = next(((o.get("grau_risco") or "").upper() for o in p.get("ocupacoes") or [] if o.get("divisao") == divisao), "")
    d = J_POR_RISCO.get(risco)
    if not d:
        return divisao, None
    return d, ("O SOL lança o depósito como 'J-1 a J-4' com risco %s: lido como %s. Conferir a carga de incêndio "
               "do depósito antes de contar (J-1 incombustível, J-2 baixa, J-3 média, J-4 alta)." % (risco.lower(), d))


def _linha(p, divisao):
    """Tabela, coluna e células da divisão, pela rota da pré-análise."""
    q = dict(p)
    q["ocupacoes"] = [dict(o, definidora=(o.get("divisao") == divisao)) for o in p.get("ocupacoes") or []]
    tab, col, s = sseg.rota_tabela(q, sseg.Saida())
    passos = [{"marca": m.strip() or "i", "texto": t} for m, t in s.linhas if t.strip() and not t.startswith("==")]
    if not tab or tab == "6?":
        return {"erro": "a rota não chegou a uma tabela", "passos": passos}
    divisao, troca = _divisao_tabela(p, divisao)
    if troca:
        passos.append({"marca": "!!", "texto": troca})
    r = tabelas.dados_linha(_fonte(p), tab, divisao, col)
    if r.get("erro") and tab != "5":
        # a rota da pré-análise só sabe a subdivisão confirmada ("6I" para a I-1); a transcrição sabe que é a 6I.1
        achou = tabelas.acha_divisao(tabelas.carrega_indice(), _fonte(p), divisao)
        if len({a[0] for a in achou}) == 1:
            r2 = tabelas.dados_linha(_fonte(p), achou[0][0], divisao, col)
            if not r2.get("erro"):
                passos.append({"marca": "i", "texto": "A transcrição do Anexo põe %s na Tabela %s (a rota dizia %s): conferir na imagem."
                               % (divisao, achou[0][0], tab)})
                r = r2
    r["passos"] = passos
    return r


MARCA_NORMA = {"OK": "ok", "!!": "atencao", "XX": "erro", "??": "pergunta", "  ": "info"}


def _normas(p):
    """A conferência que a pré-análise já faz (sseg.confere_normas): a norma citada no campo 4 × o índice, pela data
    de protocolo. Aqui só se reparte por medida, para o quadro mostrar ao lado de cada uma (pedido do Átila, 04/12/2026)."""
    por, gerais = {}, []
    nomes = sorted({m.get("medida") or "" for m in p.get("medidas") or []}, key=len, reverse=True)
    for marca, texto in sseg.confere_normas(p).linhas:
        if not texto or texto.startswith("=="):
            continue
        nome = next((n for n in nomes if n and texto.startswith(n + " — ")), None)
        item = {"estado": MARCA_NORMA.get(marca, "info"), "texto": texto[len(nome) + 3:] if nome else texto}
        if nome:
            por[sseg.canon_medida(nome) or nome] = item
        elif not texto.startswith("Data de protocolo"):
            gerais.append(item)
    return por, gerais


# 08/12/2026 (pedido do Átila, A00009804AB001): existente regularizada até 28/04/1997 — RT 05 Parte 07/2025, item 5.4
# (conferido no PDF): "é dispensada: [...] c) a instalação de sistemas hidráulicos sob comando e automáticos, caso não
# existam no local"; 5.4.1 não vale para F-6; 5.4.3 o sistema que existir atende à norma vigente. O SOL só diz o período
# de construção (ANTERIOR_1997), não a data da regularização: a linha fica amarela, com o que conferir.
_TXT_1997 = ("Pode estar dispensada: RT 05 Parte 07, item 5.4 \"c\" — regularizada até 28/04/1997 dispensa \"a instalação de "
             "sistemas hidráulicos sob comando e automáticos, caso não existam no local\" (não vale para F-6, 5.4.1). "
             "O SOL diz construção anterior a 1997: conferir se estava regularizada até 28/04/1997 e se não há %s "
             "instalado (havendo, atende à norma vigente, 5.4.3).")
DISPENSA_1997 = {"hidrantes": _TXT_1997 % "hidrante ou mangotinho", "chuveiros": _TXT_1997 % "chuveiro automático"}


def _antes_1997(p):
    return ("existente" in (p.get("situacao_existencia") or "").lower()
            and (p.get("periodo_construcao") or "").upper() == "ANTERIOR_1997"
            and not any((o.get("divisao") or "").strip().upper() == "F-6" for o in p.get("ocupacoes") or []))


def _campo4(p, linha):
    presentes, citada = {}, {}
    for m in p.get("medidas") or []:
        c = sseg.canon_medida(m.get("medida"))
        if c:
            presentes[c] = m.get("medida")
            citada[c] = (m.get("norma") or "").strip()
    try:
        normas, gerais = _normas(p)
    except Exception as e:  # a conferência não pode derrubar o quadro
        normas, gerais = {}, [{"estado": "pergunta", "texto": "Conferência das normas não rodou: %s" % e}]
    itens, exigidas = [], set()
    for l in linha.get("linhas") or []:
        c = sseg.canon_medida(l["medida"])
        if l["situacao"] == "nao":
            continue
        exigidas.add(c)
        tem = c in presentes
        if c is None:
            estado = "ver"            # nome que o check não reconhece
        elif l["situacao"] == "nota":
            estado = "nota_tem" if tem else "nota_falta"
        else:
            estado = "ok" if tem else "falta"
        it = {"medida": l["medida"], "celula": l["celula"], "notas": l["notas"], "estado": estado,
              "no_campo4": presentes.get(c), "citada": citada.get(c, ""), "norma": normas.get(c)}
        if estado in ("falta", "nota_falta") and c in DISPENSA_1997 and _antes_1997(p):
            it["estado"] = "nota_falta"   # amarelo: pode estar dispensada; quem confirma é o analista
            it["dispensa"] = DISPENSA_1997[c]
        itens.append(it)
    a_mais = [nome for c, nome in presentes.items() if c not in exigidas]
    # medida a mais também vai como linha do quadro (não se notifica, mas a norma citada se confere)
    a_mais_itens = [{"medida": nome, "citada": citada.get(c, ""), "norma": normas.get(c)} for c, nome in presentes.items() if c not in exigidas]
    return {"itens": itens, "a_mais": a_mais, "a_mais_itens": a_mais_itens, "normas_gerais": gerais}


def _definidora(p, area, altura):
    preds = [o for o in p.get("ocupacoes") or [] if o.get("predominante") and o.get("divisao")]
    marcada = next((o["divisao"] for o in preds if o.get("definidora")), None)
    out = {"predominantes": [{"divisao": o["divisao"], "descricao": o.get("descricao"), "risco": o.get("grau_risco"),
                              "marcada": bool(o.get("definidora"))} for o in preds],
           "marcada": marcada, "empate": [], "f6": any(o["divisao"].strip().upper() == "F-6" for o in preds)}
    if len(preds) < 2:
        return out
    topo = max(RISCO.get((o.get("grau_risco") or "").upper(), 0) for o in preds)
    # dois CNAEs da mesma divisão não disputam entre si (24/12/2026)
    empatadas = list(dict.fromkeys(o["divisao"] for o in preds if RISCO.get((o.get("grau_risco") or "").upper(), 0) == topo))
    if len(empatadas) < 2 or out["f6"]:
        return out
    # empate (5.1.2 b): mostra as linhas lado a lado; a decisão é do analista (Instruções, "Ocupação definidora")
    hip = {}
    for d in dict.fromkeys(empatadas):
        hip[d] = _linha(dict(p, area_total_construida=area, altura_descendente=altura), d)
    medidas = []
    for d, r in hip.items():
        for l in r.get("linhas") or []:
            if l["medida"] not in medidas:
                medidas.append(l["medida"])
    grade = []
    for m in medidas:
        cel = {}
        for d, r in hip.items():
            l = next((x for x in r.get("linhas") or [] if x["medida"] == m), None)
            cel[d] = l["celula"] if l else "-"
        ok = [d for d in cel if not hip[d].get("erro")]
        grade.append({"medida": m, "celulas": cel, "difere": len(ok) > 1 and len({cel[d] for d in ok}) > 1})
    out["empate"] = empatadas
    out["hipoteses"] = {d: {"tabela": r.get("tabela"), "coluna": r.get("coluna"), "erro": r.get("erro"),
                            "notas": r.get("notas", {})} for d, r in hip.items()}
    out["grade"] = grade
    return out


def _laudo(p, sol_laudo="", pasta=None):
    marcadas = [{"medida": m.get("medida"), "tipo": m.get("inviabilidade")} for m in p.get("medidas") or []
                if (m.get("inviabilidade") or "Nao") not in ("Nao", "NAO_POSSUI")]
    li = p.get("laudo_inviabilidade") or {}
    avisos = []
    if li.get("presente") and not marcadas:
        avisos.append("Há laudo de inviabilidade, mas nenhuma medida do campo 4 está marcada com inviabilidade.")
    if marcadas and not li.get("presente") and not sol_laudo:
        avisos.append("Medida marcada com inviabilidade e sem texto de laudo no SOL.")
    return {"presente": bool(li.get("presente") or sol_laudo), "marcadas": marcadas,
            "compensatorias": li.get("medidas_compensatorias") or [], "avisos": avisos,
            "quadro": quadro_laudo(sol_laudo, marcadas),
            # 08/12/2026: laudo corrido → quadro montado sozinho no servidor (laudo_quadro.py, preparar_caixa)
            "quadro_auto": (_ler(pasta, "laudo-quadro.json") or {}).get("linhas") or [] if pasta else []}


# 2.20.0 (pedido do Átila): o laudo já deferido em quadro prático para quem analisa (medida · o que é inviável ·
# compensatória). Só quando o texto do SOL vem rotulado ("INVIABILIDADE 1 >>> ... COMPENSATÓRIA 1 >>> ..."); laudo em
# texto corrido não se parte por script: o quadro sai do Claude (bloco sseg-laudo) e fica gravado no registro.
RX_LAUDO = re.compile(r"(INVIABILIDADE|COMPENSAT[ÓO]RIA)S?\s*(\d+)\s*[-–:>.]*\s*", re.I)
PALAVRAS_MEDIDA = [("Hidrantes e Mangotinhos", ("hidrante", "mangotinho", "reservat")),
                   ("Saída de Emergência", ("escada", "saída", "saida", "degrau", "rampa", "corrimão", "guarda-corpo", "porta", "largura", "descarga")),
                   ("Chuveiros Automáticos", ("chuveiro", "sprinkler")),
                   ("Compartimentação", ("compartimenta",)),
                   ("Acesso de Viatura", ("viatura",)),
                   ("Segurança Estrutural", ("estrutural", "trrf"))]


def _medida_do_texto(t, marcadas):
    low = (t or "").lower()
    nomes = [m["medida"] for m in marcadas if m.get("medida")]
    for nome, pal in PALAVRAS_MEDIDA:
        if any(x in low for x in pal):
            alvo = next((n for n in nomes if sseg.canon_medida(n) == sseg.canon_medida(nome)), None)
            return alvo or nome
    return nomes[0] if len(nomes) == 1 else ""


def quadro_laudo(texto, marcadas=()):
    partes = RX_LAUDO.split(texto or "")
    if len(partes) < 4:
        return []
    linhas = {}
    for i in range(1, len(partes) - 2, 3):
        tipo, n, corpo = partes[i].upper()[:3], int(partes[i + 1]), " ".join(partes[i + 2].split())
        linhas.setdefault(n, {"n": n, "inviabilidade": "", "compensatoria": ""})["inviabilidade" if tipo == "INV" else "compensatoria"] = corpo
    out = []
    for n in sorted(linhas):
        l = linhas[n]
        l["medida"] = _medida_do_texto(l["inviabilidade"], list(marcadas))
        out.append(l)
    return out if any(l["inviabilidade"] for l in out) else []


def _linha_tempo(p, marcos):
    ev = []
    prot = (marcos or {}).get("protocolo") or p.get("data_protocolo")
    if prot:
        ev.append({"data": prot, "tipo": "protocolo", "texto": "Protocolo (1ª análise)"})
    for a in (marcos or {}).get("analises") or []:
        ev.append({"data": a.get("data"), "tipo": (a.get("resultado") or "").lower(),
                   "texto": {"CIA": "CIA emitida", "CA": "Aprovado (CA)"}.get(a.get("resultado"), a.get("resultado") or "Análise")})
    for r in (marcos or {}).get("recursos") or []:
        ev.append({"data": r.get("data"), "tipo": "recurso", "texto": "Recurso" + (": " + r["descricao"] if r.get("descricao") else "")})
    for n in (marcos or {}).get("novos") or []:
        ev.append({"data": n.get("data"), "tipo": "marco", "texto": n.get("descricao") or ""})
    ev = sorted([e for e in ev if e.get("data")], key=lambda e: e["data"])
    return {"protocolo": prot, "analise": (marcos or {}).get("analise") or p.get("analise"), "eventos": ev,
            "normas": [n["texto"] for n in vigencia(prot)]}


# Instruções do projeto, "Vigência por data de protocolo" (só as transições que lá estão levantadas):
# RT 01/2024 desde 01/01/2025 (Art. 2º), revogando a RT 01/2022; RT 17 Parte 01/2025 desde 01/01/2027 (Art. 2º), antes
# a NBR 13714 pela Tabela 2 da RT 01/2024 (RT 17 facultativa desde a publicação). As demais RTs: conferir na fonte.
TRANSICOES = [
    {"data": "2025-01-01", "antes": "RT 01/2022", "depois": "RT 01/2024", "fonte": "RT 01/2024, Art. 2º"},
    {"data": "2027-01-01", "antes": "hidrantes: NBR 13714 ou RT 17 Parte 01/2025 (facultativa); nenhuma das duas é pendência",
     "depois": "hidrantes: RT 17 Parte 01/2025", "fonte": "RT 17 Parte 01/2025, Art. 2º; RT 01/2024, Tabela 2"},
]


def vigencia(prot):
    """[{texto, fonte, transicao}] — o que vale para o PPCI pela data de protocolo para a 1ª análise (AAAA-MM-DD)."""
    if not prot:
        return []
    return [{"texto": t["depois"] if prot >= t["data"] else t["antes"], "fonte": t["fonte"], "transicao": t["data"]}
            for t in TRANSICOES]


def montar(pasta, area=None, altura=None, sol_laudo="", ascendente=None):
    p = _ler(pasta, "pre-analise.json")
    if not p:
        return {"erro": "sem pre-analise.json: rode a pré-análise"}
    decl = {"area": p.get("area_total_construida"), "altura": p.get("altura_descendente"),
            "ascendente": p.get("altura_ascendente"), "situacao": p.get("situacao_existencia")}
    if area not in (None, ""):
        p["area_total_construida"] = float(area)
    if altura not in (None, ""):
        p["altura_descendente"] = float(altura)
    if ascendente not in (None, ""):
        p["altura_ascendente"] = float(ascendente)
    governa, qual = sseg.altura_governante(p)
    # F-6 entre as predominantes é sempre a definidora, mesmo com outra marcada pelo RT (RT 01/2024, 5.1.2.1; 24/12/2026)
    defi = sseg.divisao_definidora(p) or \
        next((o.get("divisao") for o in p.get("ocupacoes") or [] if o.get("predominante")), None)
    rota = _linha(p, defi) if defi else {"erro": "nenhuma ocupação predominante no cadastro"}
    return {
        "declarado": decl,
        "usado": {"area": p.get("area_total_construida"), "altura": p.get("altura_descendente"),
                  "ascendente": p.get("altura_ascendente"), "governante": governa, "qual": qual,
                  "corrigido": any(v not in (None, "") for v in (area, altura, ascendente))},
        "divisao": defi,
        "rota": rota,
        "campo4": _campo4(p, rota) if not rota.get("erro") else None,
        "definidora": _definidora(p, p.get("area_total_construida"), p.get("altura_descendente")),
        "laudo": _laudo(p, sol_laudo, pasta),
        "linha": _linha_tempo(p, _ler(pasta, "marcos-resumo.json")),
    }


if __name__ == "__main__":
    a = sys.argv[1:]
    kw = {}
    for chave in ("--area", "--altura", "--ascendente"):
        if chave in a:
            kw[chave[2:]] = a[a.index(chave) + 1]
    print(json.dumps(montar(a[0], **kw), ensure_ascii=False, indent=1))
