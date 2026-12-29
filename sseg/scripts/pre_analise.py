#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pre_analise.py — pré-análise documental, sem modelo (zero token).

Para cada processo com o JSON do SOL na pasta (api-<ID>.json, gravado pelo sol_caixa.py):
  1. converte para o formato do `sseg.py check` (o mesmo de `sseg.py schema`) → pre-analise.json;
  2. roda o `check` (definidora, rota da tabela, normas do campo 4, travas) → pre-analise.txt.
A conversa da análise começa lendo o pre-analise.txt em vez de refazer essa leitura.
Antes da caixa (28/10/2026): processo distribuído e ainda não concluído recebe do sol_base.py o
base-api-<ID>.json (o licenciamento da base do servidor), e a pré-análise sai dele. Nome diferente de
propósito: o api-<ID>.json é o que faz o sol_caixa.py marcar o processo como novo na caixa.

O QUE NÃO FAZ
-------------
  - Não decide nada: é o `check` de sempre, e o que ele marca com ?? continua sendo do analista.
  - Data de protocolo da 1ª análise: não está no JSON do licenciamento (fica na aba Marcos) e
    decide a versão das RTs. Fica vazia, e o check pede (trava de vigência por protocolo).
  - Laudo de inviabilidade: marca "presente", mas não separa as compensatórias (ler o laudo é do
    analista); a lista vai vazia.
  - Não sobrescreve pre-analise.* mais novo que o api-<ID>.json (use --forcar).

USO
---
  python3 sseg/scripts/pre_analise.py                 # todos os processos da caixa (.caixa/caixa.json)
  python3 sseg/scripts/pre_analise.py A00024749AA002  # só estes
  python3 sseg/scripts/pre_analise.py A00024749AA002 --forcar --pasta <pasta dos processos>  # refaz já (botão do SSEG.exe)
"""

import argparse
import glob
import json
import time
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PROCESSOS = os.path.normpath(os.path.join(AQUI, "..", "processos"))
SSEG = os.path.join(AQUI, "sseg.py")

_INVIAB = {"NAO_POSSUI": "Nao", "POSSUI_TOTAL": "Total", "POSSUI_PARCIAL": "Parcial"}


def _espaco(s):
    return re.sub(r"\s+", " ", s or "").strip()


def _sim(v):
    return v is True or str(v).upper() in ("SIM", "TRUE")


def converter(api):
    """JSON do SOL (GET /licenciamentos/<ID>) → formato do `sseg.py check`. Só copia campos."""
    c = api.get("caracteristica") or {}
    esp = api.get("especSeguranca") or {}
    ed = (c.get("edificacao") or "").upper()
    if ed == "EXISTENTE":
        situacao = "existente regularizada" if c.get("regularizada") else "existente nao regularizada"
    elif ed:
        situacao = "a construir"  # NOVA / A_CONSTRUIR: o SOL só tem os dois lados
    else:
        situacao = ""
    ocupacoes = []
    for o in c.get("ocupacoes") or []:
        cnae = o.get("cnae") or {}
        ocupacoes.append({
            "divisao": cnae.get("divisao") or "",
            "descricao": _espaco(cnae.get("descricao")),
            "cnae": cnae.get("cnae") or "",
            "area": 0,  # o SOL não dá área por ocupação
            "carga_incendio": o.get("cargaIncendio"),
            "grau_risco": o.get("grauRisco"),
            "predominante": (o.get("ocupacao") or "").upper() == "PREDOMINANTE",
            "subsolo": _sim(o.get("subsolo")),
            "definidora": bool(o.get("determinaSeguranca")),  # o que o RT marcou, não o que vale
        })
    medidas = []
    for m in esp.get("medidas") or []:
        medidas.append({
            "medida": _espaco((m.get("tipo") or {}).get("nome")),
            "norma": _espaco((m.get("norma") or {}).get("nome")),
            "inviabilidade": _INVIAB.get(m.get("inviabilidade"), m.get("inviabilidade") or "Nao"),
            "compartimentacao": "Sim" if m.get("compartimentacao") else "Nao",
            "status": "Analisar",
        })
    laudo = (esp.get("laudo") or {}).get("txtClob") or ""
    return {
        "processo": api.get("numero"),
        "analise": "?",
        "data_protocolo": None,
        "situacao_existencia": situacao,
        "periodo_construcao": c.get("periodoConstrucao"),
        "caracteristica_construtiva": c.get("caracteristicaConstrutiva"),
        "area_total_construida": c.get("areaConstruida"),
        "area_a_proteger": c.get("areaProtegida"),
        "pavimentos": {"acima": c.get("pavimAcimaSolo") or 0, "subsolo": c.get("pavimAbaixoSolo") or 0},
        "area_subsolo": c.get("areaSubsolo"),
        "altura_descendente": c.get("alturaDescendente"),
        "altura_ascendente": c.get("alturaAscendente"),
        "populacao_total": c.get("populacaoTotal"),
        "pavimento_maior_populacao": {"area": c.get("areaMaiorPopulacao"), "populacao": c.get("populacaoPavimMaior")},
        "isolamento_risco": _sim((api.get("localizacao") or {}).get("isolamentoRisco")),
        "ocupacoes": ocupacoes,
        "medidas": medidas,
        "riscos_especificos": [{"risco": _espaco(str((r.get("tipo") or {}).get("nome") or r.get("tipo") or "")),
                                "detalhe": "", "status": "Analisar"} for r in api.get("especsRiscos") or []],
        "elementos_graficos": [{"nome": _espaco(e.get("descricao")), "tipo": e.get("tipo"), "status": "Analisar"}
                               for e in api.get("elemGraficos") or [] if e.get("situacao") != "INATIVO"],
        "demais_inconformidades": [],
        "laudo_inviabilidade": {"presente": bool(_espaco(re.sub(r"<[^>]+>", " ", laudo))),
                                "medidas_compensatorias": []},
    }


INICIO_CIA = "apresentou as seguintes inconformidades"  # frase fixa do PDF do SOL antes dos apontamentos
RODAPE_CIA = re.compile(r"^\s*CBMRS \d\d/\d\d/\d{4} [\d:]+\s+Pagina \d+ de \d+\s*$")


def secao_cia(arq, marcos):
    """Última CIA para o fim do pre-analise.txt. Só o texto: comparar (passo 11) é do analista e do Claude."""
    tem_cia = any(a.get("resultado") == "CIA" for a in marcos.get("analises") or [])
    if not os.path.exists(arq):
        return "\nÚLTIMA CIA: anterior ainda não baixada (sol_caixa.py).\n" if tem_cia else ""
    with open(arq, encoding="utf-8", errors="replace") as fh:
        texto = fh.read()
    m = re.search(INICIO_CIA + r"[^:]*:", texto)  # a frase quebra linha: vai até o "aplicáveis:"
    i = m.end() if m else -1
    if i >= 0:  # corta cabeçalho, identificação, ocupações e laudo (já estão no JSON do SOL)
        texto = texto[i:]
    linhas = [l.rstrip() for l in texto.replace("\f", "\n").splitlines() if not RODAPE_CIA.match(l)]
    texto = re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()
    return "\n\nÚLTIMA CIA (texto do PDF do SOL, cia-ultima.txt%s):\n%s\n" % (
        "" if i >= 0 else "; texto inteiro, início dos apontamentos não achado", texto)


def _br(v, casas=2):
    try:
        return ("{:,.%df}" % casas).format(float(v)).replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "—"


def cadastro(api):
    """O cadastro do SOL em poucas linhas (17/10/2026): o que o Claude procurava no JSON com Grep a cada
    processo (o JSON vem numa linha só e o Grep devolve "[Omitted long matching line]"). Só o que o RT
    declarou; não confere nada."""
    import datetime
    c = api.get("caracteristica") or {}
    L = ["CADASTRO DO SOL (o que o RT declarou; %s):" % (api.get("numero") or "")]
    L.append("Área construída %s m² · protegida %s m² · subsolo %s m² · pavimentos: %s acima, %s abaixo do solo"
             % (_br(c.get("areaConstruida")), _br(c.get("areaProtegida")), _br(c.get("areaSubsolo")),
                c.get("pavimAcimaSolo"), c.get("pavimAbaixoSolo")))
    L.append("Altura descendente %s m · ascendente %s m · população total %s · pavimento de maior população %s (área %s m²)"
             % (_br(c.get("alturaDescendente")), _br(c.get("alturaAscendente")), c.get("populacaoTotal"),
                c.get("populacaoPavimMaior"), _br(c.get("areaMaiorPopulacao"))))
    L.append("Situação: %s%s · característica construtiva %s · depósito descoberto: %s"
             % ((c.get("edificacao") or "?").replace("_", " ").lower(),
                "" if c.get("regularizada") is None else " regularizada" if c.get("regularizada") else " não regularizada",
                c.get("caracteristicaConstrutiva"), "sim" if _sim(c.get("depositoDescoberto")) else "não"))
    L.append("Ocupações (a área de cada uma não está no cadastro: é da planta):")
    for o in c.get("ocupacoes") or []:
        cn = o.get("cnae") or {}
        L.append("  %s %s — %s (CNAE %s) · carga %s MJ/m² · risco %s%s"
                 % ((o.get("ocupacao") or "?").lower(), cn.get("divisao"), _espaco(cn.get("descricao") or ""), cn.get("cnae"),
                    o.get("cargaIncendio"), (o.get("grauRisco") or "?").lower(),
                    " · marcada como definidora pelo RT" if o.get("determinaSeguranca") else ""))
    riscos = api.get("especsRiscos") or []
    if riscos:
        L.append("Riscos específicos: " + "; ".join(
            ((r.get("risco") or {}).get("descricao") or "?") + (" (%s)" % r["outros"] if r.get("outros") else "")
            for r in riscos))
    ativos = [e for e in api.get("elemGraficos") or [] if e.get("situacao") == "ATIVO"]
    if ativos:
        def dia(ms):
            return datetime.datetime.fromtimestamp(ms / 1000).strftime("%d/%m/%Y") if ms else "?"
        L.append("Elementos gráficos ativos (desta análise): " + "; ".join(
            "%s %s (incluído %s)" % ((e.get("tipo") or "").replace("_", " ").lower(), e.get("descricao"), dia(e.get("dthInclusao")))
            for e in ativos))
    return "\n".join(L) + "\n"


def _dia(ms):
    import datetime
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%d/%m/%Y") if ms else "?"


def _ficha_comparar(api):
    """O que interessa comparar entre duas versões do cadastro."""
    c = api.get("caracteristica") or {}
    med = {((m.get("tipo") or {}).get("nome") or "?"): ((m.get("norma") or {}).get("nome") or "—")
           for m in (api.get("especSeguranca") or {}).get("medidas") or []}
    # 20/12/2026 (lição 15): a medida pode seguir na lista com a marcação trocada; o diff só pelo nome não via
    marca = {((m.get("tipo") or {}).get("nome") or "?"): "compartimentação %s, inviabilidade %s" % (
        # lição 136 (29/12/2026): falso no subcampo não prova que a medida foi marcada "Não"
        "Sim" if m.get("compartimentacao") else "Não" + (" no subcampo do SOL (conferir na tela)" if "ompartimenta" in ((m.get("tipo") or {}).get("nome") or "") else ""),
        m.get("inviabilidade") or "—")
        for m in (api.get("especSeguranca") or {}).get("medidas") or []}
    def risco(r):  # 29/11/2026: "dados em branco" do campo 5 era exigência que o diff não via (A00049826AA001)
        dados = ["%s %s" % (k, r[k]) for k in ("classe", "volume", "capacidade", "outros") if r.get(k) not in (None, "")]
        return ((r.get("risco") or {}).get("descricao") or "?") + (" (%s)" % ", ".join(dados) if dados else " (sem dados)")
    return {
        "Área construída (m²)": c.get("areaConstruida"), "Área a proteger (m²)": c.get("areaProtegida"),
        "Altura descendente (m)": c.get("alturaDescendente"),
        "Altura ascendente (m)": c.get("alturaAscendente"), "População total": c.get("populacaoTotal"),
        "Pavimento de maior população": c.get("populacaoPavimMaior"),
        "Área do pavimento de maior população (m²)": c.get("areaMaiorPopulacao"),
        "Pavimentos acima/abaixo": "%s/%s" % (c.get("pavimAcimaSolo"), c.get("pavimAbaixoSolo")),
        "Característica construtiva": c.get("caracteristicaConstrutiva"),
        "Situação da edificação": c.get("edificacao"),  # 30/11/2026: exigência "Tipo de Edificação" (existente/a construir)
        "Ocupações": "; ".join(sorted("%s %s%s" % ((o.get("ocupacao") or "").lower(), (o.get("cnae") or {}).get("divisao"),
                                                   " (carga %s)" % o["cargaIncendio"] if o.get("cargaIncendio") is not None else "")
                                      for o in c.get("ocupacoes") or [])),
        "Definidora marcada pelo RT": ", ".join(sorted((o.get("cnae") or {}).get("divisao") or "?" for o in c.get("ocupacoes") or []
                                                       if o.get("determinaSeguranca"))),
        "Riscos específicos": "; ".join(sorted(risco(r) for r in api.get("especsRiscos") or [])),
        "_medidas": med,
        "_marcas": marca,
    }


def _chave(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", s).split())


def notificados_cia(cia_txt):
    """{título do elemento gráfico (como a CIA escreve): texto notificado}, da seção "Elementos Gráficos" do PDF da CIA.
    No PDF o título vem na margem e o texto recuado; a seção acaba no próximo título de seção ou no fecho."""
    out, atual, dentro = {}, None, False
    for linha in (cia_txt or "").splitlines():
        t = linha.strip()
        if not t or RODAPE_CIA.match(linha) or re.match(r"^CBMRS \d\d/\d\d/\d{4}", t):  # rodapé de página do PDF
            continue
        recuo = len(linha) - len(linha.lstrip())
        if re.match(r"^Elementos Gr[aá]ficos$", t, re.I):
            dentro = True
            continue
        if not dentro:
            continue
        if recuo < 4 and (re.match(r"^(Demais inconformidades|Medidas de Seguran|Riscos Espec|Caracter|Envolvidos|Localiza)", t, re.I)
                          or t.startswith("O ")):
            break
        # o fecho vem recuado no PDF ("        O   PPCI deverá ser encaminhado..."): sem isto, o prazo, a cidade e a
        # autenticação viravam "notificado na CIA, sem elemento com esse nome" (06/12/2026)
        if re.match(r"^O\s+PPCI\s+dever[aá]\b|^Autentica[cç][aã]o Digital$", t, re.I):
            break
        if recuo < 4:
            atual = t
            out.setdefault(atual, [])
        elif atual and not re.match(r"^\d+\.\s*Outros$", t):
            out[atual].append(t)
    return {k: " ".join(v) for k, v in out.items()}


def plantas(api, marcos=None, cia_txt=""):
    """Elementos gráficos desta análise × anteriores, estruturado (2.6.4; o pre-analise.txt e o memorial_sol.py usam):
    [{estado, tipo, descricao, arquivo, incluido, inativado, notificado}]. estado:
      novo                  incluído depois da última CIA
      mantido               já estava antes da última CIA
      mantido-notificado    já estava, foi notificado na última CIA e NÃO foi trocado (o SOL zera a notificação do
                            elemento ativo; o que foi notificado sai do texto da CIA, cia-ultima.txt)
      substituido           inativado pelo RT (o SOL guarda o que foi notificado nele)
    Título da CIA que não casa com nenhum elemento vem com estado "notificado-sem-par"."""
    import datetime
    els = api.get("elemGraficos") or []
    ativos = [e for e in els if e.get("situacao") == "ATIVO"]
    inativos = sorted([e for e in els if e.get("situacao") != "ATIVO"], key=lambda e: e.get("dthExclusao") or 0)
    cias = [a for a in (marcos or {}).get("analises") or [] if a.get("resultado") == "CIA" and a.get("data")]
    if cias:  # data da última CIA (Marcos) → ms; sem Marcos, a última exclusão (heurística da 2.3.23)
        corte = datetime.datetime.fromisoformat(max(a["data"] for a in cias)).timestamp() * 1000
    else:
        corte = max([e.get("dthExclusao") or 0 for e in inativos] or [0]) - 86400000
    notif = notificados_cia(cia_txt)
    por_chave = {_chave(k): k for k in notif}
    usados = set()
    out = []

    def linha(e, estado, nota=""):
        return {"estado": estado, "tipo": (e.get("tipo") or "").replace("_", " ").lower(), "descricao": " ".join(str(e.get("descricao") or "").split()),
                "arquivo": (e.get("arquivo") or {}).get("nomeArquivo") or "", "incluido": _dia(e.get("dthInclusao")),
                "inativado": _dia(e.get("dthExclusao")) if e.get("dthExclusao") else "", "notificado": nota}
    for e in ativos:
        k = _chave(e.get("descricao"))
        antigo = corte > 0 and (e.get("dthInclusao") or 0) < corte
        if antigo and k in por_chave:
            usados.add(k)
            out.append(linha(e, "mantido-notificado", notif[por_chave[k]]))
        else:
            out.append(linha(e, "mantido" if antigo else "novo"))
    for e in inativos:
        just = " | ".join(" ".join((j.get("justificativa") or "").split())
                          for j in (e.get("justificativas") or []) + ((e.get("resultado") or {}).get("justificativas") or []))
        usados.add(_chave(e.get("descricao")))
        out.append(linha(e, "substituido", just))
    for k, titulo in por_chave.items():
        if k not in usados:
            out.append({"estado": "notificado-sem-par", "tipo": "", "descricao": titulo, "arquivo": "", "incluido": "",
                        "inativado": "", "notificado": notif[titulo]})
    return out


ESTADO_PLANTA = {"novo": "NOVO", "mantido": "mantido", "mantido-notificado": "NÃO TROCADO (notificado na última CIA)",
                 "substituido": "substituído", "notificado-sem-par": "notificado na CIA, sem elemento com esse nome"}


def mudancas(anterior, api):
    """O que mudou no cadastro e no campo 4 entre duas versões do JSON do licenciamento (lista de linhas)."""
    a, b = _ficha_comparar(anterior), _ficha_comparar(api)
    mud = ["%s: %s → %s" % (k, a[k], b[k]) for k in b if not k.startswith("_") and a.get(k) != b[k]]
    ma, mb = a["_medidas"], b["_medidas"]
    mud += ["campo 4, entrou: %s (%s)" % (m, mb[m]) for m in sorted(set(mb) - set(ma))]
    mud += ["campo 4, saiu: %s (era %s) — conferir se a definidora mudou antes de notificar a ausência" % (m, ma[m])
            for m in sorted(set(ma) - set(mb))]
    mud += ["campo 4, norma de %s: %s → %s" % (m, ma[m], mb[m]) for m in sorted(set(ma) & set(mb)) if ma[m] != mb[m]]
    ka, kb = a.get("_marcas") or {}, b.get("_marcas") or {}
    mud += ["campo 4, %s: %s → %s" % (m, ka[m], kb[m]) for m in sorted(set(ka) & set(kb)) if ka[m] != kb[m]]
    return mud


RETRATOS = os.path.join(os.environ.get("SSEG_BASE_SOL") or os.path.expanduser("~/sseg-base-sol"), "retratos")


def retrato_da_ultima_cia(pasta):
    """[licenciamento.json] do retrato da base do SOL na CIA mais nova da pasta (cia-<id>.txt), ou []. 30/11/2026: o
    A00048726AA001 não tinha anterior-api e o quadro azul ficou sem o que mudou no cadastro, com o retrato no servidor."""
    ids = sorted(int(m.group(1)) for f in glob.glob(os.path.join(pasta, "cia-*.txt"))
                 for m in [re.search(r"cia-(\d+)\.txt$", f)] if m)
    lic = [m.group(1) for f in glob.glob(os.path.join(pasta, "api-*.json"))
           for m in [re.search(r"api-(\d+)\.json$", os.path.basename(f))] if m and not os.path.basename(f).startswith("anterior")]
    arq = os.path.join(RETRATOS, lic[0], str(ids[-1]), "licenciamento.json") if ids and lic else ""
    return [arq] if arq and os.path.exists(arq) else []


def anterior_de(pasta, n):
    """JSON do licenciamento da análise anterior: licenciamento <N-1>.json (congelado por análise, 2.6.4) ou o
    anterior-api-<ID>.json que o sol_caixa.py guarda quando o processo volta à caixa; sem eles, no servidor, o retrato
    da base do SOL tirado na última CIA (~/sseg-base-sol/retratos/<ID>/<CIA>/licenciamento.json, sol_base.retratar)."""
    for arq in ([os.path.join(pasta, "licenciamento %d.json" % (n - 1))] if n and n > 1 else []) + \
            sorted(glob.glob(os.path.join(pasta, "anterior-api-*.json")), key=os.path.getmtime, reverse=True) + \
            retrato_da_ultima_cia(pasta):
        try:
            with open(arq, encoding="utf-8") as fh:
                d = json.load(fh)
            return d.get("licenciamento") if d.get("licenciamento") and not d.get("numero") else d
        except (OSError, ValueError):
            continue
    return None


def secao_reanalise(api, anterior, marcos, cia_txt=""):
    """Reanálise (2.3.23, pedido do Átila): o escopo é a última CIA mais o que mudou. Mostra as plantas trocadas
    (o SOL guarda as inativadas, com o que foi notificado nelas) e, se o servidor guardou o JSON da análise
    anterior (anterior-api-<ID>.json), o que mudou no cadastro e no campo 4."""
    n = marcos.get("analise") or 0
    L = ["REANÁLISE (%sª análise): o escopo é a última CIA e o que mudou. As conferências do processo inteiro, mais "
         "abaixo, são para observação: achado fora dos itens da CIA vai em \"Observações\", sem virar exigência sozinho." % n,
         "", "== Plantas e documentos desta análise × anteriores (elementos gráficos do SOL) =="]
    for p in plantas(api, marcos, cia_txt):
        marca = "!! " if p["estado"] in ("mantido-notificado", "notificado-sem-par") else "  "
        quando = (" (inativado %s)" % p["inativado"]) if p["inativado"] else (" (incluído %s)" % p["incluido"]) if p["incluido"] else ""
        L.append("%s%s %s: %s%s%s" % (marca, ESTADO_PLANTA[p["estado"]], p["tipo"], p["descricao"], quando,
                                      (" — notificado: " + p["notificado"][:200]) if p["notificado"] else ""))
    L += ["", "== O que mudou no cadastro e no campo 4 =="]
    if not anterior:
        L.append("  Sem o cadastro da análise anterior guardado (o servidor guarda a partir de 17/10/2026, quando o processo "
                 "volta à caixa): comparar pelos itens da CIA.")
    else:
        L += ["  " + m for m in mudancas(anterior, api)] or \
            ["  Nada mudou no cadastro nem no campo 4 desde a análise anterior: a correção, se houve, está nas plantas."]
    return "\n".join(L) + "\n\n"


def aviso_g3(api):
    """Posto (G-3): desconto da cobertura das bombas na área a ser protegida (pedido do Átila, 20/12/2026, a partir do
    A00049026AA001). Conferido no PDF: LC 14.376/2013, art. 31, IV; RT 01/2024, 3.7, 3.7.1, 3.7.1.3 e 3.7.2."""
    c = (api or {}).get("caracteristica") or {}
    if not any(((o.get("cnae") or {}).get("divisao") or "").upper() == "G-3" for o in c.get("ocupacoes") or []):
        return ""
    ac, ap = c.get("areaConstruida"), c.get("areaProtegida")
    situ = ("área construída %s m², área a proteger %s m²%s" % (ac, ap, " (iguais: o desconto não foi declarado)"
            if ac is not None and ac == ap else ""))
    return ("== G-3 (posto): cobertura das bombas fora da área a ser protegida ==\n"
            "%s.\n"
            "- LC 14.376/2013, art. 31, IV (coberturas de bombas não computadas): não entram na área a ser protegida as "
            "\"coberturas de bombas de combustível (...), desde que não sejam utilizadas para outros fins e sejam abertas "
            "lateralmente\". O desconto é obrigatório (\"não serão computados\"); conferir na planta as duas condições.\n"
            "- RT 01/2024, 3.7 e 3.7.1 (área protegida = construída menos o art. 31): a área descontada escolhe a tabela "
            "inteira (Tabela 5 até 750 m² e 12 m; acima, Tabela 6G.2), não só alarme e hidrante. A restrição \"só sistemas "
            "hidráulicos e alarme\" é do inciso VI (piscinas, banheiros), item 3.7.1.1.\n"
            "- Na Tabela 5 (coluna A, D, E e G): saídas, iluminação, sinalização, extintores e brigada; hidrantes pela nota 8, "
            "\"podendo ser substituído por extintores de incêndio sobre rodas\" (faculdade do RT); sem alarme, controle de "
            "materiais, segurança estrutural e acesso de viatura.\n"
            "- RT 01/2024, 3.7.1.3 (áreas descontadas seguem protegidas): a pista continua protegida. 3.7.2: tipo de "
            "processo e taxa pela área total construída.\n"
            "- Combinado em 20/12/2026: se o desconto levar a área para até 750 m² e não estiver declarado, notificar a "
            "correção da área a ser protegida com nota em planta (modelo do banco: art. 31 + item 3.7.1), em vez de exigir "
            "hidrante e alarme pela Tabela 6G.2.\n\n" % situ)


def secao_notas(pasta):
    """Painel "Notas da análise técnica" do SOL (notas.json, baixado pelo sol_caixa.py; pedido do Átila, 19/11/2026):
    recado da chefia ou de outro analista fica lá e não aparece na caixa. Nota de outra pessoa vira "!!"; a do
    próprio analista do processo (distribuicao.json), linha comum. Sem o arquivo: nada."""
    try:
        with open(os.path.join(pasta, "notas.json"), encoding="utf-8") as fh:
            notas = json.load(fh)
    except (OSError, ValueError):
        return ""
    if not isinstance(notas, list) or not notas:
        return "NOTAS DA ANÁLISE TÉCNICA (SOL): nenhuma.\n\n"
    try:
        with open(os.path.join(pasta, "distribuicao.json"), encoding="utf-8") as fh:
            dist = json.load(fh)
    except (OSError, ValueError):
        dist = {}
    proprio = (dist.get("analista_planilha") or "").split()
    proprio = proprio[-1].lower() if proprio else ""
    L = ["NOTAS DA ANÁLISE TÉCNICA (SOL), painel de notas do processo:"]
    for n in sorted(notas, key=lambda n: n.get("dthAlteracao") or 0):
        quem = (n.get("nomeUsuarioSoe") or "?").strip()
        quando = time.strftime("%d/%m/%Y", time.localtime((n.get("dthAlteracao") or 0) / 1000)) if n.get("dthAlteracao") else "?"
        texto = " ".join(str(n.get("texto") or "").split())
        de_outro = not proprio or proprio not in quem.lower()
        L.append("%s %s (%s, %s): %s" % ("!! NOTA de" if de_outro else "   nota sua,", quem, n.get("tela") or "", quando, texto))
    if any(l.startswith("!!") for l in L):
        L.append("   Nota de outra pessoa (chefia ou outro analista): ler antes de analisar.")
    return "\n".join(L) + "\n\n"


_ATUALIZACAO = re.compile(r"ATUALIZA[ÇC][ÃA]O\s+D[EO]\s+PPCI|PPCI\s+ANTERIOR", re.I)


def atualizacao_ppci(pasta):
    """(04/12/2026) Trecho das plantas ou do memorial em que o processo se declara ATUALIZAÇÃO de PPCI
    (IN 058/2025, Art. 3º). Nesses processos o § 1º manda observar a norma da época da aprovação, e o
    alerta de "Adequar norma utilizada" do check vira pergunta. O SOL não tem campo para isso: o sinal só
    existe no texto que o RT escreveu (caso do PPCI 11.330/1 do Sisbom, 03/12/2026). "" = não se declara."""
    import shutil
    textos = []
    mem = sorted(glob.glob(os.path.join(pasta, "memorial*.txt")))
    for arq in mem:
        try:
            with open(arq, encoding="utf-8", errors="replace") as fh:
                textos.append(fh.read())
        except OSError:
            pass
    if shutil.which("pdftotext"):
        for pdf in sorted(glob.glob(os.path.join(pasta, "plantas", "*.pdf"))):
            try:
                r = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, timeout=60)
                textos.append(r.stdout.decode("utf-8", "replace"))
            except (OSError, subprocess.SubprocessError):
                pass
    for t in textos:
        m = _ATUALIZACAO.search(t)
        if m:
            trecho = t[max(0, m.start() - 40):m.end() + 80]
            n = re.search(r"PPCI\s+ANTERIOR[^\n]{0,40}", t, re.I)
            if n:
                trecho = n.group(0)
            return " ".join(trecho.split())[:160]
    return ""


# (23/12/2026, ok do Átila) As lições de planta só rodam com as pranchas na pasta, e a pré-análise saía antes de elas
# baixarem. A última linha do pre-analise.txt guarda com o que ela foi feita; faltando prancha ou lição, refaz.
FEITA_COM = re.compile(r"^\[feita com: lições até (\d+); pranchas: ([^\]]*)\]$", re.M)


def licoes_ate():
    """Nº da última lição que este clone tem. É número, e não hash: o PC atrasado não desfaz a pré-análise do servidor."""
    n = 0
    for f in glob.glob(os.path.join(AQUI, "licoes_*.py")) + [os.path.join(AQUI, "quadro_isolamento.py")]:
        try:
            with open(f, encoding="utf-8") as fh:
                t = fh.read()
        except OSError:
            continue
        for a, b in re.findall(r"\bli(?:ção|ções) (\d{1,3})\b(?: a (\d{1,3})\b)?", t):
            n = max(n, int(b or a))
    return n


def pranchas(pasta):
    """Ids no SOL das pranchas baixadas em <pasta>/plantas/ (sem id no nome: o nome do arquivo)."""
    out = set()
    for f in glob.glob(os.path.join(glob.escape(os.path.join(pasta, "plantas")), "*.pdf")):
        n = os.path.basename(f)
        m = re.search(r"\((\d{4,})\)\.pdf$|^(?:depois|antes)-(\d+)-", n, re.I)
        out.add((m.group(1) or m.group(2)) if m else re.sub(r"[\],;]", " ", n).strip())
    return out


def feita_com(pasta):
    return "[feita com: lições até %d; pranchas: %s]" % (licoes_ate(), ", ".join(sorted(pranchas(pasta))) or "nenhuma")


def refazer(pasta):
    """Motivo para refazer a pré-análise que já existe, ou "". Nunca troca uma feita com pranchas que esta pasta não
    tem (a do servidor, no PC que ainda não baixou): perderia as conferências de planta."""
    try:
        with open(os.path.join(pasta, "pre-analise.txt"), encoding="utf-8") as fh:
            m = FEITA_COM.findall(fh.read())
    except OSError:
        return ""
    licao, antes = (int(m[-1][0]), {x.strip() for x in m[-1][1].split(",")} - {"", "nenhuma"}) if m else (0, set())
    agora = pranchas(pasta)
    if antes - agora:
        return ""
    if agora - antes:
        return "chegaram pranchas depois da pré-análise"
    return "há lição nova desde a pré-análise" if licoes_ate() > licao else ""


def pre_analisar(codigo, forcar=False):
    """(situação, texto curto). Grava pre-analise.json e pre-analise.txt na pasta do processo."""
    pasta = os.path.join(PROCESSOS, codigo)
    apis = sorted(glob.glob(os.path.join(pasta, "api-*.json")), key=os.path.getmtime)
    da_base = not apis
    if da_base:  # (28/10/2026) antes da caixa: o licenciamento que a base do servidor coletou (sol_base.py)
        apis = sorted(glob.glob(os.path.join(pasta, "base-api-*.json")), key=os.path.getmtime)
    if not apis:
        return "sem-json", "sem api-<ID>.json na pasta (o sol_caixa.py ainda não baixou)"
    api_arq = apis[-1]
    saida_json = os.path.join(pasta, "pre-analise.json")
    saida_txt = os.path.join(pasta, "pre-analise.txt")
    resumo_arq = os.path.join(pasta, "marcos-resumo.json")
    cia_arq = os.path.join(pasta, "cia-ultima.txt")  # o sol_caixa.py baixa: refaz quando chega CIA nova
    anteriores = glob.glob(os.path.join(pasta, "anterior-api-*.json"))  # JSON da análise anterior (2.3.23)
    docs_dir = os.path.join(pasta, "documentos")  # documentos dos envolvidos (documentos.py): refaz quando chegam
    notas_arq = os.path.join(pasta, "notas.json")  # notas da análise técnica do SOL: refaz quando chegam
    base = max([os.path.getmtime(a) for a in [api_arq, resumo_arq, cia_arq, docs_dir, notas_arq] + anteriores if os.path.exists(a)])
    if not forcar and os.path.exists(saida_txt) and os.path.getmtime(saida_txt) >= base and not refazer(pasta):
        return "em-dia", "já feita"
    with open(api_arq, encoding="utf-8") as fh:
        api = json.load(fh)
    p = converter(api)
    marcos = {}
    if os.path.exists(resumo_arq):  # Marcos (2.3.13): protocolo e nº da análise saem dos marcos do SOL
        try:
            with open(resumo_arq, encoding="utf-8") as fh:
                marcos = json.load(fh)
        except (OSError, ValueError):
            pass
    if marcos.get("protocolo"):
        p["data_protocolo"] = marcos["protocolo"]
    if marcos.get("analise"):
        p["analise"] = marcos["analise"]
    atu = atualizacao_ppci(pasta)
    if atu:
        p["atualizacao_ppci"] = atu
    with open(saida_json, "w", encoding="utf-8") as fh:
        json.dump(p, fh, ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, SSEG, "check", "--json", saida_json], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    if marcos.get("protocolo"):
        import marcos as mc
        linha_marcos = "MARCOS DO SOL (marcos.py):\n" + mc.texto(marcos) + "\n"
    else:
        linha_marcos = "Data de protocolo da 1ª análise: sem os Marcos na pasta — conferir na aba Marcos.\n"
    cab = ("PRÉ-ANÁLISE DOCUMENTAL (script, sem Claude) · %s · de %s\n%s%s"
           "Definidora abaixo = a que o RT marcou no SOL (determinaSeguranca), não a que vale.\n\n"
           % (codigo, os.path.basename(api_arq), linha_marcos,
              "Feita com o JSON da base do servidor, antes de o processo chegar à caixa: quando chegar, o sol_caixa.py "
              "baixa o licenciamento de novo e esta pré-análise é refeita.\n" if da_base else ""))
    cab += secao_notas(pasta)
    cab += aviso_g3(api)
    if (marcos.get("analise") or 0) >= 2:  # reanálise: o que mudou e as plantas trocadas vêm antes de tudo
        try:
            with open(cia_arq, encoding="utf-8") as fh:
                cia_txt = fh.read()
        except OSError:
            cia_txt = ""
        anterior = anterior_de(pasta, marcos["analise"])
        cab += secao_reanalise(api, anterior, marcos, cia_txt)
        try:  # (20/12/2026) lições aprovadas pelo Átila: conferências de texto da planta e roteiro da reanálise
            import licoes_reanalise
            try:
                with open(os.path.join(pasta, "marcos.json"), encoding="utf-8") as fh:
                    marcos_lista = json.load(fh)
            except (OSError, ValueError):
                marcos_lista = []
            cab += licoes_reanalise.secao(pasta, api, marcos_lista, cia_txt, bool(anterior), anterior)
        except Exception as e:  # noqa: BLE001 — a pré-análise sai mesmo sem esta seção
            cab += "Conferências da reanálise: não consegui rodar (%s).\n\n" % e
        try:  # assinatura digital dentro do PDF de cada documento de envolvido (pdfsig, sem IA)
            import documentos
            cab += documentos.secao(pasta, api, cia_txt)
        except Exception as e:  # noqa: BLE001 — a pré-análise sai mesmo sem esta seção
            cab += "Documentos dos envolvidos: não consegui ler (%s).\n\n" % e
    else:
        cab += ("1ª ANÁLISE: conferência completa do processo (definidora, tabela, normas do campo 4, travas e "
                "o que só a planta responde).\n\n")
    try:  # (23/12/2026) lição 68: edificações isoladas, lista vermelha da implantação × tabela × campo 4 (1ª análise e reanálise)
        import quadro_isolamento
        cab += quadro_isolamento.secao(pasta, api, p.get("situacao_existencia"))
    except Exception as e:  # noqa: BLE001 — a pré-análise sai mesmo sem esta seção
        cab += "Edificações isoladas (lição 68): não consegui montar o quadro (%s).\n\n" % e
    with open(saida_txt, "w", encoding="utf-8") as fh:
        fh.write(cab + cadastro(api) + "\n" + r.stdout + (("\n[erro do check]\n" + r.stderr) if r.returncode else "") + secao_cia(cia_arq, marcos).rstrip("\n")
                 + "\n\n" + feita_com(pasta) + "\n")
    marcas = sum(1 for l in r.stdout.splitlines() if l.startswith(("!!", "??", "XX")))
    return ("feita" if not r.returncode else "erro"), "%d ponto(s) marcados" % marcas


def da_caixa():
    try:
        with open(os.path.join(PROCESSOS, ".caixa", "caixa.json"), encoding="utf-8") as fh:
            return [i["codigo"] for i in json.load(fh)["itens"] if i.get("codigo")]
    except (OSError, ValueError, KeyError):
        return []


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("codigos", nargs="*", help="processos (padrão: os da caixa)")
    ap.add_argument("--forcar", action="store_true", help="refaz mesmo se pre-analise.txt estiver em dia")
    ap.add_argument("--pasta", help="pasta dos processos (padrão: sseg/processos do clone); o SSEG.exe passa a dele")
    a = ap.parse_args()
    if a.pasta:
        PROCESSOS = os.path.abspath(a.pasta)
    cods = a.codigos or da_caixa()
    if not cods:
        print("Nenhum processo: caixa vazia ou ainda não lida (sol_caixa.py).")
    for c in cods:
        sit, txt = pre_analisar(c, a.forcar)
        print("%-16s %-9s %s" % (c, sit, txt))
