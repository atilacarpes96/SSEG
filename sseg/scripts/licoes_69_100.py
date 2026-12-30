#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_69_100.py — lições 69 a 104: conferências da reanálise tiradas das rodadas às cegas de 22 e 23/12/2026 (A00022285AC001 duas vezes,
A00050273AA001, A00035508AA002, A00041059AA002 e A00050425AB001), aprovadas pelo Átila em 23/12/2026. Continua o
licoes_46_67.py; quem chama é o licoes_reanalise.secao (pré-análise) e o treino às cegas.

Conferido no PDF em 23/12/2026, antes de aplicar:
  72  RT 11, 5.5.1.1, d: pé-direito de 2,20 m, e vigas e vergas de portas com altura livre de 2,10 m
  81  RT 11, 5.5.4.6 (e alíneas a e b) e 5.5.4.7: barra antipânico pela população acima de 200 e em sala acima de 200
  87  RT 11, Anexo A, Nota N: "será admitido o layout dos assentos fixos (permanente) apresentado em planta baixa"
  88, 89  RT 11, Anexo A, Tabela 1: F-2, F-5 e F-8 = 1 pessoa/m², notas E, H e N; F-3, F-6, F-7, F-9, F-10 e F-11 = 2 pessoas/m²,
      sem a Nota N; Nota B: "mínimos aceitáveis"
  90  RT 11, 5.12.3.2.2 e 5.12.3.2.3: o segundo só diz que "é dispensável a ventilação das antecâmaras enclausuradas"
  94  RT 18, 9.4: detecção em todos os ambientes, com as ressalvas das notas das tabelas
  95  RT 10/2024, 5.1.2 (via: 6 m e 4,5 m) e 5.1.3 (portão ou pórtico: 4 m e 4,5 m); RT 05 Parte 1.1, Anexo L, Tabela L.1, Acesso de
      Viaturas: "Representação e dimensões do pórtico" e "Dimensões dos acessos internos, quando obrigatórios"
  101 RT de Implantação, 6.3.6.1.1.1: o endereço da edificação é conferido na ART; orientação CBMRS/CREA de 2026, 6.2, a: divergência
      "esclarecida ou corrigida". Versão ajustada, aprovada pelo Átila em 23/12/2026: mostra a explicação do RT e pergunta
  102 RT 22/2023, B.16.1 a B.16.3, B.17.3.2, B.20.1.1, B.20.1.1.1 e B.20.2.1: versão corrigida, aprovada pelo Átila em 23/12/2026
  103, 104 (A00004190AC001, comparação com a decisão, aprovadas em 23/12/2026) RT de Implantação, 7.3, b: em planta baixa, "a classe e a
      capacidade de armazenamento para as áreas de armazenamento de GLP, de acordo com a norma ABNT NBR 15514" (a NBR não está na base)
Uma lição das rodadas NÃO entrou, porque a letra não sustenta:
  - hidrante externo acima de 30 m sem afastamento → REITERO: a NBR 13714 não está em normas/pdf, e a RT 17, 5.2.8, só "recomenda" o
    afastamento.

Tudo aqui é fato ou pergunta para o analista. Nada vira exigência sozinho.
"""

import difflib
import functools
import hashlib
import html
import os
import re
import subprocess
import unicodedata

ITEM = re.compile(r"\b(?:[A-Z]\.)?\d{1,2}(?:\.\d{1,2}){1,5}\.\d{1,3}\b")
FOTO = re.compile(r"fotovolt", re.I)
TERMOS_FOTO = ("fotovoltaico", "fotovoltaicos", "fotovoltaica", "inversor", "conversor", "INV", "placa solar", "placas solares", "desligamento rápido")
LIMITACAO = re.compile(r"\b(?:devido|em raz[ãa]o|por conta)\s+(?:a|à|ao|d[aeo])?\s*(?:uma?\s+)?(?:viga|laje|pilar|estrutura)|"
                       r"\baltura\s+(?:livre\s+)?(?:de|reduzida)\b[^|]{0,15}\d", re.I)
ROTA = re.compile(r"\bporta|sa[íi]da|escada|acesso|corredor|passagem|v[ãa]o\b", re.I)
RISCOS = (("subestação", r"subesta[çc]", r"subesta"), ("GLP", r"\bGLP\b|g[áa]s liquefeito", r"liquefeito|glp"),
          ("caldeira", r"\bcaldeira", r"caldeira|vaso"), ("gerador", r"\bgerador(?:es)?\b(?! de (?:espuma|fuma))", r"gerador"))
SEM_RISCO = re.compile(r"\bn[ãa]o (?:h[áa]|possui|existe|ter[áa]|haver)|\bsem\b|desativad|inexist|proibid", re.I)
AREA = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+[.,]\d{1,2})\s*m(?:²|2\b)", re.I)
POPUL = re.compile(r"(?:POPULA[ÇC][ÃA]O|POP\.?|P)\s*[:=]?\s*(\d{1,3}\.\d{3}|\d{1,5})\s*PESSOAS?", re.I)
DIVISAO = re.compile(r"\b([A-M]-\d{1,2})\b")
NOTA_N = re.compile(r"\bnota\s*[\"“'(]?\s*N\b(?![º°])|assentos?\s+fixos?|layout d[eo]s? assentos", re.I)
COM_N = ("F-2", "F-5", "F-8")
DUAS_M2 = ("F-3", "F-6", "F-7", "F-9", "F-10", "F-11", "F-12")
NUMERO = re.compile(r"(?<![\d.,])\d{1,4}(?:[.,]\d{1,2})?\s?(?:metros|m|kg|litros|L|pessoas)\b(?![²2])", re.I)
SEM_DADO = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}")

ROTEIRO = [
    "Pranchas todas idênticas às anteriores e CIA só de cadastro: decidir pela ficha; achado de planta \"já existia na análise anterior\" (lição 69).",
    "População com limite no laudo: somar por setor, com o limite no lugar da soma do setor; placa de lotação, nota e total não entram na soma (lição 70).",
    "Nota de limitação construtiva em rota de saída (\"devido a uma viga\", \"altura de\") que o laudo não cita: pergunta direta ao analista antes de "
    "fechar, com o recorte; registrar a resposta. Não vira exigência sozinha (RT 11, 5.5.1.1, d) (lição 72).",
    "Recurso finalizado no meio, sem o resultado: a primeira pergunta é \"o recurso tratou de qual item e foi deferido?\" (lição 73).",
    "NÃO é regra: porta de correr mantida pelo 5.5.4.9 com população acima de 50 já teve CA sem motivo registrado. Perguntar o motivo ao analista. Se for "
    "o 5.5.4.9, ele confere a saída direta ao exterior térreo antes do limite de 50 pessoas do 5.5.4.10, e diz se área coberta aberta conta. No caso de "
    "origem (A00050273AA001) o motivo foi recurso deferido (lição 77).",
    "NÃO é critério: já houve CA parcial com inversor e desligamento rápido desenhados e os módulos fotovoltaicos só em nota. Mostrar o que está desenhado e "
    "o que está só escrito, perguntar se aceita e registrar a resposta (lição 85).",
    "População pela Nota N: contar os assentos fixos desenhados no compartimento (lugares das mesas mais banquetas). Menos que o declarado: não cumprida. "
    "Não dá para contar: \"não dá para ver\". Nunca \"cumprida\" com a dúvida só em aviso (RT 11, Anexo A, Nota N) (lição 87).",
    "CIA que questiona a população de um compartimento: refazer também a conta dos vizinhos de reunião de público, mesmo com rótulo igual ao anterior. Fora "
    "dos itens da CIA é aviso; autotutela é decisão do analista (lição 88).",
    "Nota N só vale para F-2, F-5 e F-8. F-9 e as demais de 2 pessoas/m² não têm a Nota N (RT 11, Anexo A, Tabela 1) (lição 89).",
    "Elevador que atende pavimento abaixo da descarga: antecâmara enclausurada (RT 11, 5.12.3.2.2 e 5.7.9). O 5.12.3.2.3 dispensa só a ventilação dela; "
    "grade em janela ou portão não a substitui (lição 90).",
    "Antes de propor REITERO, dizer o que mudou no desenho do local, com o recorte de antes e o de depois, mesmo que a justificativa escrita seja a mesma. O "
    "texto diz por que o elemento novo não basta, se for o caso (lição 92).",
    "Exigência que depende de isolamento entre unidades: olhar o pavimento inteiro, com as divisas, e perguntar pela unidade que ficou fora da lista (RT 18, "
    "9.4) (lição 94).",
    "Acesso de viaturas: \"cumprida\" só com a via interna e o portão ou pórtico, se houver, representados e cotados. Símbolo sem cota: propor REITERO dizendo "
    "quais medidas faltam, e o analista decide (RT 10/2024, 5.1.2 e 5.1.3; RT 05 Parte 1.1, Tabela L.1) (lição 95).",
    "Exigência de documento e o arquivo é o mesmo da análise anterior: propor REITERO, com confirmação do analista, salvo ART com explicação do RT "
    "(lição 101) (lição 97).",
    "Antes de fechar, reabrir cada recorte citado como evidência e confirmar que ele mostra o que está escrito (lição 99).",
    "Moega: separar o item em ocupação e população, área e distância. Sem área no rótulo, dizer \"área não encontrada no rótulo\" e perguntar se aceita; não "
    "há dispensa geral de área (lição 100).",
    "Dado da ART divergente com explicação do RT: mostrar a explicação e perguntar ao analista se aceita ou se quer a ART corrigida. Nunca propor REITERO nem "
    "\"cumprida\" sozinho: a orientação CBMRS/CREA (6.2, a) aceita divergência \"esclarecida ou corrigida\" (RT de Implantação, 6.3.6.1.1.1) (lição 101).",
    "Chuveiros e resfriamento em silo: não basta \"sem açúcar e sem túnel\". Conferir um a um os itens B.20.1.1, B.20.2.1, B.16.3 e B.17.3.2 da RT 22/2023; fato que a "
    "planta não mostra é pergunta ao analista (lição 102).",
    "Item que pede o cadastro e a planta (\"mantendo a mesma informação em planta baixa\"): são dois pedidos, decididos em separado. Cadastro corrigido com a prancha "
    "idêntica: dizer \"planta não atualizada\", mostrar o que ela já traz e perguntar ao analista se aceita, sem REITERO automático (lição 103).",
    "Área de armazenamento de GLP (revenda, M-2) não é central de GLP: ler a classe e os kg escritos na planta e comparar a soma das áreas com o cadastro (RT de "
    "Implantação, 7.3, b) (lição 104).",
]


def _sa(t):
    return "".join(c for c in unicodedata.normalize("NFKD", (t or "").lower()) if not unicodedata.combining(c))


def _limpo(t):
    """Texto de nota de planta sem CPF/CNPJ nem nome depois de tratamento (Eng., Sr.)."""
    from despachos import NOME
    return SEM_DADO.sub("[doc]", NOME.sub("[nome]", " ".join((t or "").replace("|", " ").split())))


def _curto(t, n=160):
    t = _limpo(t)
    return t[:n] + ("…" if len(t) > n else "")


def _base(f):
    return re.sub(r"\.pdf$", "", os.path.basename(f), flags=re.I)


def exigencias(cia_txt):
    """Só o texto das exigências, sem o cabeçalho da CIA (ocupação, laudo, endereço) nem o fecho (lição 84)."""
    t = re.split(r"seguintes\s+inconformidades", cia_txt or "", maxsplit=1, flags=re.I)[-1]
    return re.split(r"\n\s*O\s+PPCI\s+dever[áa]\s+ser\s+encaminhado", t, maxsplit=1)[0]


@functools.lru_cache(maxsize=64)
def _blocos(pdf, _quando):
    import palpite_local as pl
    r = subprocess.run([pl._exe("pdftotext"), "-bbox-layout", pdf, "-"], capture_output=True, timeout=120)
    out, pag, b, linhas = [], 0, None, []
    for l in r.stdout.decode("utf-8", "replace").splitlines():
        l = l.strip()
        if l.startswith("<page"):
            pag += 1
        elif l.startswith("<block"):
            b, linhas = [float(x) for x in re.findall(r'M(?:in|ax)="([-\d.]+)"', l)], []
        elif l.startswith("<line"):
            linhas.append([])
        elif l.startswith("<word") and linhas:
            linhas[-1].append(html.unescape(re.sub(r"<[^>]+>", "", l)))
        elif l.startswith("</block") and b and len(b) == 4:
            out.append((pag, b[0], b[1], b[2], b[3], " | ".join(" ".join(x) for x in linhas)))
    return tuple(out)


def blocos(pdf):
    """[(página, x0, y0, x1, y1, texto)] das caixas de texto da prancha, com " | " entre as linhas."""
    try:
        return _blocos(pdf, os.path.getmtime(pdf))
    except (OSError, subprocess.SubprocessError):
        return ()


# ------------------------------------------------------------------ recortes (lições 74 e 98)

def na_legenda(ws, tam, x, y):
    """O ponto está na legenda, no carimbo ou numa linha de quadro de simbologia? ws e tam: palpite_local.palavras."""
    import palpite_local as pl
    W, H = tam
    if x > 0.72 * W and y > 0.65 * H and W > 900:
        return True
    for w in ws:
        if w[0].startswith(pl.LEGENDA) and w[1] - 50 <= x <= w[1] + 600 and w[2] - 50 <= y <= w[2] + 900:
            return True
    for cx0, y0, y1 in _colunas_de_simbolo(ws):  # quadro de simbologia: códigos ou "Indicação/Sinalização" empilhados
        if cx0 - 60 <= x <= cx0 + 420 and y0 - 25 <= y <= y1 + 25:
            return True
    linha = " ".join(w[0] for w in ws if abs((w[2] + w[4]) / 2 - y) < 5 and abs((w[1] + w[3]) / 2 - x) < 220)
    return bool(re.search(r"\bidentificacao\b|\bextintor portatil\b|(?:^|\s)-\s*(?:sinalizacao|acesso de viatura)", linha))


def _colunas_de_simbolo(ws):
    """[(x, y0, y1)] das colunas com 5 ou mais códigos de placa diferentes, ou a mesma palavra de quadro, no mesmo x e em linhas próximas."""
    grupos = {}
    for w in ws:
        t = w[0].strip("-.,:;() ")
        if re.fullmatch(r"[sepma]-?\d{1,2}", t):
            grupos.setdefault(("cod", round((w[1] + w[3]) / 16)), []).append((w[2], t, w[1]))
        elif t in ("indicacao", "sinalizacao", "cuidado", "proibido"):
            grupos.setdefault(("pal", round(w[1] / 8)), []).append((w[2], round(w[2] / 5), w[1]))
    out = []
    for g in grupos.values():
        g.sort()
        serie = [g[0]]
        for a in g[1:] + [(1e9, "", 0)]:
            if a[0] - serie[-1][0] <= 60:
                serie.append(a)
                continue
            if len({s[1] for s in serie}) >= 5:
                out.append((serie[0][2], serie[0][0], serie[-1][0]))
            serie = [a]
    return out


def texto_da_populacao(pdfs):
    """Texto das pranchas onde contar a população: sem os cortes, que repetem os rótulos da planta baixa (lições 70 e 86)."""
    import licoes_reanalise as lr
    base = [f for f in pdfs if not re.search(r"corte|fachada", re.sub(r"plantas? baixas?", "", _sa(_base(f))))] or list(pdfs)
    txt = "\n".join(lr.texto_pdf(f) for f in base)
    return txt if lr.populacao_planta(txt)[2] else "\n".join(lr.texto_pdf(f) for f in pdfs)


def caixa_do_texto(pdf, pg, x, y, caixa, limite=1000):
    """A caixa do recorte aumentada até caber a caixa de texto inteira em volta do ponto."""
    for p, x0, y0, x1, y1, _t in blocos(pdf):
        if p == pg and x0 - 2 <= x <= x1 + 2 and y0 - 2 <= y <= y1 + 2:
            nova = [min(caixa[0], x0 - 15), min(caixa[1], y0 - 15), max(caixa[2], x1 + 15), max(caixa[3], y1 + 15)]
            if nova[2] - nova[0] <= limite and nova[3] - nova[1] <= limite:
                return [round(v) for v in nova]
    return caixa


def pontos_da_porta(ws):
    """Rampas e desníveis (RAMPA, I=, H=): onde o patamar da porta aparece (lição 98)."""
    def acha(p):
        return [((w[1] + w[3]) / 2, (w[2] + w[4]) / 2) for w in ws if re.match(p, w[0])]
    return acha(r"rampa\b|i=\d") or acha(r"h=(?:0[.,]\d|\d{1,2}cm)")


def _recortar(pdf, pg, caixa, destino, nome, dpi=110):
    import palpite_local as pl
    os.makedirs(destino, exist_ok=True)
    arq = os.path.join(destino, nome + ".jpg")
    try:
        dados = pl.recorte(pdf, pg, caixa, 0, dpi=dpi, jpeg=True)
        with open(arq, "wb") as fh:
            fh.write(dados)
        return arq
    except Exception:  # noqa: BLE001 — sem recorte, a linha sai só com o texto
        return None


# ------------------------------------------------------------------ pranchas e notas, antes × depois

def pranchas_iguais(antes, depois):
    """[(prancha nova, igual?)] pelo sha256 do arquivo (lição 69)."""
    def sha(f):
        with open(f, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    velhas = {sha(f) for f in antes}
    return [(f, sha(f) in velhas) for f in depois]


def linhas_iguais(antes, depois):
    if not antes or not depois:
        return []
    r = pranchas_iguais(antes, depois)
    ig, di = [_base(f) for f, x in r if x], [_base(f) for f, x in r if not x]
    if not di:
        return ["!! Todas as %d pranchas são idênticas às anteriores (mesmo arquivo): nada mudou no desenho. Se a CIA só pediu cadastro, decidir pela ficha; "
                "achado de planta já existia na análise anterior (lição 69)." % len(ig)]
    return ["   Prancha idêntica à anterior: %s. Arquivo diferente: %s (lição 69)." % ("; ".join(ig) or "nenhuma", "; ".join(di))]


def _chave(t):
    return re.sub(r"\W+", " ", _sa(t)).strip()


def notas(pdfs, padrao):
    """{chave: (prancha, texto, (pdf, página, caixa))} das caixas de texto que casam, sem repetir."""
    out = {}
    for f in pdfs:
        for p, x0, y0, x1, y1, t in blocos(f):
            if padrao.search(t.replace(" | ", " ")):
                out.setdefault(_chave(t), (_base(f), t, (f, p, (x0, y0, x1, y1))))
    return out


def _par(ch, outras):
    m = difflib.get_close_matches(ch, list(outras), 1, 0.72)
    return outras[m[0]] if m else None


def linhas_notas(antes, depois, maximo=6):
    """Notas da planta que citam item de norma, com o texto inteiro e se mudaram (lição 75)."""
    a, d = notas(antes, ITEM), notas(depois, ITEM)
    a, d = ({k: v for k, v in x.items() if len(k.split()) >= 4 and re.search(r"item|conforme|norma|\brt|nbr|atende", k)} for x in (a, d))
    d = {k: v for k, v in d.items() if not any(k != o and k in o for o in d)}
    L = []
    for k, (rot, t, _o) in sorted(d.items(), key=lambda x: x[0] in a)[:maximo]:
        velho = None if k in a or not antes else _par(k, a)
        situ = "" if not antes else "igual à anterior" if k in a else "MUDOU; antes: \"%s\"" % _curto(velho[1], 500) if velho else "nota nova"
        L.append("   Nota da planta com item de norma (%s)%s: \"%s\" (lição 75)." % (_curto(rot, 40), ", " + situ if situ else "", _curto(t, 700)))
    if len(d) > maximo:
        L.append("   Há mais %d nota(s) com item de norma, não listadas (lição 75)." % (len(d) - maximo))
    return L


def percurso(pdfs):
    """(limites, percorridas) em metros das linhas "a ser percorrida" e "percorrida" do quadro, lidas pela posição (lição 76)."""
    import palpite_local as pl
    lim, per = set(), set()
    for f in pdfs:
        try:
            paginas, _tam = pl.palavras(f)
        except Exception:  # noqa: BLE001
            continue
        for ws in paginas.values():
            for w in ws:
                if not re.match(r"percorrid[ao]", w[0]):
                    continue
                mesma = [v for v in ws if abs((v[2] + v[4]) / 2 - (w[2] + w[4]) / 2) < 0.6 * (w[4] - w[2])]
                esq = " ".join(v[0] for v in sorted(mesma, key=lambda v: v[1]) if w[1] - 260 < v[1] < w[1])
                if not re.search(r"distancia|caminho|percurso", esq):
                    continue
                dirs = sorted((v for v in mesma if v[1] > w[1] and v[1] - w[3] < 160), key=lambda v: v[1])
                m = next((m for m in (re.match(r"[:=]?(\d{1,3}(?:[.,]\d{1,2})?)(?:m\b|m?$)", v[0]) for v in dirs) if m), None)
                if m:
                    (lim if re.search(r"\bser\b", esq) else per).add(float(m.group(1).replace(",", ".")))
    return lim, per


def linhas_percurso(antes, depois):
    ld, pd_ = percurso(depois)
    if not ld or not pd_:
        return []
    la, pa = percurso(antes)
    f = lambda s: "/".join("%g m" % x for x in sorted(s)) or "não lido"  # noqa: E731
    passa = max(pd_) > max(ld)
    antes_passa = la and pa and max(pa) > max(la)
    return ["%s Quadro de distância, pela posição: limite (\"a ser percorrida\"): %s → %s; caminho (\"percorrida\"): %s → %s.%s%s Conferir o limite na Tabela 3 da RT "
            "11 (lição 76)." % ("??" if passa else "  ", f(la), f(ld), f(pa), f(pd_), " O caminho passa do limite." if passa else "",
                                " Na planta anterior o caminho já passava do limite." if antes_passa else "")]


def linhas_frases(cia_txt, antes, depois, destino, rel, maximo=8):
    """Frase completa da planta, antes e depois, de cada número e item citado na exigência (lição 80), inclusive a que ficou no lugar com número novo."""
    if not antes or not depois:
        return []
    ex = exigencias(cia_txt)
    alvos = list(dict.fromkeys([re.sub(r"\s", "", m.group(0)).lower().replace("metros", "m") for m in NUMERO.finditer(ex)] + [m.group(0) for m in ITEM.finditer(ex)]))
    if not alvos:
        return []
    tudo = re.compile(r"\d")
    a, d = notas(antes, tudo), notas(depois, tudo)
    a, d = ({k: v for k, v in x.items() if len(k.split()) >= 4 and re.search(r"[a-z]{4}", k)} for x in (a, d))
    tem = lambda t: [x for x in alvos if re.search(r"(?<![\d.,])" + re.escape(x) + r"(?![\d²]|[.,]\d)", re.sub(r"(?<=\d)\s*(?:metros|m)\b", "m", t.lower()))]  # noqa: E731
    sai = {k: v for k, v in a.items() if k not in d and tem(v[1])}
    L, usados = [], set()
    for k, (rot, t, _o) in sai.items():
        par = _par(k, {x: v for x, v in d.items() if x not in a})
        if par:
            usados.add(_chave(par[1]))
        L.append((0 if par else 1, "?? Citado na CIA (%s), %s: \"%s\" → %s" % (", ".join(tem(t)[:4]), _curto(rot, 40), _curto(t, 420),
                                                                          "\"%s\"" % _curto(par[1], 420) if par else "saiu da planta"), par))
    for k, v in d.items():
        if k not in a and k not in usados and tem(v[1]):
            L.append((2, "?? Citado na CIA (%s), frase nova em %s: \"%s\"" % (", ".join(tem(v[1])[:4]), _curto(v[0], 40), _curto(v[1], 420)), v))
    out = []
    for i, (_n, txt, v) in enumerate(sorted(L, key=lambda x: x[0])[:maximo]):
        arq = None
        if v and i < 5:
            f, p, c = v[2]
            arq = _recortar(f, p, [c[0] - 150, c[1] - 120, c[2] + 150, c[3] + 120], destino, "frase_%02d" % (i + 1))
        out.append(txt + (" (recorte %s)" % rel(arq) if arq else "") + " (lição 80).")
    return out


# ------------------------------------------------------------------ cadastro × planta

PEDE_PLANTA = re.compile(r"(?:\bmantendo\b|\bmesmas?\s+informa[çc]|\btamb[ée]m\b|\b(?:bem|assim)\s+como\b|\bmemorial\s+e\b|\bcampo\s+\d\s+e\b)[^.;]{0,90}?\bplantas?\b", re.I)
PEDE_CADASTRO = re.compile(r"\bmemorial\b|\bcadastr|\bcampos?\b|\bdever[áa]\s+(?:informar|declarar|especificar|corrigir)", re.I)


def linhas_planta_junto(cia_txt, antes, depois):
    """Item da CIA que pede o cadastro e também a planta, com a prancha igual à anterior: pergunta, nunca REITERO sozinho (lição 103)."""
    if not antes or not depois:
        return []
    r = pranchas_iguais(antes, depois)
    pb = [x for x in r if re.search(r"planta[ _-]*baixa", os.path.basename(x[0]), re.I)] or r
    if not all(igual for _f, igual in pb):
        return []
    L = []
    for item in re.split(r"\n\s*-\s+", exigencias(cia_txt))[1:]:
        item = " ".join(item.split())
        m = PEDE_PLANTA.search(item)
        if m and PEDE_CADASTRO.search(item):
            L.append("?? Planta não atualizada: a CIA pede o cadastro e também a planta (\"%s\"), e a planta baixa é o mesmo arquivo da análise anterior. Decidir os dois "
                     "pedidos em separado; mostrar o que a planta já traz e perguntar ao analista se aceita, sem REITERO automático (lição 103)." % _curto(m.group(0), 120))
    return L


KG = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?\s*kg", re.I)
CLASSE_GLP = re.compile(r"\bclasse\s+([IVX]+)\b", re.I)


def _kg(t):
    return [int(x.replace(".", "")) for x in KG.findall(t or "")]


def _mil(n):
    return "{:,}".format(n).replace(",", ".")


def area_glp(api):
    """Os riscos "Área de armazenamento GLP" do cadastro (revenda ou depósito); central de GLP é outro risco (lição 104)."""
    return [r for r in (api or {}).get("especsRiscos") or [] if (r.get("risco") or {}).get("tipo") == "GLP_ARMAZENAMENTO"
            or re.search(r"armazenamento\s+(?:de\s+)?glp", _sa((r.get("risco") or {}).get("descricao") or ""), re.I)]


def linhas_area_glp(pdfs, api):
    """Classe e kg de cada área de armazenamento de GLP escritos na planta, somados e comparados com o cadastro (lição 104)."""
    riscos = area_glp(api)
    if not riscos or not pdfs:
        return []
    cad = "; ".join(str(r.get("classe") or "classe não informada") for r in riscos)
    limite = sum(max(_kg(r.get("classe")) or [0]) for r in riscos)
    por, escritos = {}, set()
    for f in pdfs:
        for _p, _x0, _y0, _x1, _y1, t in blocos(f):
            t = t.replace(" | ", " ")
            kg = _kg(t)
            if not kg or re.search(r"extintor|\bcentral\b", t, re.I):
                continue
            escritos.update(kg)
            c = CLASSE_GLP.search(t)
            if c and len(set(kg)) == 1 and not re.search(r"\btotal", t, re.I):
                por.setdefault(f, []).append((c.group(1).upper(), kg[0]))
    if not por:
        return ["?? Área de armazenamento de GLP: cadastro com %s; não achei a classe e os kg no texto da planta (podem estar desenhados em linhas). Olhar a prancha antes de "
                "concluir (RT de Implantação, 7.3, b) (lição 104)." % cad]
    f, areas = max(por.items(), key=lambda x: sum(k for _c, k in x[1]))  # a mesma área se repete em outra prancha: vale uma só
    soma = sum(k for _c, k in areas)
    if not limite:
        marca, frase = "??", "o cadastro não traz os kg"
    elif soma > limite:
        marca, frase = "!!", "a soma passa do que o cadastro declara"
    elif soma < limite:
        marca, frase = "??", "a soma é menor que o limite da classe declarada; conferir se a classe é essa"
    else:
        marca, frase = "  ", "a soma bate com o cadastro"
    if len(areas) > 1 and soma not in escritos:
        frase += "; o total não está escrito na planta, só o de cada área"
    return ["%s Área de armazenamento de GLP na planta (%s): %s; soma %s kg. Cadastro: %s. %s (RT de Implantação, 7.3, b) (lição 104)." % (
        marca, _curto(_base(f), 40), " + ".join("classe %s, %s kg" % (c, _mil(k)) for c, k in areas), _mil(soma), cad, frase[0].upper() + frase[1:])]


def _riscos(api):
    out = {}
    for r in (api or {}).get("especsRiscos") or []:
        n = (r.get("risco") or {}).get("descricao") or "?"
        out[n] = ", ".join("%s %s" % (k, r[k]) for k in ("classe", "volume", "capacidade", "outros") if r.get(k) not in (None, "")) or "sem dados"
    return out


def riscos_mudados(anterior, api):
    """[(o que houve, risco, dados)] dos riscos específicos entre as duas análises (lição 71)."""
    a, d = _riscos(anterior), _riscos(api)
    return ([("entrou", k, d[k]) for k in sorted(set(d) - set(a))] + [("saiu", k, a[k]) for k in sorted(set(a) - set(d))] +
            [("mudou", k, "%s → %s" % (a[k], d[k])) for k in sorted(set(a) & set(d)) if a[k] != d[k]])


def linhas_riscos(anterior, api, pdfs):
    """Riscos que mudaram no cadastro e risco desenhado na planta que não está no cadastro (lições 71 e 78)."""
    L = []
    mud = riscos_mudados(anterior, api) if anterior else []
    if mud:
        L.append("!! Riscos específicos do SOL, análise anterior → esta: %s (lição 71)." % "; ".join("%s: %s (%s)" % x for x in mud))
    if not isinstance((api or {}).get("especsRiscos"), list):
        return L
    cad = _sa(" ".join(_riscos(api)))
    for nome, planta, cadastro in RISCOS:
        if re.search(cadastro, cad):
            continue
        ach = [(_base(f), t) for f in pdfs for p, x0, y0, x1, y1, t in blocos(f)
               if re.search(planta, t, re.I) and not SEM_RISCO.search(t) and not re.search(r"sinaliza|extintor port|legenda", t, re.I)]
        if ach:
            era = any(re.search(cadastro, _sa(k)) for h, k, _x in mud if h == "saiu")
            L.append("!! %s aparece na planta e não está nos riscos específicos do SOL%s: %s. Aviso ao analista: confirmar se existe (RT de Implantação, 6.3.2, d) "
                     "(lição 78)." % (nome[0].upper() + nome[1:], ", de onde saiu desde a análise anterior" if era else "",
                                      "; ".join("\"%s\" (%s)" % (_curto(t, 90), _curto(r, 40)) for r, t in ach[:3])))
    return L


def linhas_normas(api, protocolo=None):
    """Uma linha por medida do campo 4: norma do SOL × a do índice do SSEG (lição 83). '!!' só na divergência."""
    import pre_analise as pa
    import sseg
    p = pa.converter(api)
    if not p.get("medidas"):
        return []
    p["data_protocolo"] = protocolo
    s, idx = sseg.confere_normas(p), sseg._dados("indice_normas.json")
    marca = {}
    for m, t in s.linhas:
        n = t.split(" — ")[0]
        if " — " in t:
            marca[n] = m
    L = []
    for m in p["medidas"]:
        esp = idx["medida_para_norma"].get(sseg.canon_medida(m["medida"]) or "") or []
        ma = marca.get(m["medida"], "??")
        L.append("%s %s: SOL cita \"%s\"; índice do SSEG: %s%s" % ("  " if ma.strip() in ("", "OK") else ma, m["medida"], m.get("norma") or "nada",
                                                                " ou ".join(esp) or "sem norma mapeada",
                                                                "" if ma != "!!" else ". Fora da CIA anterior é aviso; conferir a vigência pela data de protocolo"))
    return ["   Norma de cada medida do campo 4 (lição 83):"] + L


def linhas_populacao(txt, api):
    """Limite de setor no laudo (lição 70) e total escrito na planta diferente da soma dos ambientes ou do campo 3 (lição 86)."""
    import licoes_46_67 as l46
    import licoes_reanalise as lr
    soma, total, n = lr.populacao_planta(txt)
    sol = ((api or {}).get("caracteristica") or {}).get("populacaoTotal")
    setor = l46.limites_do_laudo(api)[1]
    L = ["?? O laudo limita a população de um setor (\"%s\"): somar por setor, com o limite no lugar da soma dos rótulos dele, antes de comparar com o campo 3 "
         "(soma sem o limite: %d; campo 3: %s) (lição 70)." % ("\"; \"".join(_curto(x, 150) for x in setor[:3]), soma, sol)] if setor and n and soma != sol else []
    dif = [q for q, v in (("a soma dos rótulos (%s)" % soma, soma if n else None), ("o campo 3 (%s)" % sol, sol)) if v is not None and v != total]
    if total is None or not dif:
        return L
    return L + ["?? A planta escreve população total %d, diferente de: %s. Pode haver rótulo repetido em mais de uma vista ou total de um pavimento só (lição 86)." % (
        total, " e ".join(dif))]


def rotulos_populacao(pdf):
    """[(divisão, área, pessoas, texto, página, caixa)] dos rótulos de compartimento; a área pode estar na caixa de texto vizinha (lição 88)."""
    bs, out, vistos = blocos(pdf), [], set()
    areas = [(b, AREA.findall(b[5])) for b in bs]
    areas = [(b, a[0]) for b, a in areas if len(a) == 1]
    for b in bs:
        pes = POPUL.findall(b[5])
        if len(pes) != 1:
            continue
        a, t = AREA.findall(b[5]), b[5]
        cx, cy = (b[1] + b[3]) / 2, (b[2] + b[4]) / 2
        if len(a) != 1:
            perto = sorted((abs(cx - (o[1] + o[3]) / 2) / 3 + abs(cy - (o[2] + o[4]) / 2), i) for i, (o, _v) in enumerate(areas) if o[0] == b[0] and
                           abs(cx - (o[1] + o[3]) / 2) < 75 and min(abs(o[2] - b[4]), abs(b[2] - o[4])) < 14)
            if not perto:
                continue
            o, v = areas[perto[0][1]]
            a, t = [v], o[5] + " | " + t
        dv = DIVISAO.findall(t) or ["%s-%s" % x for x in re.findall(r"\bOCUP\w*[.:]?\s*([A-M])\s?(\d{1,2})\b", t, re.I)]  # 30/12/2026 (lição 200): "OCUP. F8"
        area = float(a[0].replace(".", "").replace(",", ".") if "," in a[0] else a[0])
        reg = (dv[0] if dv else None, area, int(pes[0].replace(".", "")))
        if reg not in vistos:
            vistos.add(reg)
            out.append(reg + (t, b[0], (b[1], b[2], b[3], b[4])))
    return out


def linhas_reuniao(cia_txt, pdfs, api, destino, rel):
    """Conta área × densidade dos compartimentos F e a Nota N (lições 87, 88 e 89)."""
    import licoes_reanalise as lr
    ex = exigencias(cia_txt)
    L, pop_na_cia = [], bool(re.search(r"popula[çc]|nota\s*\W?N\b|assento", ex, re.I))
    abaixo, sem_n = [], []
    for f in pdfs:
        for div, area, pes, t, _p, _c in rotulos_populacao(f):
            if not div or not div.startswith("F-") or div not in lr.DENSIDADE:
                continue
            calc = area * lr.DENSIDADE[div]
            if pes >= calc - 0.005:
                continue
            frase = "%s, %.2f m² dá %.1f, a planta diz %d" % (div, area, calc, pes)
            if div in DUAS_M2 or div not in COM_N:
                sem_n.append(frase)
            else:
                abaixo.append(frase)
    fecho = "Se não for item da CIA, é aviso e a autotutela é do analista" if pop_na_cia else "Fora dos itens da CIA: aviso"
    if sem_n:
        L.append("!! População abaixo de área × densidade em divisão SEM a Nota N: %s. O layout de assentos não reduz a conta nela (RT 11, Anexo A, Tabela 1 e Nota "
                 "B). %s (lições 88 e 89)." % ("; ".join(dict.fromkeys(sem_n)), fecho))
    if abaixo:
        L.append("?? População abaixo de área × densidade em divisão que admite a Nota N: %s. Só vale com os assentos fixos desenhados na planta: contar (RT 11, Anexo "
                 "A, Nota N). %s (lições 87 e 88)." % ("; ".join(dict.fromkeys(abaixo)), fecho))
    n, vistos = 0, set()
    for f in pdfs:
        for p, x0, y0, x1, y1, t in blocos(f):
            if NOTA_N.search(t.replace(" | ", " ")) and n < 4 and _chave(t) not in vistos:
                vistos.add(_chave(t))
                n += 1
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                arq = _recortar(f, p, [cx - 380, cy - 320, cx + 380, cy + 320], destino, "nota_n_%02d" % n, dpi=130)
                L.append("?? Rótulo com a Nota N ou assentos fixos (%s): \"%s\". Contar os assentos desenhados%s: menos que o declarado, não cumprida; sem dar para "
                         "contar, \"não dá para ver\" (lição 87)." % (_curto(_base(f), 40), _curto(t, 260), " em " + rel(arq) if arq else ""))
    return L


# ------------------------------------------------------------------ assuntos da CIA

def linhas_assuntos(cia_txt, antes, depois, api, destino, rel):
    """Linhas que dependem do assunto da exigência (lições 72, 81, 85, 90, 94, 95 e 100)."""
    ex, L = exigencias(cia_txt), []
    laudo = html.unescape(re.sub(r"<[^>]+>", " ", (((api or {}).get("especSeguranca") or {}).get("laudo") or {}).get("txtClob") or ""))
    velhas = set(notas(antes, LIMITACAO))
    for i, (k, (rot, t, (f, p, c))) in enumerate([x for x in notas(depois, LIMITACAO).items() if ROTA.search(x[1][1])][:3]):
        alt = re.search(r"altura[^|\d]{0,15}(\d[.,]\d{1,2})", t.replace(" | ", " "), re.I)
        baixa = alt and float(alt.group(1).replace(",", ".")) < 2.10
        if not baixa and not re.search(r"devido|raz[ãa]o|por conta", t, re.I):
            continue
        if alt and re.search(re.escape(alt.group(1)).replace(",", "[.,]"), laudo):
            continue
        arq = _recortar(f, p, [c[0] - 200, c[1] - 170, c[2] + 200, c[3] + 170], destino, "limitacao_%02d" % (i + 1))
        L.append("?? Nota de limitação construtiva em rota de saída, que não achei no laudo%s: \"%s\" (%s)%s. Perguntar ao analista antes de fechar e registrar a resposta; "
                 "não vira exigência sozinha. Referência: verga de porta e viga com 2,10 m livres (RT 11, 5.5.1.1, d) (lição 72)." % (
                     " (já existia)" if k in velhas else "", _curto(t, 260), _curto(rot, 40), "; recorte " + rel(arq) if arq else ""))
    if re.search(r"antip[âa]nico", ex, re.I):
        feitos = _recortes_antipanico(depois, destino)
        L.append("?? Barra antipânico é símbolo desenhado. Recortes de saídas (S12), portas de escada e compartimentos com mais de 200 pessoas: %s. Porta pedida na CIA que "
                 "não estiver neles: \"não dá para ver\" (RT 11, 5.5.4.6 e 5.5.4.7) (lição 81)." % ("; ".join(rel(a) for a in feitos) or "nenhum rótulo guia achado"))
    if FOTO.search(ex):
        des, esc = [], []
        for f in depois:
            for p, x0, y0, x1, y1, t in blocos(f):
                if re.search(r"fotovolt|inversor|conversor|\bINV\b|m[óo]dulos?\b|placas? solar|desligamento r[áa]pido", t, re.I):
                    (esc if len(t.split()) > 14 else des).append(_curto(t, 60))
        L.append("?? Fotovoltaico: rótulos no desenho: %s; só em nota: %s. Se os módulos estiverem só em nota, perguntar ao analista se aceita e registrar (lição 85)." % (
            "; ".join(dict.fromkeys(des[:8])) or "nenhum", "; ".join("\"%s\"" % x for x in dict.fromkeys(esc[:4])) or "nada"))
    if re.search(r"antec[âa]mara", ex, re.I):
        pad = re.compile(r"5\.12\.3\.2\.\d|\bgrades?\b|antec[âa]mara", re.I)
        a, d = notas(antes, pad), notas(depois, pad)
        conta = lambda x: ", ".join("%s %d" % (n, sum(1 for _r, t, _o in x.values() if re.search(q, t, re.I))) for n, q in (  # noqa: E731
            ("5.12.3.2.3", r"5\.12\.3\.2\.3"), ("grade", r"\bgrade"), ("antecâmara", r"antec[âa]mara")))
        iguais = [v for k, v in d.items() if k in a]
        novas = [v for k, v in d.items() if k not in a]
        L.append("?? Antecâmara de elevador. Textos distintos na planta: antes %s; agora %s.%s%s O 5.12.3.2.3 dispensa só a ventilação da antecâmara; grade não a "
                 "substitui (RT 11, 5.12.3.2.2, 5.12.3.2.3 e 5.7.9) (lição 90)." % (
                     conta(a), conta(d), " Continua igual: %s." % "; ".join("\"%s\"" % _curto(v[1], 160) for v in iguais[:3]) if iguais else "",
                     " Novo: %s." % "; ".join("\"%s\"" % _curto(v[1], 160) for v in novas[:3]) if novas else ""))
    if re.search(r"\blojas?\b|unidades?\b", ex, re.I) and re.search(r"isolament|isolad|corta-fogo", ex, re.I):
        un = {}
        for f in depois:
            for p, x0, y0, x1, y1, t in blocos(f):
                for m in re.finditer(r"\bLOJA\s*(\d{1,4})\b", t, re.I):
                    un.setdefault(m.group(1), []).append((f, p, (x0, y0, x1, y1)))
        if len(un) > 1:
            citadas = set(re.findall(r"\b\d{1,4}\b", " ".join(re.findall(r"\blojas?\b[^.;]{0,160}", ex, re.I))))
            pg = max({(f, p) for v in un.values() for f, p, _c in v}, key=lambda q: sum(1 for v in un.values() for f, p, _c in v if (f, p) == q))
            cs = [c for v in un.values() for f, p, c in v if (f, p) == pg]
            arq = _recortar(pg[0], pg[1], [min(c[0] for c in cs) - 200, min(c[1] for c in cs) - 200, max(c[2] for c in cs) + 200, max(c[3] for c in cs) + 200],
                            destino, "unidades", dpi=72)
            fora = sorted(set(un) - citadas, key=int)
            L.append("?? Isolamento entre unidades. Lojas na planta: %s; não citadas na CIA: %s. Olhar as divisas no pavimento inteiro%s e perguntar pela que ficou fora "
                     "(RT 18, 9.4) (lição 94)." % (", ".join(sorted(un, key=int)), ", ".join(fora) or "nenhuma", " (%s)" % rel(arq) if arq else ""))
    if re.search(r"viatura", ex, re.I):
        impl = [f for f in depois if re.search(r"implanta|situa|localiza", _sa(_base(f)))] or list(depois)
        med = []
        for f in impl:
            for p, x0, y0, x1, y1, t in blocos(f):
                if re.search(r"port[ãa]o|p[óo]rtico|cancela|arruamento|via (?:de acesso|interna)|acesso de viatura|viatura", t, re.I) and \
                        re.search(r"\d[.,]\d{1,2}|\d\s*m\b", t) and len(t.split()) <= 40:
                    med.append("\"%s\"" % _curto(t, 110))
        L.append("?? Item de acesso de viaturas. Medida escrita junto de portão, pórtico ou via na implantação: %s. Só \"cumprida\" com a via (6 m de largura, 4,5 m de "
                 "altura) e o portão ou pórtico, se houver (4 m de largura, 4,5 m de altura), representados e cotados; sem cota, propor REITERO dizendo o que falta "
                 "(RT 10/2024, 5.1.2 e 5.1.3; RT 05 Parte 1.1, Tabela L.1) (lição 95)." % ("; ".join(dict.fromkeys(med[:6])) or "não achei (a cota pode estar só desenhada: olhar o recorte)"))
    if re.search(r"moega", ex, re.I):
        rot = list(dict.fromkeys(_curto(t, 120) for f in depois for *_x, t in blocos(f) if re.search(r"moega", t, re.I)))
        area = [r for r in rot if AREA.search(r) or re.search(r"\bA\s*=\s*\d", r)]
        L.append("?? Moega: separar ocupação e população, área e distância. %s (lição 100)." % (
            "Área no rótulo: %s" % "; ".join(area[:3]) if area else "Área não encontrada no rótulo (%s): perguntar se aceita" % ("; ".join(rot[:4]) or "sem rótulo")))
    return L


def _recortes_antipanico(pdfs, destino, maximo=10):
    import palpite_local as pl
    alvos = []
    for f in pdfs:
        if re.search(r"implanta|corte|localiza|situa", _sa(_base(f))):
            continue
        try:
            paginas, tam = pl.palavras(f)
        except Exception:  # noqa: BLE001
            continue
        for pg, ws in paginas.items():
            cheios = [(b[1], b[2], b[3], b[4]) for b in blocos(f) if b[0] == pg for n in POPUL.findall(b[5]) if int(n.replace(".", "")) > 200]
            alvos += [(0, f, pg, (c[0] + c[2]) / 2, (c[1] + c[3]) / 2) for c in cheios]
            alvos += [(1 if w[0] == "s12" else 2, f, pg, (w[1] + w[3]) / 2, (w[2] + w[4]) / 2) for w in ws
                      if w[0].strip(".,;:()") in ("s12", "pcf", "antipanico", "escada") and not na_legenda(ws, tam[pg], (w[1] + w[3]) / 2, (w[2] + w[4]) / 2)]
    feitos, onde = [], []
    for _n, f, pg, x, y in sorted(alvos, key=lambda v: v[0]):
        if len(feitos) >= maximo or any(o[0] == f and o[1] == pg and abs(o[2] - x) < 170 and abs(o[3] - y) < 170 for o in onde):
            continue
        onde.append((f, pg, x, y))
        a = _recortar(f, pg, [x - 210, y - 210, x + 210, y + 210], destino, "antipanico_%02d" % (len(feitos) + 1), dpi=120)
        if a:
            feitos.append(a)
    return feitos


# ------------------------------------------------------------------ documentos e recurso

TIPOS_DOC = (("ART/RRT", r"\bART\b|\bRRT\b", r"^ART$|^documento do RT$"), ("procuração", r"(?i)procura[çc][ãa]o", r"^procura"),
             ("comprovação de existência", r"(?i)comprova\w*[^.]{0,40}exist|exist[êe]ncia da edifica", r"^comprovante da edifica"))


def documentos_citados(cia_txt, api):
    """[(documento, id do arquivo mais recente ou None, data)] dos documentos que a CIA cita (lições 96 e 97)."""
    import licoes_46_67 as l46
    ex, agora = exigencias(cia_txt), l46.arquivos_do_processo(api)[0]
    out = []
    for nome, pede, tipo in TIPOS_DOC:
        if re.search(pede, ex):
            ativos = [(i, d) for t, i, d, v in agora if v and re.search(tipo, t)]
            out.append((nome,) + (max(ativos) if ativos else (None, "")))
    return out


def baixar_citados(pasta, api, buscar, cia_txt):
    """Baixa para <pasta>/documentos/ o que a CIA cita e o documentos.py não traz (ART da segurança, comprovante). buscar(id) -> bytes."""
    n = 0
    for _nome, i, _d in documentos_citados(cia_txt, api):
        if i and not _doc_local(pasta, i):
            os.makedirs(os.path.join(pasta, "documentos"), exist_ok=True)
            dados = buscar(i)
            with open(os.path.join(pasta, "documentos", "%d-citado.pdf" % i), "wb") as fh:
                fh.write(dados)
            n += 1
    import licoes_105_138 as l105  # 29/12/2026 (lições 106 e 122): comprovante atual e anterior, também na existente regularizada
    import licoes_139_193 as l139  # 29/12/2026 (lições 144, 149 e 181): documentos dos envolvidos, só quando a CIA pede
    return n + l105.baixar_comprovantes(pasta, api, buscar, cia_txt) + l139.baixar(pasta, api, buscar, cia_txt)


def _doc_local(pasta, i):
    d = os.path.join(pasta or "", "documentos")
    return next((os.path.join(d, f) for f in sorted(os.listdir(d)) if f.startswith("%d-" % i) and f.lower().endswith(".pdf")), None) if os.path.isdir(d) else None


def linhas_documentos(cia_txt, anterior, api, cia_id=None, pasta=None, pdfs=()):
    """Documento citado na CIA: mesmo arquivo ou arquivo novo (lição 97) e só o dado que interessa dele, sem nome (lição 96). Sem a ficha
    anterior, compara com o número da própria CIA no SOL: os arquivos são numerados em sequência."""
    import licoes_46_67 as l46
    import licoes_reanalise as lr
    L, antes = [], {i for _t, i, _d, _v in l46.arquivos_do_processo(anterior)[0]} if anterior else None
    loc = (((api or {}).get("localizacao") or {}).get("enderecoLicenciamento") or {})
    for nome, i, d in documentos_citados(cia_txt, api):
        N = nome[0].upper() + nome[1:]
        if not i:
            L.append("?? A CIA cita %s e não achei arquivo desse tipo no processo (lição 97)." % nome)
            continue
        # 29/12/2026 (lição 105): número maior que o da CIA é arquivo novo; menor não prova que é o documento já lido
        novo = i not in antes if antes is not None else None
        # 30/12/2026 (lição 219): sem ficha anterior, o número maior que o da CIA é indício, não prova de envio depois dela
        talvez = antes is None and cia_id and i > int(cia_id)
        L.append("%s %s, arquivo mais recente %d%s: %s (lição 97)." % (
            "  " if novo else "??", N, i, " de " + d if d else "", "arquivo novo, não estava na ficha da análise anterior" if novo else
            "número maior que o da CIA, o que sugere envio depois dela; data de envio %s (lição 219)" % ("desconhecida" if not d else "não provada pela data do documento") if talvez else
            "\"não dá para ver\": a ordem dos números não prova que é o mesmo documento; ler a data de emissão. Nunca REITERO por isso (lição 105)" if novo is None else "mesmo arquivo da análise anterior. " + ("O RT explica a divergência na planta: perguntar, sem propor REITERO (lição 101)" if nome == "ART/RRT" and explicacoes_da_art(pdfs)
                                                    else "Propor REITERO, com confirmação do analista")))
        arq = _doc_local(pasta, i)
        if not arq:
            continue
        txt = lr.texto_pdf(arq)
        if len(txt.split()) < 15:
            import ocr_local  # 30/12/2026: ART e procuração em imagem são lidas por OCR onde há o Tesseract (lição 221)
            L.append("?? %s %d é imagem, sem texto: %s (lição 96)." % (N, i, "ver a leitura por OCR (lição 221)" if nome in ("ART/RRT", "procuração") and ocr_local.tem() else "abrir o arquivo para conferir"))
        elif nome == "ART/RRT":
            r = dados_da_art(txt, loc.get("numero"))
            L.append("%s %s %d: número no endereço da obra: %s%s; registro: %s (lição 96)." % (
                "??" if r.get("bate_com_o_sol") is not True else "  ", r["tipo"], i, ", ".join(r["numeros_no_endereco_da_obra"]) or "não achei no texto",
                {True: " (igual ao do SOL)", False: " (DIFERENTE do SOL: %s)" % loc.get("numero"), None: ""}[r.get("bate_com_o_sol")], r["data"] or "não achei"))
        elif nome != "procuração":
            r = dados_do_comprovante(txt)
            L.append("?? %s %d: tipo: %s; órgão: %s; datas no documento: %s (lição 96; RT 05 Parte 07, 6.2)." % (
                N, i, r["tipo"] or "não identifiquei", r["orgao"] or "não identifiquei", ", ".join(r["datas"]) or "nenhuma"))
    return L


DIVERGE = re.compile(r"diverg|inconsist|difer|incorret|corret[oa]|n[ãa]o est[ãa]o? sendo|n[ãa]o (?:aparece|exibe|permite|comporta)|esclarec|erro", re.I)


def explicacoes_da_art(pdfs):
    """[(prancha, frase)] das notas em que o RT explica a divergência da ART/RRT (lição 101)."""
    out = {}
    for f in pdfs:
        for *_x, t in blocos(f):
            for nota in re.split(r"(?:^|\s)[*•]\s+", t.replace(" | ", " ")):
                if re.search(r"\bART\b|\bRRT\b", nota) and DIVERGE.search(nota) and len(nota.split()) >= 6:
                    out.setdefault(_chave(nota), (_base(f), nota))
    return list(out.values())


def linhas_explicacao_art(cia_txt, pdfs):
    """A explicação do RT e a pergunta ao analista, sem propor REITERO (lição 101)."""
    if not re.search(TIPOS_DOC[0][1], exigencias(cia_txt)):
        return []
    return ["?? O RT explica na planta a divergência da ART (%s): \"%s\". Perguntar ao analista: aceita o esclarecimento ou quer a ART corrigida? Sem REITERO automático: a "
            "orientação CBMRS/CREA (6.2, a) aceita divergência \"esclarecida ou corrigida\" (RT de Implantação, 6.3.6.1.1.1) (lição 101)." % (_curto(rot, 40), _curto(t, 420))
            for rot, t in explicacoes_da_art(pdfs)[:3]]


SILO = (("açúcar (B.20.1.1: chuveiros tipo dilúvio nas correias transportadoras e nos elevadores de caneca; exceções: ar comprimido no transporte a granel e, nas correias, "
         "umedecimento, B.20.1.1.1)", r"a[çc][úu]car"),
        ("túnel de serviço (B.20.2.1, a: resfriamento acima de 100 m; B.17.3.2: também no túnel que os hidrantes não cobrem por inteiro)", r"t[úu]ne(?:l|is)\b"),
        ("transportador de correia totalmente enclausurado (B.20.2.1, b: resfriamento no interior)", r"transportador|\bcorreias?\b|enclausurad|\bredler|\bfita\b|"
         r"\besteiras?\b[^|]{0,40}(?:fechad|enclausurad|cobert)"),  # esteira: lição 121
        ("secador (B.16.3: resfriamento só se não der para atender o abafamento do B.16.1 nem a alternativa do B.16.2)", r"\bsecador(?:es)?\b|abafamento"))


def linhas_silo(cia_txt, pdfs):
    """Fatos que decidem chuveiros e resfriamento na unidade armazenadora, com o que a planta escreve de cada um (lição 102)."""
    ex = exigencias(cia_txt)
    if not re.search(r"chuveiro|resfriamento|aspersor|sprinkler", ex, re.I) or not re.search(r"\bsilos?\b|armazenador|\bgr[ãa]os\b|\bM-5\b|B\.(?:16|17|20)\.|\b0?22/2023", cia_txt, re.I):
        return []
    L = ["?? Chuveiros e resfriamento em unidade armazenadora: conferir os quatro fatos abaixo antes de aceitar ou reiterar. Fora deles, resfriamento em outro local é a critério do "
         "RT (RT 22/2023, B.20.2.1, c) (lição 102)."]
    for nome, pad in SILO:
        ach = list(dict.fromkeys(_curto(t, 260) for _r, t, _o in notas(pdfs, re.compile(pad, re.I)).values()))
        L.append("?? %s. Na planta: %s (lição 102)." % (nome[0].upper() + nome[1:], "; ".join("\"%s\"" % x for x in ach[:3]) if ach else "nada escrito, perguntar ao analista"))
    return L


def dados_da_art(txt, numero_sol=None):
    """Só o necessário da ART/RRT, sem nome nem documento (lição 96): número no endereço da obra (não o do contratante), tipo e data do registro."""
    t = txt or ""
    out = {"tipo": "ART" if re.search(r"\bART\b", t) else "RRT" if re.search(r"\bRRT\b", t) else "Documento"}
    m = re.search(r"Endere[çc]o da Obra[^:\n]*:\s*([^\n]+)", t, re.I)  # CREA-RS: tudo numa linha, com o contratante em outra
    if m:
        nums = re.findall(r"\b(\d{1,6}|S/?N)\b", re.split(r"\s{3,}|CPF|CNPJ|CEP", m.group(1))[0], re.I)[-1:]
    else:
        obra = re.search(r"(?:Dados da Obra|LOCALIZA[ÇC][ÃA]O DA OBRA)(.{0,900})", t, re.I | re.S)
        nums = re.findall(r"(?:N[ºo°]|N[úu]mero)\s*[:.]?\s*(\d{1,6}|S/?N)\b", obra.group(1) if obra else "", re.I)[:1]
    out["numeros_no_endereco_da_obra"] = nums
    d = re.search(r"registrad[ao]\D{0,40}(\d{2}/\d{2}/\d{4})", t, re.I) or re.search(r"(?:emiss[ãa]o|emitid[ao])\D{0,30}(\d{2}/\d{2}/\d{4})", t, re.I)
    out["data"] = d.group(1) if d else None
    n = re.sub(r"\D", "", str(numero_sol or ""))
    if n and nums:
        out["bate_com_o_sol"] = nums[0] == n
    return out


def dados_do_comprovante(txt):
    """Tipo, órgão e datas do documento de existência, sem nome (lição 96)."""
    t = " ".join((txt or "").split())
    pega = lambda pares: next((n for n, p in pares if re.search(p, t, re.I)), None)  # noqa: E731
    return {"tipo": pega((("habite-se", r"habite-se"), ("alvará", r"alvar[áa]"), ("carnê ou certidão de IPTU", r"\bIPTU\b"), ("matrícula", r"matr[íi]cula"),
                          ("certidão", r"certid[ãa]o"), ("declaração", r"declara[çc][ãa]o"), ("fatura", r"fatura|conta de (?:luz|energia|[áa]gua)"))),
            "orgao": pega((("prefeitura", r"prefeitura|munic[íi]pio de"), ("registro de imóveis", r"registro de im[óo]veis"), ("Estado", r"governo do estado|secretaria d[ae] estado"),
                           ("órgão federal", r"receita federal|INCRA|minist[ée]rio"))),
            "datas": list(dict.fromkeys(re.findall(r"\b\d{2}/\d{2}/\d{4}\b", t)))[:5], "tem_texto": len(t.split()) >= 15}


def linhas_recurso(meio, eventos, corte=None):
    """Resultado do recurso finalizado entre as análises, ou a pergunta (lição 73). eventos: despachos.eventos da pasta."""
    if not any(re.search(r"recurso", m, re.I) for m in meio or []):
        return []
    from despachos import _resumo
    rec = [e for e in eventos or [] if e.get("tipo") == "recurso" and not (corte and e.get("data") and e["data"][:10] < corte)]
    rec.sort(key=lambda e: e.get("data") or "")
    if not rec or not (rec[-1].get("resultado") or "").strip():
        return ["!! Recurso finalizado entre as análises, sem o resultado aqui. Primeira pergunta ao analista: \"o recurso tratou de qual item e foi deferido?\" (lição 73)."]
    e = rec[-1]
    return ["!! Recurso de %s: %s. %s Ver de qual item da CIA ele trata antes de decidir (lição 73)." % (
        e.get("data") or "?", e["resultado"], ("Despacho: \"%s\"." % _limpo(_resumo(e))) if e.get("texto") else "Sem o texto do despacho: perguntar qual item tratou.")]


# ------------------------------------------------------------------ texto das normas citadas (lição 91) e camadas (lição 93)

NORMAS = ((r"implanta[çc][ãa]o do SOL|RT de Implanta|\bRT\s+(?:do\s+)?SOL\b|\bRTISOL\b", "RTISOL", "RTISOL"),
          (r"n[º°o.]*\s*0?5\b[^;\n]{0,25}parte\s*0?7|parte\s*0?7", "RT_05_Parte_07", "RT 05 Parte 07"),
          (r"n[º°o.]*\s*0?5\b[^;\n]{0,25}parte\s*0?8", "RT05P08", "RT05P08"),
          (r"n[º°o.]*\s*0?5\b[^;\n]{0,25}parte\s*0?1", "RTCBMRS_5_parte_1_-_1_2016_-_ppci_na_forma_completa", "RTCBMRS 5 parte 1 - 1 2016 - ppci na forma completa"),
          (r"(?:RT\s*CBMRS|RTCBMRS|\bRT\b|Resolu[çc][ãa]o T[ée]cnica(?: CBMRS)?)\s*n?[º°o.]*\s*(\d{1,2})\b", None, None))
FIXAS = {1: ("RT_CBMRS_01_Diretrizes_Básicas_de_Segurança_Contra_Incêndio", "RT CBMRS 01 – Diretrizes Básicas de Segurança Contra Incêndio"),
         2: ("RT_CBMRS_02_Termos_e_Definições", "RT CBMRS 02 – Termos e Definições"),
         4: ("RT_CBMRS_04_Isolamento_de_Riscos", "RT CBMRS 04 – Isolamento de Riscos")}
PASTA_NORMAS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "normas")


IT_IN = re.compile(r"\b(IT|IN|Instru[çc][ãa]o (?:T[ée]cnica|Normativa))\s*(?:(?:do\s+)?(?:CBPMESP|CBMRS))?\s*(?:n[º°o.]*\s*)?(\d{1,3})\b(?:[^;.\n]{0,15}?\bparte\s*0?(\d))?")


def _normas_no(trecho):
    """[(início, (md, pdf))] de cada norma citada no trecho, na ordem do texto (29/12/2026, lição 189: também IT, IN e RT SOL)."""
    out = []
    for p, md, pdf in NORMAS:
        for m in re.finditer(p, trecho, re.I):
            if not any(a < m.end() and m.start() < b for a, b, _n in out):
                out.append((m.start(), m.end(), (md, pdf) if md else FIXAS.get(int(m.group(1)), ("RT%02d" % int(m.group(1)),) * 2)))
    for m in IT_IN.finditer(trecho):
        it = m.group(1) == "IT" or "cnica" in m.group(1)
        out.append((m.start(), m.end(), (("IT%02d" % int(m.group(2)) + ("P" + m.group(3) if m.group(3) else "")) if it else "IN%s" % m.group(2),) * 2))
    if any(n[0] != "RT05" and "RT05" in n[0].replace("_", "") or n[0].startswith("RTCBMRS_5") for _a, _b, n in out):  # "RT 05 ... Parte 07": vale a parte
        out = [x for x in out if x[2][0] != "RT05"]
    return [(a, n) for a, _b, n in sorted(out)]


def _norma(trecho):
    for p, md, pdf in NORMAS:
        m = re.search(p, trecho, re.I)
        if m:
            return (md, pdf) if md else FIXAS.get(int(m.group(1)), ("RT%02d" % int(m.group(1)),) * 2)
    ns = _normas_no(trecho)
    return ns[0][1] if ns else None


def _norma_do_item(fr, ini, fim, ns):
    """A norma de um item: a que vem depois dele com "da/do" ("item 5.1 da RT 11"); senão a última antes; senão a próxima (lição 189)."""
    if re.match(r"\W*(?:d[ao]s?|n[ao]s?)\s+mesm", fr[fim:], re.I):
        ns = [x for x in ns if x[0] < ini]  # "da mesma RTCBMRS": é a de antes, nunca a próxima
    dep, ant = next((x for x in ns if x[0] >= fim), None), [x for x in ns if x[0] < ini]
    if dep and (not ant or re.fullmatch(r"(?:[\s,;()\"“”'e\d.–-]|al[íi]neas?|letras?|\b[a-z]\b|it(?:em|ens)|tabelas?|notas?)*\bd[ao]\s*", fr[fim:dep[0]], re.I)):
        return dep[1]
    return ant[-1][1] if ant else None


ITENS = re.compile(r"\bit(?:em|ens)\s+((?:\d{1,2}(?:\.\d{1,3})+|al[íi]neas?|\be\b|\b[a-h]\b|[\s,;()\"“”'])+)", re.I)


def citacoes(cia_txt):
    """[(norma em base/, pdf, "item"|"tabela"|"figura", número)] das exigências; norma None = não identificada."""
    out, ultima = [], None
    for par in re.split(r"\n\s*\n|\n\s*-\s", exigencias(cia_txt)):
        t = " ".join(par.split())
        for fr in re.split(r"(?<=[a-z0-9)])[.;:]\s+(?=[A-ZÀ-Ú])", t):
            antes, ultima = ultima, _norma(fr) or _norma(t) or ultima
            if re.search(r"\bNBR\b", fr) and not _norma(fr):
                continue
            # 29/12/2026 (lição 139): "itens 6.1 e 6.2" também conta
            achados = [(m.start(), m.end(), m.group(0)) for m in ITEM.finditer(fr)] + [
                (m.start(1) + x.start(), m.start(1) + x.end(), x.group(0)) for m in ITENS.finditer(fr) for x in re.finditer(r"(?<![\d.])\d{1,2}\.\d{1,3}(?![\d.]*\d)", m.group(1))]
            ns = _normas_no(fr)
            for a, b, n in sorted(achados):
                mesma = re.match(r"\W*(?:d[ao]s?|n[ao]s?)\s+mesm", fr[b:], re.I)
                out.append((_norma_do_item(fr, a, b, ns) or (antes if mesma else None) or ultima or (None, None)) + ("item", n))
            for tipo, n in re.findall(r"\b(Tabela|Figura)\s+(\d{1,2})\b", fr, re.I):
                out.append((ultima or (None, None)) + (tipo.lower(), n))
    return list(dict.fromkeys(out))


def texto_do_item(md, numero, limite=1800):
    """Texto do item e das alíneas dele na conversão verificada (normas/base): provisório, conferir no PDF. None se não achar."""
    try:
        with open(os.path.join(PASTA_NORMAS, "base", md + ".md"), encoding="utf-8") as fh:
            txt = fh.read()
    except OSError:
        return None
    m = re.search(r"(?m)^[#*\s]*" + re.escape(numero) + r"(?![\d.]*\d)", txt) or \
        re.search(r"(?<=[.\w)] )" + re.escape(numero) + r"(?= (?:Dever|Para|O |A |Os |As |É |Fica|Quando|Na |No |Nas |Nos |Em ))", txt)
    if not m:
        return None
    fim = re.compile(r"(?m)^[#*\s]*(?!" + re.escape(numero) + r"\.)(?:[A-Z]\.)?\d{1,2}(?:\.\d{1,3})+\b").search(txt, m.end())
    t = re.sub(r"\n{2,}", "\n", re.sub(r"[*#]+", "", txt[m.start():fim.start() if fim else m.start() + limite])).strip()
    return t[:limite] + ("…" if len(t) > limite else "")


def normas_citadas(cia_txt, destino):
    """(texto dos itens citados, [imagens das tabelas e figuras citadas]) para a pasta da rodada."""
    import licoes_reanalise as lr
    L, imgs = ["Texto dos itens de norma citados na CIA (conversão verificada, provisório: o que fundamenta é o PDF)."], []
    for md, pdf, tipo, n in citacoes(cia_txt):
        if not md:
            L.append("\n%s %s: não identifiquei a norma." % (tipo, n))
        elif tipo == "item":
            L.append("\n[%s, item %s]\n%s" % (md, n, texto_do_item(md, n) or "não achei o texto deste item na base: não concluir por ele."))
        else:
            arq = os.path.join(PASTA_NORMAS, "pdf", pdf + ".pdf")
            pags = lr.texto_pdf(arq).split("\f") if os.path.exists(arq) else []
            ini = next((i for i, t in enumerate(pags) if re.search(r"(?mi)^\s*%s\s+%s\s*(?:[:–-]|$)" % (tipo, n), t)), None)
            if ini is None:
                L.append("\n[%s, %s %s]: não achei a página." % (md, tipo, n))
                continue
            fim = ini + 1
            while tipo == "tabela" and fim < min(len(pags), ini + 4) and not re.search(r"(?mi)^\s*(?:tabela\s+(?!%s\b)\d+|anexo\s+.?[b-z].?\s*$)" % n, pags[fim]):
                fim += 1
            for p in range(ini, fim):
                saida = os.path.join(destino, "norma_%s_%s%s_p%02d" % (re.sub(r"\W+", "", md)[:14], tipo, n, p + 1))
                import palpite_local as pl
                subprocess.run([pl._exe("pdftoppm"), "-r", "110", "-jpeg", "-singlefile", "-f", str(p + 1), "-l", str(p + 1), arq, saida], capture_output=True, timeout=60)
                if os.path.exists(saida + ".jpg"):
                    imgs.append(saida + ".jpg")
            L.append("\n[%s, %s %s]: ver a imagem da página (norma_...)." % (md, tipo, n))
    return "\n".join(L) + "\n", imgs


def camadas_da_rodada(cia_txt, pdfs):
    """{prancha: {camada: texto (só das camadas do assunto da CIA) ou "n palavras"}} (lição 93)."""
    import camadas as cm
    ex = _sa(exigencias(cia_txt))
    cita = [k for k, p in (("alarme", r"alarme|acionador"), ("extintores", "extintor"), ("hidrantes", "hidrante|mangotinho"), ("saida", "saida"),
                           ("sinalizacao", "sinaliza"), ("iluminacao", "ilumina")) if re.search(p, ex)]
    out = {}
    for f in pdfs:
        inv = cm.ler_pdf(f)
        por = {}
        for nome in sorted(set(inv.get("camadas") or []) | set(inv.get("por_camada") or {})):
            c = (inv.get("por_camada") or {}).get(nome) or {}
            t = _limpo(c.get("texto") or "")
            k = cm.medida_da_camada(nome)[0]
            por[nome or "(fora de camada)"] = {"tracos": c.get("tracos", 0), "vermelho": c.get("vermelho", 0), "texto": t[:2500] if k in cita else "%d palavras" % len(t.split())}
        out[_base(f)] = por
    return out


# ------------------------------------------------------------------ montagem

def linhas(cia_txt, antes, depois, api, anterior, destino, rel=lambda a: a, meio=(), eventos=(), corte=None, cia_id=None, pasta=None):
    """Todas as linhas das lições 69 a 272 que dependem da pasta. Cada bloco falha sozinho."""
    import licoes_105_138 as l105
    import licoes_139_193 as l139
    import licoes_194_272 as l194
    L = []

    def _populacao():  # 30/12/2026 (lição 196): com os rótulos separados por tipo, total diferente da soma já é explicado lá
        import populacao_rotulos
        so = [f for f in depois if "corte" not in _base(f).lower()]
        r = linhas_populacao(texto_da_populacao(depois), api)
        return [x for x in r if "(lição 86)" not in x] if populacao_rotulos.conta(so)["n"] else r
    partes = (("recurso", lambda: linhas_recurso(meio, eventos, corte)),
              ("documentos", lambda: linhas_documentos(cia_txt, anterior, api, cia_id, pasta, depois)),
              ("explicação da ART", lambda: linhas_explicacao_art(cia_txt, depois)),
              ("chuveiros e resfriamento em silo", lambda: linhas_silo(cia_txt, depois)),
              ("pranchas idênticas", lambda: linhas_iguais(antes, depois)),
              ("planta pedida junto com o cadastro", lambda: linhas_planta_junto(cia_txt, antes, depois)),
              ("área de armazenamento de GLP", lambda: linhas_area_glp(depois, api)),
              ("riscos", lambda: linhas_riscos(anterior, api, depois)),
              ("total de população", lambda: _populacao() if depois else []),
              ("reunião de público", lambda: linhas_reuniao(cia_txt, depois, api, destino, rel)),
              ("distância", lambda: linhas_percurso(antes, depois)),
              ("notas", lambda: linhas_notas(antes, depois)),
              ("frases", lambda: linhas_frases(cia_txt, antes, depois, destino, rel)),
              ("assuntos da CIA", lambda: linhas_assuntos(cia_txt, antes, depois, api, destino, rel)),
              ("lições 105 a 138", lambda: l105.linhas(cia_txt, antes, depois, api, anterior, destino, rel, eventos, pasta)),
              ("lições 139 a 193", lambda: l139.linhas(cia_txt, antes, depois, api, anterior, destino, rel, eventos, pasta)),
              ("lições 194 a 272", lambda: l194.linhas(cia_txt, antes, depois, api, anterior, destino, rel, eventos, pasta)))
    for nome, f in partes:
        try:
            L += f()
        except Exception as e:  # noqa: BLE001 — uma conferência não derruba as outras
            L.append("?? A conferência \"%s\" (lições 69 a 100) falhou (%s): seguir o roteiro." % (nome, e))
    return L
