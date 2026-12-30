#!/usr/bin/env python3
"""
ocr_local.py — lê ART/RRT e procuração escaneadas com o Tesseract instalado na máquina (lição 221; pedido do Átila, 30/12/2026).

Nada sai do computador e nada é gravado: a página vai do pdftoppm ao tesseract pela memória. O texto lido não é devolvido a quem
chama: art() e procuracao() respondem só "confere", "não confere" ou "ilegível" por pergunta, sem nome, documento nem endereço.

"confere" basta em uma leitura. "não confere" só com duas leituras, em modos diferentes, legíveis e de acordo; o resto é "ilegível",
que vira pergunta ao analista. Sem o Tesseract (PCs dos analistas), tem() é falso e segue valendo o "abrir o arquivo".
"""
import concurrent.futures
import difflib
import functools
import hashlib
import os
import re
import shutil
import subprocess
import unicodedata

SIM, NAO, ILEG = "confere", "não confere", "ilegível"
DPI, PAGINAS = 300, 4
MODOS = (1, 6)  # 1: acha a orientação e as colunas; 6: bloco único, a segunda leitura


def _exe():
    return os.environ.get("SSEG_TESSERACT") or shutil.which("tesseract")


@functools.lru_cache(maxsize=1)
def tem():
    try:
        r = subprocess.run([_exe() or "tesseract", "--list-langs"], capture_output=True, text=True, timeout=20)
        return "por" in r.stdout.split() and bool(shutil.which("pdftoppm"))
    except (OSError, subprocess.SubprocessError):
        return False


def _sa(t):
    return "".join(c for c in unicodedata.normalize("NFKD", (t or "").lower()) if not unicodedata.combining(c))


# ------------------------------------------------------------------ leitura

@functools.lru_cache(maxsize=16)
def _imagem(chave, arq, pag):
    r = subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-f", str(pag), "-l", str(pag), arq], capture_output=True, timeout=60)
    return r.stdout


@functools.lru_cache(maxsize=64)
def _palavras(chave, arq, pag, modo):
    """[(linha, x0, y0, x1, y1, confiança, texto)] de uma página; chave é o hash do arquivo (a mesma imagem não se lê duas vezes)."""
    img = _imagem(chave, arq, pag)
    if not img:
        return ()
    baixa = ["nice", "-n", "10"] if shutil.which("nice") else []  # não disputa o servidor com quem está analisando
    r = subprocess.run(baixa + [_exe(), "stdin", "stdout", "-l", "por", "--dpi", str(DPI), "--psm", str(modo), "tsv"], input=img, capture_output=True,
                       timeout=90, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    out = []
    for x in r.stdout.decode("utf-8", "replace").splitlines()[1:]:
        c = x.split("\t")
        if len(c) == 12 and c[0] == "5" and c[11].strip():
            e, t, w, h = map(int, c[6:10])
            out.append((tuple(map(int, c[2:5])), e, t, e + w, t + h, float(c[10]), c[11].strip()))
    return tuple(out)


def _linhas(ws):
    """Texto por linha. Parte das linhas do tesseract e emenda os pedaços que o modo 1 separou em colunas, comparando a altura nas
    pontas vizinhas: a página torta não quebra a linha."""
    cy, lin = lambda w: (w[2] + w[4]) / 2, {}  # noqa: E731
    for w in ws:
        lin.setdefault(w[0], []).append(w)
    juntas = []
    for g in sorted((sorted(g, key=lambda w: w[1]) for g in lin.values()), key=lambda g: g[0][1]):
        perto = [j for j in juntas if j[-1][3] <= g[0][1] + 5 and abs(cy(j[-1]) - cy(g[0])) < 0.6 * max(12, min(j[-1][4] - j[-1][2], g[0][4] - g[0][2]))]
        if perto:
            min(perto, key=lambda j: abs(cy(j[-1]) - cy(g[0]))).extend(g)
        else:
            juntas.append(list(g))
    return [" ".join(w[6] for w in j) for j in sorted(juntas, key=lambda j: sum(map(cy, j)) / len(j))]


def _paginas(arq):
    r = subprocess.run(["pdfinfo", arq], capture_output=True, text=True, errors="replace", timeout=30)
    m = re.search(r"Pages:\s*(\d+)", r.stdout)
    return min(int(m.group(1)), PAGINAS) if m else 0


def _chave(arq):
    with open(arq, "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()


# ------------------------------------------------------------------ comparações

def _valido(d):
    """CPF ou CNPJ com os dígitos verificadores certos: prova que o número foi bem lido."""
    if len(set(d)) < 2:
        return False
    if len(d) == 11:
        return all(int(d[n]) == (sum(int(d[i]) * (n + 1 - i) for i in range(n)) * 10 % 11) % 10 for n in (9, 10))
    if len(d) == 14:
        ps = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        dv = lambda n: (lambda r: 0 if r < 2 else 11 - r)(sum(int(a) * b for a, b in zip(d[:n], ps[13 - n:])) % 11)  # noqa: E731
        return int(d[12]) == dv(12) and int(d[13]) == dv(13)
    return False


def _docs(t):
    """CPF e CNPJ válidos do texto, só os dígitos."""
    achados = re.findall(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}\s?/?\s?\d{4}\s?-?\s?\d{2}(?!\d)|(?<!\d)\d{3}\.?\d{3}\.?\d{3}\s?-?\s?\d{2}(?!\d)", t or "")
    return {d for d in (re.sub(r"\D", "", x) for x in achados) if _valido(d)}


PARTICULAS = {"de", "da", "do", "das", "dos", "e", "a", "o", "rua", "r", "av", "avenida", "rodovia", "rod", "estrada", "travessa", "ltda", "me", "epp", "sa", "eireli", "cia"}


def _tokens(t):
    return [x for x in re.findall(r"[a-z0-9]+", _sa(t)) if x not in PARTICULAS and len(x) > 1]


def _parte(nome, texto):
    """Fração das palavras do nome que estão no texto, aceitando uma letra trocada pelo OCR."""
    ns, ts = _tokens(nome), set(_tokens(texto))
    if not ns:
        return 0.0
    return sum(n in ts or (len(n) > 3 and not n.isdigit() and bool(difflib.get_close_matches(n, ts, 1, 0.8))) for n in ns) / len(ns)


def _pessoa(trecho, pessoas):
    """As pessoas do cadastro [(nome, documento)] estão no trecho? "não confere" pede CPF/CNPJ válido de outra pessoa."""
    docs = _docs(trecho)
    cad = {re.sub(r"\D", "", str(d or "")) for _n, d in pessoas} - {""}
    if docs & cad or any(len(_tokens(n)) > 1 and _parte(n, trecho) >= 0.99 for n, _d in pessoas):
        return SIM
    return NAO if docs and cad and max([_parte(n, trecho) for n, _d in pessoas] or [0]) < 0.6 else ILEG


def _ler_tudo(arq, chave, n):
    """Adianta as leituras em paralelo; as respostas depois usam a memória."""
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda x: _palavras(chave, arq, *x), [(p, m) for p in range(1, n + 1) for m in MODOS]))


def _duas(ler):
    """ler(modo) -> resposta. O "não confere" precisa das duas leituras."""
    a = ler(MODOS[0])
    if a == SIM:
        return SIM
    b = ler(MODOS[1])
    return SIM if b == SIM else NAO if a == b == NAO else ILEG


def _traco(img, x0, y0, x1, y1, palavras=()):
    """Há traço à mão na caixa? Tira as linhas do formulário e as palavras impressas e procura risco contínuo maior que uma letra.
    True, False ou None (a caixa não presta)."""
    import numpy as np
    m = re.match(rb"P5\s+(\d+)\s+(\d+)\s+\d+\s", img[:60])
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))
    a = np.frombuffer(img, np.uint8, w * h, m.end()).reshape(h, w)
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(w, int(x1)), min(h, int(y1))
    if x1 - x0 < 90 or y1 - y0 < 24:
        return None
    r = a[y0:y1, x0:x1]
    if (r < 170).mean() > 0.35 or np.median(r) < 200:
        return None  # fundo escuro ou sujo
    return any(_risco(r < corte, x0, y0, palavras) for corte in (170, 225))  # o segundo corte pega caneta clara e lápis


def _risco(b, x0, y0, palavras):
    import numpy as np
    b = b.copy()
    b[b.mean(axis=1) > 0.55, :] = False
    b[:, b.mean(axis=0) > 0.75] = False
    for _l, px0, py0, px1, py1, conf, txt in palavras:
        if conf >= 80 and len(re.findall(r"[^\W\d_]", txt)) >= 3 and py1 - py0 < 50:
            b[max(0, py0 - y0 - 2):max(0, py1 - y0 + 2), max(0, px0 - x0 - 2):max(0, px1 - x0 + 2)] = False
    hh, ww = b.shape[0] // 3, b.shape[1] // 3
    c = b[:hh * 3, :ww * 3].reshape(hh, 3, ww, 3).any(axis=(1, 3))
    pts = {(int(i), int(j)) for i, j in zip(*np.nonzero(c))}
    while pts:
        pilha, i0, i1, j0, j1, n = [pts.pop()], hh, 0, ww, 0, 0
        while pilha:
            i, j = pilha.pop()
            n, i0, i1, j0, j1 = n + 1, min(i0, i), max(i1, i), min(j0, j), max(j1, j)
            for v in ((i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1)):
                if v in pts:
                    pts.discard(v)
                    pilha.append(v)
        # letra impressa de 10 pt tem perto de 10 x 10 quadrados; assinatura passa muito disso na largura e tem altura
        if j1 - j0 >= 26 and i1 - i0 >= 10 and n >= 45:
            return True
    return False


# ------------------------------------------------------------------ ART / RRT

def _contratante(ls):
    """Linhas do quadro do contratante (CREA: de "Contratante"/"Nome" até a identificação da obra; CAU: "Contratante: ...")."""
    s = [_sa(x) for x in ls]
    ini = next((i for i, x in enumerate(s) if re.match(r"\W*contratante\b", x)), None)
    if ini is None:
        ini = next((i + 1 for i, x in enumerate(s) if re.match(r"\W*empresa\b", x)), None)
    if ini is None:
        return ""
    fim = next((i for i in range(ini + 1, len(s)) if re.search(r"identifica\w* d|propriet|endereco da|finalidade|atividade", s[i])), None)
    return "\n".join(ls[ini:min(fim or ini + 6, ini + 7)])


def _areas(ls):
    """Quantidades com duas casas das linhas do serviço de incêndio; sem elas, as do quadro de atividades."""
    s = [_sa(x) for x in ls]
    val = lambda i: [v for v in (float(re.sub(r"[.,]", "", m) or 0) / 100 for m in re.findall(r"(?<![\d.,])(?:\d{1,3}(?:\.\d{3})+,\d{2}|\d+[.,]\d{2})(?!\d)", ls[i])) if v > 1]  # noqa: E731
    inc = [v for i, x in enumerate(s) if re.search(r"incendio|ppci|preven", x) for v in val(i)]
    if inc:
        return inc
    ini = next((i for i, x in enumerate(s) if re.search(r"atividade tecnica|quantidade", x)), None)
    fim = next((i for i in range(ini or 0, len(s)) if re.search(r"art registrada|observac|declaro", s[i])), len(s))
    return [v for i in range(ini, fim) for v in val(i)] if ini is not None else []


def _area(ls, sol):
    v = _areas(ls)
    if not v or not sol:
        return ILEG
    return SIM if any(abs(a - s) < 0.5 for a in v for s in sol) else NAO


def _endereco(ls, loc):
    s = [_sa(x) for x in ls]
    i = next((i for i, x in enumerate(s) if re.search(r"endere\w*\s+da\b|\bda obra.{0,3}servi", x) and "identifica" not in x), None)
    rua, num = loc.get("logradouro"), re.sub(r"\D", "", str(loc.get("numero") or ""))
    if i is None or not _tokens(rua):
        return ILEG
    x = re.split(r"cpf|cnpj", s[i])[0]
    p, nums = _parte(rua, x), {n.lstrip("0") for n in re.findall(r"\d{1,6}", x)}
    if p >= 0.99 and (num in nums if num else True):
        return SIM
    # rua lida e o número é outro; ou rua e número diferentes numa linha bem lida. Número igual com a rua ruim é leitura ruim
    return NAO if (p >= 0.99 and num and nums) or (p == 0 and len(_tokens(x)) >= 4 and (num not in nums if num else True)) else ILEG


def _assinou_art(arq, chave, pags, modo):
    """Campo do contratante no pé da ART."""
    for pag in reversed(pags):
        ws = _palavras(chave, arq, pag, modo)
        if not ws:
            continue
        alto = max(w[4] for w in ws)
        pe = [w for w in ws if re.fullmatch(r"\W*contratante\W*", _sa(w[6])) and w[2] > 0.45 * alto]
        if not pe:
            continue
        c = max(pe, key=lambda w: w[2])
        lado = [w for w in ws if re.fullmatch(r"\W*profissional\W*", _sa(w[6])) and abs(w[2] - c[2]) < 60 and w[3] < c[1]]
        meio = (c[1] + c[3]) / 2
        x0 = (lado[0][3] + meio) / 2 if lado else meio - 330
        caixa = (x0, c[2] - 190, meio + (meio - x0), c[2] - 6)
        dentro = " ".join(_sa(w[6]) for w in ws if w[1] >= caixa[0] and w[3] <= caixa[2] + 60 and caixa[1] - 60 <= w[2] <= caixa[3])
        if re.search(r"assinado|digital", dentro):
            return SIM
        t = _traco(_imagem(chave, arq, pag), *caixa, palavras=ws)
        return ILEG if t is None else SIM if t else NAO
    return ILEG


def _pessoas(api, chaves):
    env = (api or {}).get("envolvidos") or {}
    return [(e.get("nome") or e.get("razaoSocial"), e.get("cpfCnpj") or e.get("cpf")) for k in chaves for e in env.get(k) or []]


def art(arq, api):
    """{pergunta: confere | não confere | ilegível} da ART/RRT em imagem."""
    import documentos
    chave, pags = _chave(arq), range(1, min(_paginas(arq), 2) + 1)
    _ler_tudo(arq, chave, len(pags))
    ls = lambda modo: [x for p in pags for x in _linhas(_palavras(chave, arq, p, modo))]  # noqa: E731
    car, loc = (api or {}).get("caracteristica") or {}, ((api or {}).get("localizacao") or {}).get("enderecoLicenciamento") or {}
    sol = [float(car[k]) for k in ("areaConstruida", "areaProtegida") if car.get(k)]
    if not re.search(r"\bart\b|\brrt\b|responsabilidade tecnica", _sa(" ".join(ls(MODOS[0]) + ls(MODOS[1])))):
        return {"é ART ou RRT": ILEG}
    quem = _pessoas(api, ("proprietarios", "rus"))
    ass = _duas(lambda m: _assinou_art(arq, chave, pags, m))
    if ass == NAO and len(documentos.assinaturas(arq)["certificados"]) > 1:
        ass = ILEG  # assinada digitalmente por mais de um: a assinatura pode não aparecer no campo
    return {"contratante é o proprietário ou responsável do cadastro": _duas(lambda m: _pessoa(_contratante(ls(m)), quem)),
            "endereço da obra igual ao campo 2": _duas(lambda m: _endereco(ls(m), loc)),
            "área igual à do cadastro": _duas(lambda m: _area(ls(m), sol)),
            "assinatura do contratante no campo": ass}


# ------------------------------------------------------------------ procuração

IDENTIDADE = re.compile(r"carteira (?:nacional|de identidade)|habilitac|registro geral|identidade|filiacao|data (?:de )?nascimento|senatran|republica federativa")


def _assinou_procuracao(arq, chave, pag, modo, nome):
    """Traço à mão logo acima da palavra "Outorgante" ou do nome dele, no fecho da procuração."""
    ws = _palavras(chave, arq, pag, modo)
    corpo = [w for w in ws if re.match(r"poderes|outorgad", _sa(w[6]))]
    if not corpo:
        return ILEG
    ns = set(_tokens(nome))
    base = min(corpo, key=lambda w: w[2])[2]
    alvo = [w for w in ws if w[2] > base + 250 and re.fullmatch(r"\W*outorgante\W*", _sa(w[6])) and not any(v[0] == w[0] and v is not w for v in ws)]
    if not alvo:
        fecho = [w for w in ws if w[2] > base + 250 and set(_tokens(w[6])) & ns]
        alvo = [w for w in fecho if len({x for v in fecho if abs(v[2] - w[2]) < 14 for x in _tokens(v[6])}) >= 2][-1:]
    if not alvo:
        return ILEG
    c = alvo[0]
    t = _traco(_imagem(chave, arq, pag), c[1] - 260, c[2] - 210, c[3] + 260, c[2] - 6, palavras=ws)
    return ILEG if t is None else SIM if t else NAO


def procuracao(arq, env):
    """As mesmas respostas para a procuração em imagem. env: o envolvido do cadastro, com o procurador."""
    chave, n = _chave(arq), _paginas(arq)
    _ler_tudo(arq, chave, n)
    txt = lambda p, m: "\n".join(_linhas(_palavras(chave, arq, p, m)))  # noqa: E731
    quem = (env.get("nome") or env.get("razaoSocial"), env.get("cpfCnpj") or env.get("cpf"))
    pr = env.get("procurador") or {}
    proc = (pr.get("nome"), pr.get("cpf") or pr.get("cpfCnpj"))
    eh = lambda t: bool(re.search(r"procuracao|outorga", _sa(t)))  # noqa: E731
    pag = next((p for m in MODOS for p in range(1, n + 1) if eh(txt(p, m))), None)
    if pag is None:
        lidas = all(len(re.findall(r"[^\W\d_]{4,}", txt(p, MODOS[0]))) >= 40 for p in range(1, n + 1)) if n else False
        return {"é procuração": NAO if lidas else ILEG}

    def trecho(m, de, ate):
        t = _sa(txt(pag, m))
        a = re.search(de, t)
        b = re.search(ate, t[a.end():]) if a else None
        return t[a.start():a.end() + (b.start() if b else 400)] if a else ""

    def identidade(pessoa):
        outras = [p for p in range(1, n + 1) if p != pag]
        ids = [p for p in outras if any(IDENTIDADE.search(_sa(txt(p, m))) for m in MODOS)]
        for p in ids:
            if any(_pessoa(txt(p, m), [pessoa]) == SIM for m in MODOS):
                return SIM
        return NAO if not outras and n < PAGINAS else ILEG

    return {"é procuração": SIM,
            "outorgante é o do cadastro": _duas(lambda m: _pessoa(trecho(m, r"outorgante", r"outorgad"), [quem])),
            "outorgado é o procurador do cadastro": _duas(lambda m: _pessoa(trecho(m, r"outorgad[oa]", r"poderes"), [proc])) if proc[0] else ILEG,
            "assinatura do outorgante": _duas(lambda m: _assinou_procuracao(arq, chave, pag, m, quem[0])),
            "identidade do outorgante no arquivo": identidade(quem),
            "identidade do procurador no arquivo": identidade(proc) if proc[0] else ILEG}
