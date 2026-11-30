"""Despachos e linha do tempo entre análises (pedido do Átila, 29/11/2026: "em alguns casos temos que saber coisas do
histórico, despachos de inviabilidade, recursos... e de preferência já ver o que mudou de uma análise para a outra").

  - baixar(pasta, pdf): traz o PDF do despacho de cada recurso (marcos-resumo recursos[].pdf) e de cada análise de
    inviabilidade (inviabilidade[].arquivo) e grava só o texto útil em despacho-<id>.txt: da seção de razões / laudo /
    despacho em diante, sem a identificação (CPF/CNPJ, e-mail, telefone, endereço, saudação com nome).
  - eventos(pasta): recursos, inviabilidades e consultas técnicas (FACT) do processo, com data, decisão e o texto.
  - linha_do_tempo(pasta): o que aconteceu desde a última CIA e o que de antes ainda vale (laudo deferido, recurso
    decidido, CT), em linhas para a pré-análise e para a reanálise.
  - relacionados(exigencia, eventos): os eventos que falam da mesma medida que a exigência (fato da reanálise).

Uso no servidor: python3 sseg/scripts/despachos.py [código ...]   (sem código: todas as pastas com recurso/inviabilidade)
"""
import glob
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
PROCESSOS = os.path.join(os.path.dirname(AQUI), "processos")

# onde começa o texto que interessa, por tipo de documento (o que vem antes é identificação dos envolvidos)
INICIO = re.compile(r"(\d\s*[–-]\s*Raz[õo]es do recurso|\d\s*[–-]\s*Despacho|Laudo de inviabilidade t[ée]cnica|"
                    r"\d\s*[–-]\s*Objeto do requerimento|apresentou as seguintes inconformidades|Foi autorizad)", re.I)
# seções de identificação e anexos que podem aparecer no meio (recurso: 3 – Documentos, 4 – Revisão dos envolvidos)
SECAO_FORA = re.compile(r"^\s*\d\s*[–-]\s*(Identifica|Documentos Anexados|Revis[ãa]o e aprova|Pagamentos)", re.I)
SECAO = re.compile(r"^\s*\d\s*[–-]\s*\S")
LIXO = re.compile(r"(\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|@|\(\d{2}\)\s*\d|telefone|endere[çc]o|"
                  r"^\s*(ESTADO DO RIO GRANDE|SECRETARIA DA SEGURAN|CORPO DE BOMBEIROS MILITAR DO RIO)|P[áa]gina \d+ de \d+|"
                  r"Autentica[çc][ãa]o|Este documento pode ser validado|secweb\.procergs|n[úu]mero da assinatura|"
                  r"^\s*(Sr|Sra|Srs)\.?\s+\w+.*,\s*$|^\s*Estimad[oa]|^\s*Prezad[oa]|^\s*Atenciosamente|^\s*Certo de sua compreens|"
                  r"Corpo de Bombeiros Militar,? RS\b|^\s*CBMRS\s*-|,\s*RS,\s*\d{1,2} de \w+ de \d{4}|"
                  r"An[áa]lise da Consulta T[ée]cnica - FACT|^\s*Informa[çc][õo]es do processo|^\s*Batalh[ãa]o:)", re.I)
# nome próprio depois de tratamento ou título (Sr. Fulano de Tal, Eng. Fulano) vira [nome]: o texto fica no servidor e
# pode chegar ao palpite e à tela, onde nome de RT/proprietário não entra
NOME = re.compile(r"\b(Sr|Sra|Srs|Eng|Engª|Engenheir[oa]|Arq|Arquitet[oa]|Dr|Dra|Tc|Téc)\.?\s+"
                  r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ú]+(?:\s+(?:d[aeo]s?\s+|e\s+)?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ú]+)*")


def sem_acento(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def _ler(arq, padrao=None):
    try:
        with open(arq, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return padrao


def limpar(txt):
    """Só o texto da decisão: do primeiro marcador útil em diante, sem seção de identificação/anexos e sem linha com
    dado pessoal, cabeçalho, rodapé ou saudação."""
    linhas = txt.splitlines()
    ini = next((i for i, l in enumerate(linhas) if INICIO.search(l)), 0)
    out, fora = [], False
    for l in linhas[ini:]:
        if SECAO.match(l):
            fora = bool(SECAO_FORA.match(l))
        if fora or LIXO.search(l) or not l.strip():
            continue
        l = NOME.sub(lambda m: m.group(1) + ". [nome]", " ".join(l.split()))
        out.append(NOME_SOLTO.sub(_solto, l))
    return "\n".join(out).strip()


# nome sem título ("do Assessor de Projetos, Fulano Beltrano Sicrano"): 2+ palavras capitalizadas seguidas, nenhuma delas
# termo do assunto/da norma. Mascara a mais de propósito: perder um termo é barato, vazar nome não.
NOME_SOLTO = re.compile(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-zà-ÿ]{2,}(?:\s+(?:d[aeo]s?\s+|e\s+)?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-zà-ÿ]{2,})+")
TERMOS = set(sem_acento("""resolucao resolucoes tecnica tecnicas tecnico decreto estadual lei complementar corpo bombeiros militar
equipe google meet planta plantas baixa baixas implantacao pavilhao pavilhoes consulta norma normas instrucao normativa
laudo laudos medida medidas saida saidas emergencia isolamento risco riscos hidrantes mangotinhos outros plano prevencao
protecao contra incendio responsavel responsaveis assessor projetos rio grande sul fundamentacao legal razoes recurso
analise despacho concluido conforme tabela anexo parte estado secretaria seguranca publica escada escadas edificacao
comando subestacao inviabilidade compensatoria compensatorias regularizacao sinalizacao iluminacao alarme deteccao
extintores brigada acesso viatura viaturas compartimentacao controle materiais acabamento revestimento chuveiros
automaticos sprinklers glp central gas cbmrs ppci cia fact rt ru sd sgt cap ten maj cel soldado sargento capitao tenente
major coronel batalhao bbm comandante chefe secao setor ata reuniao objeto pontos discutidos conclusao encaminhamento
abnt nbr cbpmesp instrucoes notas nota ocupacao ocupacoes divisao grupo carga incendio populacao area areas pavimento
pavimentos subsolo terreo cobertura fachada fachadas corte cortes elemento elementos grafico graficos memorial
descritivo certificado aprovacao licenciamento vistoria fiscalizacao prefeitura municipal municipio""").split())


def _solto(m):
    palavras = re.findall(r"[^\W\d_]+", m.group(0))
    if any(sem_acento(p) in TERMOS for p in palavras if len(p) > 2):
        return m.group(0)
    return "[nome]"


def _texto_pdf(dados):
    with tempfile.TemporaryDirectory() as d:
        pdf = os.path.join(d, "a.pdf")
        with open(pdf, "wb") as fh:
            fh.write(dados)
        r = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace")


def pendentes(pasta):
    """[(id do arquivo, tipo, data, resultado)] dos despachos que faltam na pasta."""
    m = _ler(os.path.join(pasta, "marcos-resumo.json"), {}) or {}
    out = [(x.get("pdf"), "recurso", x.get("data"), x.get("resultado")) for x in m.get("recursos") or []]
    out += [(x.get("arquivo"), "inviabilidade", x.get("data"), x.get("resultado")) for x in m.get("inviabilidade") or []]
    return [o for o in out if o[0] and not os.path.exists(os.path.join(pasta, "despacho-%s.txt" % o[0]))]


def baixar(pasta, pdf):
    """Grava despacho-<id>.txt (cabeçalho JSON na 1ª linha + texto limpo) para cada despacho que falta. pdf(id) devolve
    os bytes (sol_base.Sessao().pdf no servidor). Devolve (baixados, falhas)."""
    feitos, falhas = 0, []
    for ident, tipo, data, res in pendentes(pasta):
        try:
            dados = pdf(ident)
            if not dados.startswith(b"%PDF"):
                raise RuntimeError("não é PDF")
            txt = limpar(_texto_pdf(dados))
            cab = json.dumps({"id": ident, "tipo": tipo, "data": data, "resultado": res}, ensure_ascii=False)
            arq = os.path.join(pasta, "despacho-%s.txt" % ident)
            with open(arq + ".parte", "w", encoding="utf-8") as fh:
                fh.write(cab + "\n" + txt + "\n")
            os.replace(arq + ".parte", arq)
            feitos += 1
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            falhas.append("%s %s: %s" % (tipo, ident, str(e)[:80]))
    return feitos, falhas


def _fact_texto(arq):
    """Da FACT (fact-*.txt, baixada pelo sol_caixa.py): o objeto da consulta e o despacho, sem identificação."""
    try:
        with open(arq, encoding="utf-8", errors="replace") as fh:
            return limpar(fh.read())
    except OSError:
        return ""


def eventos(pasta):
    """[{tipo, data, resultado, texto}] em ordem de data: recursos, inviabilidades (com o texto do despacho, se baixado)
    e consultas técnicas (FACT)."""
    out = []
    for arq in glob.glob(os.path.join(pasta, "despacho-*.txt")):
        try:
            with open(arq, encoding="utf-8") as fh:
                cab, _, txt = fh.read().partition("\n")
            c = json.loads(cab)
        except (OSError, ValueError):
            continue
        out.append({"tipo": c.get("tipo"), "data": c.get("data") or "", "resultado": c.get("resultado") or "", "texto": txt.strip()})
    vistos = {(e["tipo"], e["data"]) for e in out}
    m = _ler(os.path.join(pasta, "marcos-resumo.json"), {}) or {}
    for tipo, chave in (("recurso", "recursos"), ("inviabilidade", "inviabilidade")):
        for x in m.get(chave) or []:
            if (tipo, x.get("data") or "") not in vistos:
                out.append({"tipo": tipo, "data": x.get("data") or "", "resultado": x.get("resultado") or "", "texto": ""})
    facts = {str(f.get("id")): f for f in _ler(os.path.join(pasta, "facts.json"), []) or []}
    for arq in glob.glob(os.path.join(pasta, "fact-*.txt")):
        ident = re.sub(r"\D", "", os.path.basename(arq))
        f = facts.get(ident, {})
        d = f.get("dthStatus") or ""
        if re.match(r"\d\d/\d\d/\d{4}", d):
            d = "%s-%s-%s" % (d[6:10], d[3:5], d[0:2])
        out.append({"tipo": "consulta técnica (FACT)", "data": d, "resultado": (f.get("status") or "").replace("_", " ").lower(),
                    "texto": _fact_texto(arq)})
    for arq in glob.glob(os.path.join(pasta, "CT *.docx")):  # ata da CT redigida pelo analista (minuta do despacho)
        try:
            import zipfile
            x = zipfile.ZipFile(arq).read("word/document.xml").decode("utf-8", "replace")
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            continue
        t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n", x)))
        m = re.search(r"(\d\d)/(\d\d)/(\d{4})", t)
        out.append({"tipo": "consulta técnica (ata)", "data": "%s-%s-%s" % (m.group(3), m.group(2), m.group(1)) if m else "",
                    "resultado": "realizada", "texto": limpar(t)})
    for ident, f in facts.items():
        if not glob.glob(os.path.join(pasta, "fact-*%s.txt" % ident)):
            d = f.get("dthStatus") or ""
            if re.match(r"\d\d/\d\d/\d{4}", d):
                d = "%s-%s-%s" % (d[6:10], d[3:5], d[0:2])
            out.append({"tipo": "consulta técnica (FACT)", "data": d, "resultado":
                        (f.get("status") or "").replace("_", " ").lower(), "texto": ""})
    return sorted(out, key=lambda e: e["data"])


def _resumo(e, n=420):
    t = e["texto"]
    d = re.search(r"\d\s*[–-]\s*Despacho", t)
    if d:  # FACT/recurso: o pedido do RT vem antes; o que decide está no despacho
        t = t[d.end():]
    m = None  # pela ordem: a decisão do analista vem antes de qualquer "conclusão" do texto do RT
    for pad in (r"Mant[êe]m-se", r"indefiro", r"\bdefiro", r"Foi autorizad", r"Posi[çc][ãa]o do analista",
                r"Encaminhamento", r"Dessa forma", r"Conclus[ãa]o"):
        m = m or re.search("(" + pad + ".*)", t, re.I | re.S)
    trecho = (m.group(1) if m else t)
    trecho = " ".join(trecho.split())
    return (trecho[:n] + "…") if len(trecho) > n else trecho


def linha_do_tempo(pasta, desde=None):
    """Linhas: o que aconteceu desde a última CIA (ou `desde`, AAAA-MM-DD) e o que de antes ainda vale."""
    m = _ler(os.path.join(pasta, "marcos-resumo.json"), {}) or {}
    desde = desde or ((m.get("ultima_cia") or {}).get("data") or "")
    ev = eventos(pasta)
    depois = [e for e in ev if e["data"] >= desde] if desde else []
    antes = [e for e in ev if e not in depois]
    fmt = lambda e: "%s %s — %s%s" % (e["data"], e["tipo"], e["resultado"] or "sem resultado",
                                      (": " + _resumo(e)) if e["texto"] else " (sem o texto do despacho)")
    L = []
    if desde:
        L.append("Desde a última CIA (%s): %s" % (desde, "nada (nem recurso, nem inviabilidade, nem CT)" if not depois else ""))
        L += ["  " + fmt(e) for e in depois]
    if antes:
        L.append("Antes da última CIA, ainda vale para ler a reanálise:")
        L += ["  " + fmt(e) for e in antes]
    return L


PALAVRAS_FRACAS = {"devera", "deve", "conforme", "item", "itens", "tabela", "norma", "tecnica", "resolucao", "planta",
                   "plantas", "baixa", "projeto", "edificacao", "exigencia", "medida", "medidas", "seguranca", "incendio",
                   "apresentar", "prever", "adequar", "representar", "parte", "anexo", "decreto", "estadual", "cbmrs",
                   "analise", "processo", "ppci", "sendo", "forma", "acordo", "ainda", "tambem", "sobre", "para", "pela",
                   "pelo", "como", "mais", "esta", "este", "essa", "esse", "quando", "onde", "entre", "sistema",
                   # palavras de redação de despacho/CIA que não dizem o assunto (47281: laudo indeferido de jun casava
                   # com tudo por "devem", "estar", "existente", "regularizada", "areas")
                   "devem", "estar", "descritas", "descrita", "contra", "podem", "pode", "existente", "existentes",
                   "regularizada", "regularizadas", "apresentada", "apresentado", "apresentadas", "areas", "area",
                   "total", "mesmo", "mesma", "edificacoes", "normas", "inviabilidade", "laudo", "prevista",
                   "previsto", "previstas", "previstos", "adotar", "demais", "todas", "todos", "possui", "garantir",
                   "considerando", "mediante", "situacao", "quanto", "verifico", "exigido", "exigida", "exigidas",
                   "efetivamente", "consulta", "notificacao", "referente", "elementos", "graficos", "representacao",
                   "conformidade", "informar", "indicar", "necessidade", "deverao", "possuir", "atender", "atendida",
                   "foram", "determina", "rtcbmrs", "cbpmesp", "elemento", "protegem", "realizada", "solicitado", "emergencia",
                   "dessa", "desse", "desta", "deste", "nesse", "nessa", "neste", "nesta", "aquela", "aquele"}


def _chaves(t):
    return {w for w in re.findall(r"[a-z]{5,}", sem_acento(t)) if w not in PALAVRAS_FRACAS}


def relacionados(exigencia, evs, minimo=3):
    """Eventos cujo texto divide com a exigência pelo menos `minimo` palavras de assunto (escada, leque, isolamento,
    hidrantes...). Sem texto do despacho não há como relacionar: fica de fora."""
    ce = _chaves(exigencia)
    out = []
    for e in evs:
        comum = ce & _chaves(e["texto"])
        peso = sum(1.5 if len(w) >= 9 else 1 for w in comum)  # palavra longa é assunto ("construcoes temporarias")
        if e["texto"] and peso >= minimo:
            out.append((peso, e, sorted(comum)[:6]))
    return [(e, c) for _n, e, c in sorted(out, key=lambda x: -x[0])]


def fato_historico(exigencia, evs):
    """Fato neutro da reanálise: o recurso/laudo/CT que trata do mesmo assunto que a exigência; '' se nenhum. Se houve
    decisão posterior do mesmo tipo (laudo indeferido e depois deferido), diz qual foi a última."""
    rel = relacionados(exigencia, evs)
    if not rel:
        return ""
    e, comum = max(rel, key=lambda x: (len(x[1]), x[0]["data"]))
    depois = [x for x in evs if x["tipo"] == e["tipo"] and x["data"] > e["data"]]
    ult = (" Depois houve outra decisão de %s: %s em %s." % (e["tipo"], depois[-1]["resultado"] or "?", depois[-1]["data"])
           if depois else "")
    trecho = _resumo(e, 300)
    # ata da CT e laudo tratam vários itens: a frase que fala deste. 30/11/2026: no laudo, o resumo era o "Foi
    # autorizada a adotar as medidas compensatórias..." do fim, igual em toda exigência (A00048726AA001).
    frases = re.split(r"(?<=[.;])\s+|\s+(?=(?:INVIABILIDADE|COMPENSAT[ÓO]RIA) \d)", " ".join(e["texto"].split()))
    nota = lambda f: (lambda n: n + (3 if n and "ata" in e["tipo"] and re.search(r"acordad|ficou|ser[ãa]o|dever", f) else 0))(
        len(_chaves(f) & set(comum)))
    melhor = max(frases, key=nota) if frases else ""
    if melhor and nota(melhor):
        trecho = melhor[:300]
    return ("%s de %s (%s) trata do mesmo assunto (%s): %s%s" % (
        e["tipo"].capitalize(), e["data"], e["resultado"] or "sem resultado", ", ".join(comum), trecho, ult))


def main(codigos):
    sys.path.insert(0, AQUI)
    import sol_base
    pastas = [os.path.join(PROCESSOS, c) for c in codigos] if codigos else \
        [os.path.dirname(a) for a in glob.glob(os.path.join(PROCESSOS, "*", "marcos-resumo.json"))]
    pastas = [p for p in pastas if pendentes(p)]
    print("Pastas com despacho a baixar: %d" % len(pastas))
    if not pastas:
        return 0
    s = sol_base.Sessao()
    tot, falhas = 0, []
    for p in pastas:
        n, f = baixar(p, s.pdf)
        tot += n
        falhas += ["%s: %s" % (os.path.basename(p), x) for x in f]
    print("Despachos baixados: %d · falhas: %d" % (tot, len(falhas)))
    for f in falhas[:10]:
        print("  " + f)
    return 1 if falhas and not tot else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
