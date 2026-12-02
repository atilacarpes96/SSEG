"""sol_notificacoes.py — o que o setor mais notifica: todas as CIAs da base do SOL partidas em notificações, contadas
por medida e, dentro de cada medida, por item. Sem modelo (zero token).

Quem usa: a consulta "notificacoes" do sol_consulta.py (aba Processos > Notificações do SSEG.exe).

Cada CIA vira uma lista de notificações (cada "- ..." ou opção pronta do SOL é uma). A medida é o título da CIA em
"Medidas de Segurança" e "Riscos Específicos"; Característica vira "Cadastro", Identificação dos envolvidos vira
"Envolvidos e documentos" (o nome do RT que o SOL põe no título nunca sai daqui). O que veio em "Demais
inconformidades" / "Correções Adicionais" vai para a medida do tema, quando o texto diz qual é.
O item é a opção pronta do SOL ou, no "Outros", o tema achado no texto (TEMAS, por expressão regular).
"""
import collections, os, pickle, re, unicodedata

TOPO = {"Característica": "car", "Medidas de Segurança": "med", "Elementos Gráficos": "eg", "Riscos Específicos": "med",
        "Identificação dos envolvidos": "env", "Demais inconformidades": "dem", "Correções Adicionais": "dem"}
BLOCOS = {"car": "Cadastro (característica)", "med": "Medidas de segurança", "eg": "Elementos gráficos",
          "env": "Envolvidos e documentos", "dem": "Demais / correções adicionais"}
FIM_CIA = re.compile(r"\n\s*O\s+PPCI deverá ser encaminhado|\n\s*O\s+Plano de Prevenção.{0,40}deverá", re.S)
RODAPE = re.compile(r"^\s*CBMRS \d\d/\d\d/\d{4}.*P[aá]gina \d+ de \d+\s*$")
ITEM_NUM = re.compile(r"^\s+\d+\.\s+\S")
CODIGO = re.compile(r"\bA\d{8}[A-Z]{2}\d{3}\b")


def sa(t):
    return "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")


# nome da medida como o SOL escreve → nome curto da aba (as variantes juntas)
def medida_nome(s):
    x = sa(s)
    for rx, nome in ((r"^saida de emergencia", "Saída de emergência"), (r"^extintor", "Extintores"),
                     (r"^hidrante", "Hidrantes e mangotinhos"), (r"^alarme", "Alarme de incêndio"),
                     (r"^deteccao", "Detecção de incêndio"), (r"^sinalizacao", "Sinalização de emergência"),
                     (r"^iluminacao", "Iluminação de emergência"), (r"^acesso de viatura", "Acesso de viaturas"),
                     (r"glp|gas liquefeito", "GLP"), (r"^isolamento de risco", "Isolamento de risco"),
                     (r"^compartimentacao", "Compartimentação"), (r"^brigada", "Brigada de incêndio"),
                     (r"^plano de emergencia", "Plano de emergência"), (r"materiais de acabamento", "CMAR (acabamento)"),
                     (r"^seguranca estrutural", "Segurança estrutural"), (r"^controle de fumaca", "Controle de fumaça"),
                     (r"^chuveiro|^sprinkler", "Chuveiros automáticos"), (r"^subestacao", "Subestação elétrica"),
                     (r"^gerador", "Gerador de energia"), (r"^caldeira", "Caldeiras e vasos de pressão"),
                     (r"^spda|descargas atmosfericas", "SPDA"), (r"^elementos graficos", "Elementos gráficos")):
        if re.search(rx, x):
            return nome
    return s.strip()[:60]


# (tema, medida do tema, expressão sobre o texto sem acento) — mesma lista da 1ª análise às cegas (~/ia-local/primeira)
TEMAS = [
    ("Largura/dimensionamento das saídas", "Saída de emergência", r"largura|dimensionamento|unidades? de passagem|\bup\b|\bcotar\b.*(porta|saida|escada|corredor|circulac)|1,10|1,20 ?m|0,80 ?m"),
    ("Sentido de abertura das portas", "Saída de emergência", r"sentido d[ae] (abertura|fuga|saida)|abrir(em)? (para fora|no sentido)|abertura das portas"),
    ("Distância máxima a percorrer", "Saída de emergência", r"distancia(s)? maxima(s)? a (ser )?percorr|distancia a percorrer|rota de fuga.*(m\b|metros)"),
    ("Número de saídas", "Saída de emergência", r"(numero|quantidade) (minim[oa] )?de saidas|segunda saida|duas saidas|saida alternativa"),
    ("Escada (tipo, degraus, patamar)", "Saída de emergência", r"escada|degrau|patamar|espelho|piso dos degraus|bocel|leque"),
    ("Corrimão/guarda-corpo", "Saída de emergência", r"corrimao|corrimaos|guarda.?corpo"),
    ("Rampa/desnível", "Saída de emergência", r"rampa|desnivel|inclinac|soleira|degrau isolado"),
    ("Barra antipânico/tipo de porta", "Saída de emergência", r"antipanico|barra|porta corta.?fogo|\bpcf\b|fechadura|porta de enrolar|porta de correr|portas? giratoria|catraca|roleta"),
    ("Cálculo da população", "Saída de emergência", r"populac|lotacao|pessoas"),
    ("Descarga/saída final", "Saída de emergência", r"descarga|via publica|logradouro|area externa segura|espaco livre exterior"),
    ("Distância até o extintor", "Extintores", r"extint.*(distancia|percorr|caminhamento|raio)|(distancia|percorr|caminhamento|raio).*extint"),
    ("Capacidade/classe do extintor", "Extintores", r"extint.*(capacidade extintora|classe|co2|po quimico|agua pressurizada|\babc\b|\bbc\b|2-a|20-b|\d+-?[ab]:)|capacidade extintora"),
    ("Posição/altura/sinalização do extintor", "Extintores", r"extint.*(altura|fixad|suporte|piso|sinaliza|obstru|visivel)"),
    ("Extintor em risco específico", "Extintores", r"extint.*(gerador|glp|central de gas|casa de maquinas|quadro|subestac|caldeira|cozinha|bomba)|(gerador|glp|casa de maquinas|quadro eletrico|subestac|caldeira|cozinha).*extint"),
    ("Quantidade de extintores", "Extintores", r"extint.*(cada pavimento|por pavimento|minimo de (2|dois)|quantidade|unidades extintoras)"),
    ("Placas de saída/orientação", "Sinalização de emergência", r"\bs1[0-9]?\b|\bs[0-9]\b|placa(s)? de (saida|orientacao)|sinalizacao de (saida|orientacao|rota)|orientacao e salvamento|saida de emergencia.*placa|placa.*saida"),
    ("Placas de equipamentos", "Sinalização de emergência", r"\be[0-9]{1,2}\b|sinalizacao de equipamento|placa.*(extintor|hidrante|alarme|acionador)"),
    ("Placas de alerta/proibição", "Sinalização de emergência", r"\ba[0-9]{1,2}\b|\bp[0-9]{1,2}\b|alerta|proibic|proibido fumar|risco de choque|inflamavel"),
    ("Sinalização complementar/lotação", "Sinalização de emergência", r"sinalizacao complementar|lotacao maxima|placa de lotacao|faixa|fita|demarcac|planta de emergencia|planta de orientacao"),
    ("Iluminação de emergência", "Iluminação de emergência", r"iluminac"),
    ("Reserva técnica de incêndio", "Hidrantes e mangotinhos", r"reserva tecnica|\brti\b|reservatorio|volume.*(m3|litros)"),
    ("Bomba/casa de bombas", "Hidrantes e mangotinhos", r"bomba|casa de bombas|jockey|motobomba"),
    ("Hidrante: posição, abrigo, alcance", "Hidrantes e mangotinhos", r"hidrante.*(abrigo|mangueira|alcance|raio|distancia|posicion|localiza)|abrigo|mangueira|esguicho|mangotinho"),
    ("Registro de recalque", "Hidrantes e mangotinhos", r"recalque"),
    ("Tubulação/isométrico/cálculo", "Hidrantes e mangotinhos", r"isometric|tubulac|diametro|calculo hidraulico|perda de carga|pressao|vazao"),
    ("Acionadores/avisadores/central", "Alarme de incêndio", r"acionador|avisador|sirene|central de alarme|painel|alarme|detector|deteccao"),
    ("Acesso de viaturas", "Acesso de viaturas", r"viatura|portao|acesso de veiculo|via de acesso|faixa de estacionamento"),
    ("GLP: central, recipientes, afastamentos", "GLP", r"\bglp\b|gas liquefeito|central de gas|botij|p-?13|p-?45|recipiente"),
    ("Isolamento/afastamento entre edificações", "Isolamento de risco", r"isolamento|afastamento|distancia entre (as )?edificac|parede corta.?fogo|trrf|tempo requerido de resistencia"),
    ("Compartimentação", "Compartimentação", r"compartimenta|selagem|registro corta.?fogo|dumper|damper"),
    ("Materiais de acabamento", "CMAR (acabamento)", r"materiais de acabamento|cmar|revestimento"),
    ("Legenda/simbologia", "Elementos gráficos", r"legenda|simbologia|simbolo"),
    ("Cotas/escala", "Elementos gráficos", r"\bcota|escala"),
    ("Ambientes: nome, área, ocupação", "Elementos gráficos", r"quadro de areas|area (de cada|dos) ambiente|ocupac(ao|oes) (de cada|dos) ambiente|identificar (os )?ambientes|uso (de cada|dos) ambiente|nome dos ambientes|denominac"),
    ("Implantação/localização/lote", "Elementos gráficos", r"implantac|situacao e localizac|lote|divisa|vizinh|norte"),
    ("Corte/alturas", "Elementos gráficos", r"\bcorte\b|altura (da edificacao|descendente|ascendente)|pe.?direito|nivel"),
    ("Camadas (layers)/o que falta desenhar", "Elementos gráficos", r"camada|layer|representa|desenhad|indicar (na|em) planta|apresentar (na|em) planta|constar (na|em) planta"),
    ("Prancha: carimbo, assinatura, formato, arquivo", "Elementos gráficos", r"carimbo|selo|assinatura|formato|nbr ?10068|prancha|inativar|excluir a planta|remover (esta|a) planta|anexar"),
    ("Ocupação/divisão/CNAE", "Cadastro (característica)", r"cnae|ocupac(ao|oes)|divisao|grupo [a-m]\b|classificac"),
    ("Área/altura/pavimentos/população", "Cadastro (característica)", r"area (construida|total|protegida|a proteger)|altura|pavimento|populac"),
    ("Medidas e normas do campo 4", "Cadastro (característica)", r"campo 4|medidas de seguranca|incluir a medida|norma|resolucao tecnica|\brt\b"),
    ("ART/RRT, laudos e documentos", "Envolvidos e documentos", r"\bart\b|\brrt\b|laudo|memorial|procurac|contrato|documento|declarac"),
]
_RX = [(t, m, re.compile(r)) for t, m, r in TEMAS]
SEM_TEMA = "Texto livre (sem tema)"


def temas(texto):
    s = sa(texto)
    return [(t, m) for t, m, rx in _RX if rx.search(s)]


def partir(texto):
    """CIA → [(bloco, medida, titulo, texto, pronto)]. bloco: car/med/eg/env/dem; titulo: o título da CIA logo acima
    (prancha, em Elementos Gráficos); pronto: True se é opção pronta do SOL (não "Outros")."""
    i = texto.find("apresentou as seguintes inconformidades")
    corpo = texto[i:] if i >= 0 else texto
    m = FIM_CIA.search(corpo)
    if m:
        corpo = corpo[:m.start()]
    linhas = [l for l in corpo.replace("\f", "\n").splitlines()[1:] if not RODAPE.match(l)]
    bloco, titulo, out, atual, sem_hifen = "dem", "", [], None, False
    for l in linhas:
        s = l.strip()
        if not s:
            continue
        ind = len(l) - len(l.lstrip())
        if s.startswith("- "):
            atual = [bloco, titulo, s[2:].strip(), False]
            out.append(atual)
        elif ITEM_NUM.match(l) and ind > 4:
            rot = re.sub(r"^\d+\.\s+", "", s)
            if rot.lower().startswith("outros"):
                resto = re.sub(r"^[-.:\s]*", "", rot[6:].strip())
                atual, sem_hifen = None, True
                if resto and not re.fullmatch(r"\d+", resto):
                    atual = [bloco, titulo, resto, False]
                    out.append(atual)
                    sem_hifen = False
            else:
                atual = [bloco, titulo, rot, True]
                out.append(atual)
                sem_hifen = False
        elif ind >= 12 and atual is not None:
            atual[2] += " " + s
        elif ind >= 12 and sem_hifen:
            atual = [bloco, titulo, s, False]
            out.append(atual)
        elif ind < 8:
            if s in TOPO:
                bloco, titulo = TOPO[s], ""
            else:
                titulo = s
            atual = None
    res = []
    for b, t, x, pronto in out:
        x = CODIGO.sub("(processo)", re.sub(r"\s+", " ", x)).strip(" ;")
        if len(x) < 3:
            continue
        res.append((b, t, x, pronto))
    return res


def classificar(bloco, titulo, texto, pronto):
    """→ (medida, item)"""
    ts = temas(texto)
    if bloco == "med":
        medida = medida_nome(titulo)
    elif bloco == "eg":
        medida = "Elementos gráficos"
    elif bloco == "car":
        medida = "Cadastro (característica)"
    elif bloco == "env":
        medida = "Envolvidos e documentos"
    else:  # Demais / Correções Adicionais: a medida do 1º tema, se houver
        medida = ts[0][1] if ts else "Demais (sem medida)"
    if pronto:
        item = re.sub(r"\s*\.$", "", texto)
        item = item[:1].upper() + item[1:]
        return medida, item[:160]
    proprio = [t for t, m in ts if m == medida]
    return medida, (proprio or [t for t, m in ts] or [SEM_TEMA])[0]


# norma citada no texto da notificação: "RT 11", "Resolução Técnica nº 14", "NBR 13.714", "IN 066", "IT 22", "RT SOL"
_NORMA = re.compile(r"\b(RT|IN|IT|NBR|Instru[çc][ãa]o Normativa|Resolu[çc][ãa]o T[ée]cnica)\s*(?:CBMRS\s*)?(?:n[º°.o]*\s*)?"
                    r"(\d{1,2}\.\d{3}|\d{1,5})(?!\.\d)", re.I)
_RTSOL = re.compile(r"\bRT\s*-?\s*SOL\b|\bRTSOL\b|RT de Implanta", re.I)


def normas(texto):
    out = set()
    for m in _NORMA.finditer(texto or ""):
        sig, num = m.group(1).upper(), int(m.group(2).replace(".", ""))
        sig = {"RES": "RT", "INS": "IN"}.get(sig[:3], sig)
        if sig == "NBR" and num < 1000 or sig != "NBR" and num > 200:
            continue
        out.add("NBR %d" % num if sig == "NBR" else "IN %03d" % num if sig == "IN" else "%s %02d" % (sig, num))
    if _RTSOL.search(texto or ""):
        out.add("RT SOL")
    return tuple(sorted(out))


# marcos normativos (sseg/normas/00-indice-normativo.md): a norma que vale é a da data de protocolo para a 1ª análise
# (RT 01/2024, 4.3.3). Filtrar "protocolo desde" deixa só os processos que já caem nas normas de hoje.
ERAS = [("2025-11-05", "Normas de hoje (protocolo desde 05/11/2025: RT 31/2025 e IN 067/2025 em vigor)"),
        ("2025-09-30", "Desde a IN 066/2025 (protocolo desde 30/09/2025)"),
        ("2025-07-01", "Desde as IT do CBPMESP edição 2025 (protocolo desde 01/07/2025)"),
        ("2025-01-01", "Sob a RT 01/2024 (protocolo desde 01/01/2025)"),
        ("-2024-12-31", "Sob a RT 01/2022 (protocolo até 31/12/2024)")]

_CACHE = {}
VERSAO = 5  # subir quando mudar partir/classificar/TEMAS: o cache antigo é refeito


def _notificacoes(con):
    """Lista de notificações da base inteira (cacheada por processo enquanto o banco não mudar)."""
    chave = con.execute("SELECT valor FROM sol_meta WHERE chave = 'gerado_em'").fetchone()
    chave = chave[0] if chave else None
    if chave and _CACHE.get("chave") == chave:
        return _CACHE["lista"], _CACHE["cias"], _CACHE["analises"]
    # cada chamada da porta é um processo novo: a leitura das 10 mil CIAs (~15 s) fica num arquivo ao lado do banco
    banco = (con.execute("PRAGMA database_list").fetchone() or (0, 0, ""))[2]
    arq = os.path.join(os.path.dirname(banco), "notificacoes.cache") if banco else None
    if chave and arq:
        try:
            with open(arq, "rb") as fh:
                d = pickle.load(fh)
            if d.get("chave") == chave and d.get("v") == VERSAO:
                _CACHE.update(d)
                return d["lista"], d["cias"], d["analises"]
        except (OSError, EOFError, pickle.PickleError, AttributeError, ValueError):
            pass
    proc = {r[0]: r[1:] for r in con.execute(
        "SELECT id, grupo_ocupacao, grupo_ocupacao_descricao, divisao, substr(data_criacao, 1, 10) FROM processos")}
    # protocolo para a 1ª análise = o 1º envio: número do licenciamento gerado ou encaminhamento para análise técnica ou
    # de inviabilidade, o que vier antes (sem nenhum, a criação do licenciamento)
    protocolo = {r[0]: r[1] for r in con.execute(
        "SELECT id_licenciamento, substr(min(data_hora), 1, 10) FROM marcos WHERE descricao IN ("
        "'Número do licenciamento gerado', 'Encaminhamento para análise técnica', "
        "'Encaminhamento para análise de Inviabilidade Técnica') GROUP BY 1")}
    # todas as análises técnicas concluídas (CIA = reprovada, CA = aprovada), na ordem: é o que a planilha de distribuição
    # conta como "analisados", e a posição de cada uma no processo separa a 1ª análise das reanálises
    analises, posicao, seq = [], {}, collections.Counter()
    for lic, dh, desc, resp in con.execute(
            "SELECT id_licenciamento, data_hora, descricao, responsavel FROM marcos WHERE descricao IN "
            "('Conclusão de análise técnica - CIA', 'Conclusão de análise técnica - CA') ORDER BY id_licenciamento, data_hora"):
        seq[lic] += 1
        posicao[(lic, dh)] = seq[lic]
        g, gd, d, criado = proc.get(lic, (None, None, None, None))
        analises.append({"lic": lic, "data": dh[:10], "analista": (resp or "").strip().upper(), "ordem": seq[lic],
                         "ca": desc.endswith("- CA"), "protocolo": protocolo.get(lic) or criado or "", "grupo": g or "?",
                         "divisao": d or ""})
    cias, lista = [], []
    ordem = collections.Counter()
    for _id, lic, data, analista, texto in con.execute(
            "SELECT id_arquivo, id_licenciamento, data_conclusao, analista, texto FROM cias "
            "WHERE texto IS NOT NULL ORDER BY data_conclusao"):
        ordem[lic] += 1
        g, gd, d, criado = proc.get(lic, (None, None, None, None))
        ci = len(cias)
        cias.append({"lic": lic, "data": (data or "")[:10], "analista": (analista or "").strip().upper(),
                     "ordem": posicao.get((lic, data), ordem[lic]),
                     "protocolo": protocolo.get(lic) or criado or "",
                     "grupo": g or "?", "grupo_desc": gd or "", "divisao": d or "", "n": 0})
        for b, t, x, pronto in partir(texto):
            medida, item = classificar(b, t, x, pronto)
            lista.append((ci, b, medida, item, x if len(x) <= 320 else "", pronto, normas(x)))
            cias[ci]["n"] += 1
    _CACHE.update(chave=chave, lista=lista, cias=cias, analises=analises, v=VERSAO)
    if chave and arq:
        try:
            with open(arq + ".novo", "wb") as fh:
                pickle.dump(dict(_CACHE), fh, protocol=pickle.HIGHEST_PROTOCOL)
            os.replace(arq + ".novo", arq)
        except OSError:
            pass
    return lista, cias, analises


def _analistas(cias):
    """Quem analisou nos últimos 12 meses da base primeiro (ordem alfabética), depois os antigos."""
    ultima = {}
    for c in cias:
        if c["analista"] and c["data"] > ultima.get(c["analista"], ""):
            ultima[c["analista"]] = c["data"]
    fim = max(ultima.values(), default="")
    corte = "%04d%s" % (int(fim[:4]) - 1, fim[4:]) if fim else ""
    sem_acento = lambda a: unicodedata.normalize("NFD", a).encode("ascii", "ignore").decode()
    return sorted(ultima, key=lambda a: (ultima[a] < corte, sem_acento(a)))


def _exemplos(textos, k=3):
    bons = sorted({t for t in textos if 50 <= len(t) <= 320}, key=lambda t: sum(map(ord, t)) % 9973)
    return bons[:k] or sorted(set(textos), key=len)[:1]


def consulta(con, p=None):
    """p: de, ate (data da CIA), analista, ordem ("1" | "re"), grupo, divisao ("M-2"), protocolo (uma chave de ERAS: "AAAA-MM-DD" = protocolo
    desde a data; "-AAAA-MM-DD" = até a data) e norma (só as notificações que citam essa norma, como em normas_citadas)."""
    p = p or {}
    lista, cias, analises = _notificacoes(con)
    de, ate = p.get("de") or "", p.get("ate") or ""
    analista, ordem, grupo = (p.get("analista") or "").strip().upper(), p.get("ordem") or "", p.get("grupo") or ""
    prot, norma = p.get("protocolo") or "", p.get("norma") or ""
    divisao = (p.get("divisao") or "").strip().upper()

    def vale(c):
        if prot and not c["protocolo"]:
            return False
        return ((not de or c["data"] >= de) and (not ate or c["data"] <= ate) and (not analista or c["analista"] == analista)
                and (not grupo or c["grupo"] == grupo) and (not divisao or c["divisao"].upper() == divisao)
                and (not prot or (c["protocolo"] <= prot[1:] if prot.startswith("-") else c["protocolo"] >= prot))
                and (ordem != "1" or c["ordem"] == 1) and (ordem != "re" or c["ordem"] > 1))
    ok = [vale(c) for c in cias]
    an = [a for a in analises if vale(a)]
    an_ca = sum(a["ca"] for a in an)
    an_1 = sum(a["ordem"] == 1 for a in an)
    citadas = collections.Counter()
    por_med = collections.defaultdict(lambda: {"n": 0, "cias": set(), "itens": collections.defaultdict(lambda: {"n": 0, "cias": set(), "pronto": False, "tx": []})})
    por_bloco, top, gm = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    n_por_cia = collections.Counter()
    sem_tema = 0
    for ci, b, medida, item, x, pronto, nr in lista:
        if not ok[ci]:
            continue
        citadas.update(nr)
        if norma and norma not in nr:
            continue
        n_por_cia[ci] += 1
        por_bloco[BLOCOS[b]] += 1
        m = por_med[medida]
        m["n"] += 1
        m["cias"].add(ci)
        it = m["itens"][item]
        it["n"] += 1
        it["cias"].add(ci)
        it["pronto"] = it["pronto"] or pronto
        if len(it["tx"]) < 60:
            it["tx"].append(x)
        top[(medida, item)] += 1
        gm[cias[ci]["grupo"]][medida] += 1
        sem_tema += item == SEM_TEMA
    # com norma escolhida, as CIAs são as que citam a norma; sem ela, todas as que passaram nos filtros
    sel = sorted(n_por_cia) if norma else [ci for ci, v in enumerate(ok) if v]
    n_cias = len(sel)
    pct = lambda k: round(100.0 * k / n_cias, 1) if n_cias else 0
    medidas = []
    for medida, m in sorted(por_med.items(), key=lambda kv: -kv[1]["n"]):
        itens = sorted(m["itens"].items(), key=lambda kv: -kv[1]["n"])
        medidas.append({"medida": medida, "n": m["n"], "cias": len(m["cias"]), "pct_cias": pct(len(m["cias"])),
                        "itens": [{"item": k, "n": v["n"], "cias": len(v["cias"]), "pct_cias": pct(len(v["cias"])),
                                   "pronto": v["pronto"], "exemplos": _exemplos(v["tx"])} for k, v in itens[:25]],
                        "outros_itens": max(0, len(itens) - 25)})
    grupos = collections.defaultdict(lambda: {"cias": 0, "n": 0, "desc": ""})
    anos = collections.defaultdict(lambda: {"cias": 0, "n": 0})
    for ci in sel:
        c = cias[ci]
        g = grupos[c["grupo"]]
        g["cias"] += 1
        g["n"] += n_por_cia[ci]
        g["desc"] = g["desc"] or c["grupo_desc"]
        a = anos[c["data"][:4]]
        a["cias"] += 1
        a["n"] += n_por_cia[ci]
    total_n = sum(n_por_cia.values())
    datas = [cias[ci]["data"] for ci in sel]
    return {
        "total": {"cias": n_cias, "notificacoes": total_n, "processos": len({cias[ci]["lic"] for ci in sel}),
                  "media": round(total_n / n_cias, 1) if n_cias else 0, "sem_tema": sem_tema,
                  "de": min(datas, default=None), "ate": max(datas, default=None),
                  # análises concluídas com os mesmos filtros (menos a norma): batem com os "analisados" da planilha
                  "analises": len(an), "aprovadas": an_ca, "reprovadas": len(an) - an_ca,
                  "primeiras": an_1, "reanalises": len(an) - an_1},
        "por_bloco": [{"chave": k, "n": v} for k, v in por_bloco.most_common()],
        "medidas": medidas,
        "top_itens": [{"medida": m, "item": i, "n": n} for (m, i), n in top.most_common(20) if i != SEM_TEMA][:15],
        "por_grupo": [{"grupo": g, "descricao": v["desc"], "cias": v["cias"], "n": v["n"], "media": round(v["n"] / v["cias"], 1),
                       "medidas": [{"medida": m, "n": n} for m, n in gm[g].most_common(3)]}
                      for g, v in sorted(grupos.items(), key=lambda kv: -kv[1]["cias"])],
        "por_ano": [{"ano": a, "cias": v["cias"], "n": v["n"], "media": round(v["n"] / v["cias"], 1)} for a, v in sorted(anos.items())],
        "normas_citadas": [{"norma": k, "n": v} for k, v in citadas.most_common(40) if v >= 3],
        "eras": [{"chave": k, "rotulo": r} for k, r in ERAS],
        "analistas": _analistas(cias),
        "grupos": sorted({(c["grupo"], c["grupo_desc"]) for c in cias if c["grupo"] != "?"}),
    }
