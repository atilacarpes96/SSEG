#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sol_base.py — base com todos os processos do SOL que a sessão do servidor enxerga, sem modelo (zero token).

POR QUÊ
-------
A caixa (sol_caixa.py) só traz os processos distribuídos. A aba "Processos" do SSEG.exe mostra
todos, e o Início fica só com os vivos. Coleta liberada em 17/10/2026: o Sgt Magalhães entrou no
projeto e deu o aval, com a chefia já avisada. A lógica é a do coletor dele (ColetaSOLCBM), com a
sessão que o sol_caixa.py já mantém (login automático incluído).

O QUE FAZ
---------
  1. Lista: GET /licenciamentos (criação de 2000 até amanhã, páginas de 1000). Uns 7 mil processos,
     7 consultas. Grava lista.json: situação de cada um, quando apareceu e quando a situação mudou.
  2. Detalhe (4 consultas por processo): /licenciamentos/<id>, /<id>/marcos,
     /licenciamento-historico/<id> e /licenciamentos/informacoes-processo/<id> (laudos, PRPCI e
     vistoria; voltou em 28/10/2026, pedido do Átila), em proc/<id>.json. Quais:
       - normal (8h, 12h, 16h): os vivos ainda não coletados, os que mudaram de situação desde a
         última coleta e os que deram erro (até 3 vezes seguidas);
       - --completo (domingo, a cada 2 semanas): todos os da lista.
     Encerrado (alvará, extinto, rascunho) só é consultado quando muda de situação ou no completo.
  3. CIAs: o texto (pdftotext) de cada "Conclusão de análise técnica - CIA" dos Marcos, em cia/<id>.txt.
     O PDF não fica guardado.
  4. indice.json: uma linha por processo para a aba (código, situação, cidade, razão social,
     protocolo, última análise e quem fez). É o que o porta.py serve ao SSEG.exe.
  5. Pastas (28/10/2026): cada pasta de sseg/processos/ que a base conhece recebe marcos.json e
     historico.json da base e o marcos-resumo.json (marcos.py), sem consulta a mais ao SOL. Antes só
     os processos da caixa tinham Marcos (24 de 486 pastas). Pasta que o sol_caixa.py leu depois da
     base fica com o dele; o facts.json (CT) continua só do sol_caixa.py. Processo distribuído e ainda
     não concluído, sem o api-<ID>.json da caixa, recebe base-api-<ID>.json e a pré-análise (pre_analise.py).
  6. Banco (28/10/2026): no fim da rodada, o sol_banco.py refaz o solcbm.db (tabelas da Consulta SOLCBM
     do Sgt Magalhães), que o porta.py consulta para a aba Processos do SSEG.exe.

Ritmo do sol_caixa.py: 0,15 s entre consultas e nova tentativa em erro passageiro. Sessão recusada no
meio: um login automático (sol_caixa.entrar, que respeita a trava) e segue; recusou de novo, para.
O que já veio fica salvo: a próxima rodada continua dali.

Dados ficam em ~/sseg-base-sol/, fora do Git e fora de sseg/processos/ (não descem ao PC no
sincronizar). O SSEG.exe recebe o indice.json inteiro (lista e mapa) e consulta o solcbm.db pelo porta.py
`banco` (painel, ficha e CIAs), com chave autorizada.

USO (no servidor)
---
  python3 sseg/scripts/sol_base.py              # rodada normal
  python3 sseg/scripts/sol_base.py --completo   # consulta todos de novo
  python3 sseg/scripts/sol_base.py --indice     # só refaz o indice.json
  python3 sseg/scripts/sol_base.py --pastas     # só copia os Marcos da base para as pastas
  python3 sseg/scripts/sol_base.py --limite 50  # no máximo 50 detalhes (teste)
"""

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import marcos as mc  # noqa: E402
import sol_caixa as sc  # noqa: E402

BASE = os.path.expanduser("~/sseg-base-sol")
LISTA = os.path.join(BASE, "lista.json")
ESTADO = os.path.join(BASE, "estado.json")
INDICE = os.path.join(BASE, "indice.json")
INFORMACOES = sc.LICENCIAMENTO + "/informacoes-processo"  # achado no main.js do SOL em 28/10/2026
TAM = 1000
# fora dos vivos: o Início não mostra e a rodada normal não reconsulta enquanto a situação não muda
ENCERRADAS = {"ALVARA_VIGENTE", "ALVARA_VENCIDO", "EXTINGUIDO", "RASCUNHO"}
MAX_ERROS_SEGUIDOS = 15  # acima disso o SOL provavelmente caiu: para (como o coletor do Magalhães)


def agora():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def _ler(arq, padrao):
    try:
        with open(arq, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return padrao


def _gravar(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(arq), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(dados, fh, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, arq)


class Sessao:
    """A aba do SOL do servidor, com um login automático por recusa (o sol_caixa.entrar põe a trava se falhar)."""

    def __init__(self):
        self.aba = sc.aba_do_sol()
        if self.aba is None:
            raise SystemExit("Chrome do servidor fora do ar ou sem aba do SOL: rode ~/rotinas/sol-chrome.sh iniciar.")
        if not sc._logar_se_caiu(self.aba)["logado"]:
            raise SystemExit("Sessão do SOL caída e o login automático não entrou.")
        self.consultas = 0

    def _refazer(self):
        s = sc._logar_se_caiu(self.aba)
        if not s["logado"]:
            raise SystemExit("Sessão do SOL caiu no meio e o login automático não entrou: o que veio está salvo.")

    def json(self, caminho):
        for tentativa in (1, 2):
            try:
                self.consultas += 1
                return sc.buscar(self.aba, caminho)
            except PermissionError:
                if tentativa == 2:
                    raise SystemExit("O SOL recusou a sessão de novo depois do login: parei.")
                self._refazer()

    def pdf(self, id_arquivo):
        for tentativa in (1, 2):
            self.consultas += 1
            try:
                r = sc._consultar(self.aba, sc.BAIXAR, "%s/%s" % (sc.ARQUIVO, id_arquivo))
            except PermissionError:
                if tentativa == 2:
                    raise SystemExit("O SOL recusou a sessão de novo depois do login: parei.")
                self._refazer()
                continue
            if r["status"] != 200:
                raise RuntimeError("SOL respondeu %s no arquivo %s" % (r["status"], id_arquivo))
            import base64
            return base64.b64decode(r["b64"])


# ------------------------------------------------------------------ 1. lista

def listar(s):
    fim = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    itens, vistos, pagina, total = [], set(), 0, None
    while True:
        d = s.json("%s?dataInicioCriacao=2000-01-01&dataFimCriacao=%s&tamanho=%d&paginaAtual=%d"
                   % (sc.LICENCIAMENTO, fim, TAM, pagina)) or {}
        lote = d.get("lista") or []
        total = d.get("total", total)
        for x in lote:
            if x.get("id") is not None and x["id"] not in vistos:
                vistos.add(x["id"])
                itens.append(x)
        pagina += 1
        if not lote or len(lote) < TAM or (total and len(itens) >= total):
            break
    if not itens:
        raise SystemExit("A lista do SOL veio vazia: nada mudado na base.")
    return itens, total


def guardar_lista(itens):
    """lista.json = {id: linha}. Marca quem é novo, quem mudou de situação e quem sumiu da lista."""
    antes = _ler(LISTA, {})
    momento, novos, mudaram = agora(), 0, 0
    nova = {}
    for x in itens:
        k = str(x["id"])
        velho = antes.get(k) or {}
        linha = {"id": x["id"], "numero": x.get("numero") or "", "situacao": x.get("situacao") or "",
                 "cidade": x.get("cidade") or "", "razao": (x.get("razaoSocial") or "").strip(),
                 "endereco": " ".join(str(v).strip() for v in (x.get("logradouro"), x.get("numeroEndereco")) if v),
                 "reserva": bool(x.get("reserva")), "presente": True,
                 "desde": velho.get("desde") or momento, "mudou_em": velho.get("mudou_em") or "",
                 "anterior": velho.get("anterior") or ""}
        if not velho:
            novos += 1
        elif velho.get("situacao") != linha["situacao"]:
            mudaram += 1
            linha["mudou_em"], linha["anterior"] = momento, velho.get("situacao") or ""
        nova[k] = linha
    sumiram = 0
    for k, v in antes.items():
        if k not in nova:
            sumiram += 1
            nova[k] = dict(v, presente=False)
    _gravar(LISTA, nova)
    return nova, {"novos": novos, "mudaram": mudaram, "sumiram": sumiram}


# ------------------------------------------------------------------ 2. detalhe

def a_coletar(lista, estado, completo):
    fila = []
    for k, l in lista.items():
        if not l["presente"]:
            continue
        e = estado.get(k) or {}
        if completo:
            fila.append(k)
        elif e.get("erro") and e.get("erros", 0) < 3:
            fila.append(k)
        elif not e.get("coletado_em"):
            if l["situacao"] not in ENCERRADAS:
                fila.append(k)
        elif e.get("situacao") != l["situacao"]:
            fila.append(k)
    # vivos primeiro (os que importam saem antes se a rodada parar no meio), depois do mais novo ao mais velho
    fila.sort(key=lambda k: (lista[k]["situacao"] in ENCERRADAS, -lista[k]["id"]))
    return fila


def _data_sol(t):
    """'28/02/2026 - 12:14' → '2026-02-28'."""
    p = (t or "").split(" ")[0].split("/")
    return "-".join(reversed(p)) if len(p) == 3 else ""


def ficha(lic):
    """Campos de busca da aba Processos (2.3.23), tirados do licenciamento. CPF de pessoa física fica de fora:
    só CNPJ (14 dígitos) entra na busca."""
    lic = lic or {}
    c = lic.get("caracteristica") or {}
    env = lic.get("envolvidos") or {}
    ocup = [{"div": ((o.get("cnae") or {}).get("divisao") or "").strip(), "tipo": (o.get("ocupacao") or "").lower(),
             "cnae": " ".join(((o.get("cnae") or {}).get("descricao") or "").split())[:90]}
            for o in c.get("ocupacoes") or []]
    docs = {(x.get("cpfCnpj") or "") for x in (env.get("proprietarios") or []) + (env.get("estabelecimentos") or [])}
    fantasia = {(x.get("nomeFantasia") or "").strip() for x in (env.get("estabelecimentos") or []) + (env.get("proprietarios") or [])}
    loc = lic.get("localizacao") or {}
    alt = max(float(c.get("alturaDescendente") or 0), float(c.get("alturaAscendente") or 0))
    # ponto do mapa da aba (28/10/2026): o que o RT marcou no mapa; sem ele, o do endereço
    lat, lng = loc.get("latitudeMapa"), loc.get("longitudeMapa")
    if lat is None or lng is None:
        lat, lng = loc.get("latitudeEndereco"), loc.get("longitudeEndereco")
    return {"ocupacoes": ocup, "area": c.get("areaConstruida"), "altura": round(alt, 2),
            "populacao": c.get("populacaoTotal"), "pavimentos": (c.get("pavimAcimaSolo") or 0) + (c.get("pavimAbaixoSolo") or 0),
            "situacao_ed": (c.get("edificacao") or "").replace("_", " ").lower(),
            "cnpj": sorted(d for d in docs if len(d) == 14), "fantasia": sorted(f for f in fantasia if f)[:3],
            "rt": sorted({(x.get("nome") or "").strip() for x in env.get("rts") or [] if x.get("nome")}),
            "bairro": (loc.get("bairro") or "").strip(), "criado": _data_sol(lic.get("dataCriacao")),
            "geo": [round(float(lat), 6), round(float(lng), 6)] if lat is not None and lng is not None else None}


def resumo_do(lic, marcos, historico):
    r = mc.com_historico(mc.resumir(marcos), historico, None)
    ult = r["analises"][-1] if r["analises"] else {}
    return dict(ficha(lic), protocolo=r["protocolo"], analises=len(r["analises"]),
                ultima={"data": ult.get("data", ""), "resultado": ult.get("resultado", ""),
                        "quem": ult.get("responsavel", "")} if ult else None,
                cias=[a["arquivo"] for a in r["analises"] if a["resultado"] == "CIA" and a["arquivo"]],
                recursos=len(r["recursos"]), id_analise=(lic or {}).get("idAnaliseTecnica"))


def refazer_resumos():
    """Recalcula o resumo de cada processo a partir de proc/<id>.json, sem consultar o SOL (campo novo no índice)."""
    estado = _ler(ESTADO, {})
    n = 0
    for k, e in estado.items():
        d = _ler(os.path.join(BASE, "proc", k + ".json"), None)
        if d:
            e["resumo"] = resumo_do(d.get("licenciamento"), d.get("marcos") or [], d.get("historico") or {})
            n += 1
    _gravar(ESTADO, estado)
    return n


def coletar(s, k, linha):
    pid = linha["id"]
    lic = s.json("%s/%s" % (sc.LICENCIAMENTO, pid))
    marcos = s.json("%s/%s/marcos" % (sc.LICENCIAMENTO, pid)) or []
    try:
        historico = s.json("%s/%s" % (sc.HISTORICO, pid)) or {}
    except RuntimeError:  # processo sem histórico de recurso pode responder 404
        historico = {}
    try:  # laudos, PRPCI e vistoria (o licenciamentoDTO de dentro repete o licenciamento: não guarda)
        info = s.json("%s/%s" % (INFORMACOES, pid)) or {}
        info.pop("licenciamentoDTO", None)
    except RuntimeError:
        info = None
    _gravar(os.path.join(BASE, "proc", k + ".json"),
            {"coletado_em": agora(), "licenciamento": lic, "marcos": marcos, "historico": historico, "informacoes": info})
    return resumo_do(lic, marcos, historico)


def baixar_cias(s, ids):
    feitas = 0
    for a in ids:
        txt = os.path.join(BASE, "cia", "%s.txt" % a)
        if os.path.exists(txt):
            continue
        dados = s.pdf(a)
        if not dados.startswith(b"%PDF"):
            raise RuntimeError("arquivo %s não é PDF" % a)
        os.makedirs(os.path.dirname(txt), exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            tmp.write(dados)
            tmp.flush()
            subprocess.run(["pdftotext", "-layout", tmp.name, txt + ".tmp"], check=True, timeout=120)
        os.replace(txt + ".tmp", txt)
        feitas += 1
    return feitas


# ------------------------------------------------------------------ 3b. retratos (IA local, 17/11/2026)

RETRATOS = os.path.join(BASE, "retratos")
RETRATAR = {"NCA", "AGUARDANDO_CIENCIA"}  # CIA lançada e o RT ainda não reenviou: a planta é a que foi analisada


def retratar(s, k, d=None):
    """Guarda o processo como estava na última CIA: plantas ativas, documentos dos envolvidos, o JSON do
    licenciamento e o texto da CIA, em retratos/<id>/<arquivo da CIA>/. Quando a análise seguinte sair (CA = tudo
    cumprido; CIA = o REITERO diz o que não foi), o par vira item da bateria da IA local com a planta certa, de
    qualquer analista da seção (pedido do Átila em 17/11/2026, coleta ampla com o aval da chefia). Só prancha
    incluída até o dia da CIA; a que o RT já trocou fica registrada em meta.json. Devolve quantos arquivos baixou."""
    import documentos
    d = d or _ler(os.path.join(BASE, "proc", k + ".json"), {})
    lic = d.get("licenciamento") or {}
    r = resumo_do(lic, d.get("marcos") or [], d.get("historico") or {})
    ult = r.get("ultima") or {}
    if lic.get("situacao") in RETRATAR and r["cias"] and ult.get("resultado") == "CIA":
        cia, dia = r["cias"][-1], ult["data"]
        pasta = os.path.join(RETRATOS, k, str(cia))
    elif ult.get("resultado") == "CA" and os.path.isdir(os.path.join(RETRATOS, k)):
        # fecha o par: a CIA anterior foi retratada e esta análise aprovou — a planta corrigida é a de agora
        cia, dia = "CA-%s" % ult.get("data"), ult.get("data")
        pasta = os.path.join(RETRATOS, k, cia)
    else:
        return 0
    meta = _ler(os.path.join(pasta, "meta.json"), {})
    if meta.get("completo"):
        return 0
    os.makedirs(os.path.join(pasta, "plantas"), exist_ok=True)
    feitos, trocadas, falhas = 0, [], []
    for e in lic.get("elemGraficos") or []:
        a = e.get("arquivo") or {}
        if e.get("situacao") != "ATIVO" or not a.get("id"):
            continue
        incl = time.strftime("%Y-%m-%d", time.localtime((e.get("dthInclusao") or 0) / 1000))
        if incl > dia:
            trocadas.append({"id": a["id"], "tipo": e.get("tipo"), "incluida": incl})
            continue
        nome = re.sub(r"[^\w.\- ]+", "_", a.get("nomeArquivo") or "prancha.pdf")
        arq = os.path.join(pasta, "plantas", "%s-%s-%s" % (e.get("tipo") or "OUTRO", a["id"], nome))
        if os.path.exists(arq):
            continue
        try:
            dados = s.pdf(a["id"])
            if not dados.startswith(b"%PDF"):
                raise RuntimeError("não é PDF")
            with open(arq + ".parte", "wb") as fh:
                fh.write(dados)
            os.replace(arq + ".parte", arq)
            feitos += 1
        except (RuntimeError, OSError) as x:
            falhas.append("prancha %s: %s" % (a["id"], str(x)[:80]))
    n, f2 = documentos.baixar(pasta, lic, s.pdf)
    feitos += n
    falhas += f2
    _gravar(os.path.join(pasta, "licenciamento.json"), d)
    txt = os.path.join(BASE, "cia", "%s.txt" % cia)
    if ult.get("resultado") == "CIA" and os.path.exists(txt):
        shutil.copyfile(txt, os.path.join(pasta, "cia.txt"))
    _gravar(os.path.join(pasta, "meta.json"), {
        "id": k, "numero": lic.get("numero"), "cia": cia, "data_cia": dia, "analista": ult.get("quem"),
        "resultado": ult.get("resultado"),
        "analise": r["analises"], "situacao": lic.get("situacao"), "retratado_em": agora(),
        "plantas_trocadas": trocadas, "falhas": falhas, "completo": not falhas})
    return feitos


def retratar_todos(limite=None):
    """Passada única (e de recuperação): retrata todos os processos da base em NCA/aguardando ciência."""
    s = Sessao()
    estado = _ler(ESTADO, {})
    ks = [k for k, v in estado.items() if (v.get("situacao") in RETRATAR)]
    ks = ks[:limite] if limite else ks
    tot = 0
    for i, k in enumerate(ks, 1):
        try:
            tot += retratar(s, k)
        except (RuntimeError, OSError, ValueError, KeyError) as e:
            print("  %s: %s" % (k, str(e)[:150]))
        if i % 25 == 0:
            print("  retratos: %d de %d processos, %d arquivos" % (i, len(ks), tot))
            sys.stdout.flush()
    print("Retratos: %d processos, %d arquivos baixados." % (len(ks), tot))
    return 0


# ------------------------------------------------------------------ 4. índice

def _guerra():
    """Nome completo do SOL → nome de guerra da escala ("CASSIO LUIZ BRITO" → "Sgt Brito"), pela regra do
    distribuicao.nome_conhecido. Quem não é da seção fica com o nome completo (pedido do Átila, 17/10/2026)."""
    import distribuicao
    nomes = list((_ler(os.path.expanduser("~/sseg-escala/escala.json"), {}).get("horas") or {}).keys())
    feitos = {}

    def f(completo):
        if not completo or not nomes:
            return ""
        if completo not in feitos:
            n = distribuicao.nome_conhecido(completo, nomes)
            if n not in nomes:
                # dois nomes de guerra no mesmo nome ("SERGIO PATRICK CARDOZO PENA": Sgt Sérgio, não Sd Patrick, que é
                # o Patrick José de Almeida): vale a palavra que vem primeiro no nome completo
                pal = distribuicao._norm(completo).split()
                cand = [(pal.index(distribuicao._norm(k).split()[-1]), k) for k in nomes
                        if distribuicao._norm(k).split() and distribuicao._norm(k).split()[-1] in pal]
                n = min(cand)[1] if len(cand) > 1 else ""
            feitos[completo] = n
        return feitos[completo]
    return f


def gerar_indice(lista=None, estado=None):
    lista = lista if lista is not None else _ler(LISTA, {})
    estado = estado if estado is not None else _ler(ESTADO, {})
    guerra = _guerra()
    linhas = []
    for k, l in lista.items():
        if not l.get("presente"):
            continue
        r = (estado.get(k) or {}).get("resumo") or {}
        linhas.append({"id": l["id"], "numero": l["numero"], "situacao": l["situacao"], "cidade": l["cidade"],
                       "razao": l["razao"], "endereco": l.get("endereco", ""), "mudou_em": l.get("mudou_em", ""),
                       "anterior": l.get("anterior", ""),
                       **{c: r.get(c) for c in ("ocupacoes", "area", "altura", "populacao", "pavimentos", "situacao_ed",
                                                "cnpj", "fantasia", "rt", "bairro", "criado", "geo")},
                       "desde": l.get("desde", ""), "vivo": l["situacao"] not in ENCERRADAS,
                       "protocolo": r.get("protocolo", ""), "analises": r.get("analises"),
                       "ultima": dict(r["ultima"], guerra=guerra(r["ultima"].get("quem"))) if r.get("ultima") else None, "recursos": r.get("recursos"), "id_analise": r.get("id_analise"),
                       "cias": len(r.get("cias") or []), "coletado_em": (estado.get(k) or {}).get("coletado_em", "")})
    linhas.sort(key=lambda x: x["numero"], reverse=True)
    meta = _ler(os.path.join(BASE, "rodada.json"), {})
    _gravar(INDICE, {"gerado_em": agora(), "rodada": meta, "total": len(linhas),
                     "vivos": sum(1 for x in linhas if x["vivo"]), "processos": linhas})
    return len(linhas)


# ------------------------------------------------------------------ rodada

# ------------------------------------------------------------------ 5. pastas dos processos

def _quando(t):
    """'2026-10-28 12:20' → segundos (0 sem data)."""
    try:
        return time.mktime(time.strptime(t, "%Y-%m-%d %H:%M"))
    except (TypeError, ValueError):
        return 0


def preencher_pastas(raiz=None):
    """Marcos e histórico de recurso da base em cada pasta de sseg/processos/ e o marcos-resumo.json. Só grava o
    que mudou; sem gatilho de recurso (o cartão no Quadro continua com o sol_caixa.py). Devolve as pastas mudadas."""
    raiz = raiz or sc.PROCESSOS
    por_codigo = {l["numero"]: k for k, l in _ler(LISTA, {}).items() if l.get("numero")}
    feitas = 0
    for codigo in sorted(os.listdir(raiz)) if os.path.isdir(raiz) else []:
        pasta, k = os.path.join(raiz, codigo), por_codigo.get(codigo)
        if not k or not os.path.isdir(pasta):
            continue
        d = _ler(os.path.join(BASE, "proc", k + ".json"), None)
        if not d or not d.get("marcos"):
            continue
        try:  # o sol_caixa.py leu depois da base: fica o dele
            mais_novo = os.path.getmtime(os.path.join(pasta, mc.ARQUIVO)) >= _quando(d.get("coletado_em"))
        except OSError:
            mais_novo = False
        mudou = False
        for nome, dados in () if mais_novo else ((mc.ARQUIVO, d["marcos"]), (mc.HISTORICO, d.get("historico"))):
            arq = os.path.join(pasta, nome)
            if not dados or _ler(arq, None) == dados:
                continue
            with open(arq, "w", encoding="utf-8") as fh:
                json.dump(dados, fh, ensure_ascii=False)
            mudou = True
        if mudou:
            mc.resumir_pasta(pasta)
            feitas += 1
        pre_analise_antes_da_caixa(pasta, codigo, k, d)
    return feitas


def pre_analise_antes_da_caixa(pasta, codigo, k, d):
    """Distribuído e ainda não concluído (distribuicao.json sem "concluido"), sem o api-<ID>.json da caixa: grava
    base-api-<ID>.json com o licenciamento da base e roda a pré-análise (pre_analise.py, sem modelo). Quando o
    processo chega à caixa, o sol_caixa.py baixa o api-<ID>.json, que passa a valer."""
    import glob
    import pre_analise
    dist = _ler(os.path.join(pasta, "distribuicao.json"), None)
    if not dist or dist.get("concluido") or glob.glob(os.path.join(pasta, "api-*.json")) or not d.get("licenciamento"):
        return
    arq = os.path.join(pasta, "base-api-%s.json" % k)
    if _ler(arq, None) != d["licenciamento"]:
        with open(arq, "w", encoding="utf-8") as fh:
            json.dump(d["licenciamento"], fh, ensure_ascii=False)
    pre_analise.PROCESSOS = os.path.dirname(pasta)
    sit, txt = pre_analise.pre_analisar(codigo)
    if sit != "em-dia":
        print("  pré-análise antes da caixa %s: %s %s" % (codigo, sit, txt))


def rodar(completo=False, limite=None):
    import fcntl  # só no servidor: o testar.py importa este arquivo no Windows
    os.makedirs(BASE, exist_ok=True)
    trava = open(os.path.join(BASE, ".rodando"), "w")
    try:
        fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Outra rodada da base já está em andamento.")
        return 1
    inicio = time.time()
    meta = {"inicio": agora(), "modo": "completo" if completo else "normal", "fim": "", "resultado": "em andamento"}
    _gravar(os.path.join(BASE, "rodada.json"), meta)
    s = None
    estado = _ler(ESTADO, {})
    feitos = erros = cias = retratados = 0
    try:
        s = Sessao()
        itens, total = listar(s)
        lista, mud = guardar_lista(itens)
        print("Lista: %d processos (%s no SOL): %d novos, %d mudaram de situação, %d sumiram."
              % (len(itens), total, mud["novos"], mud["mudaram"], mud["sumiram"]))
        fila = a_coletar(lista, estado, completo)
        if limite:
            fila = fila[:limite]
        print("A consultar: %d processo(s)." % len(fila))
        seguidos = 0
        for i, k in enumerate(fila, 1):
            l = lista[k]
            try:
                r = coletar(s, k, l)
                estado[k] = {"situacao": l["situacao"], "coletado_em": agora(), "resumo": r}
                seguidos = 0
                feitos += 1
            except (RuntimeError, ValueError, KeyError, OSError) as e:
                e0 = estado.get(k) or {}
                estado[k] = dict(e0, erro=str(e)[:200], erros=e0.get("erros", 0) + 1)
                erros += 1
                seguidos += 1
                print("  %s: %s" % (l["numero"] or k, str(e)[:200]))
                if seguidos >= MAX_ERROS_SEGUIDOS:
                    raise SystemExit("%d processos seguidos falharam: o SOL pode estar fora. O que veio está salvo." % seguidos)
                continue
            try:
                cias += baixar_cias(s, r["cias"])
            except (RuntimeError, OSError, subprocess.SubprocessError) as e:
                print("  %s: CIA não lida (%s)" % (l["numero"], str(e)[:150]))
            try:  # o processo como estava na CIA, para a bateria da IA local
                retratados += retratar(s, k)
            except (RuntimeError, OSError, ValueError, KeyError) as e:
                print("  %s: retrato não feito (%s)" % (l["numero"], str(e)[:150]))
            if i % 50 == 0:
                _gravar(ESTADO, estado)
                if i % 500 == 0:  # a aba Processos vê o andamento sem esperar o fim da rodada
                    gerar_indice(lista, estado)
                gasto = time.time() - inicio
                print("  %d de %d (%d min; faltam ~%d min)" % (i, len(fila), gasto // 60, gasto / i * (len(fila) - i) // 60))
                sys.stdout.flush()
        meta["resultado"] = "concluída"
        return 0
    except SystemExit as e:
        meta["resultado"] = "parou: %s" % e
        print(e)
        return 2
    finally:
        _gravar(ESTADO, estado)
        meta.update(fim=agora(), detalhes=feitos, erros=erros, cias=cias, retratos=retratados,
                    consultas=s.consultas if s else 0, minutos=round((time.time() - inicio) / 60, 1))
        _gravar(os.path.join(BASE, "rodada.json"), meta)
        n = gerar_indice(estado=estado)
        print("Rodada %s: %d detalhe(s), %d erro(s), %d CIA(s), %d consultas, %.1f min. Índice: %d processos."
              % (meta["resultado"], feitos, erros, cias, meta["consultas"], meta["minutos"], n))
        try:
            print("Pastas com Marcos atualizados: %d." % preencher_pastas())
        except OSError as e:
            print("Pastas: %s" % e)
        try:
            import sol_banco
            sol_banco.main()  # monta o banco e já deixa pronto o cache da aba Notificações
        except Exception as e:  # o banco é derivado: falhar aqui não pode estragar a rodada
            print("Banco: %s" % e)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--completo", action="store_true", help="consulta todos os processos da lista")
    ap.add_argument("--indice", action="store_true", help="só refaz o indice.json")
    ap.add_argument("--resumos", action="store_true", help="recalcula os resumos dos proc/*.json (sem SOL) e o índice")
    ap.add_argument("--limite", type=int, help="no máximo N detalhes nesta rodada")
    ap.add_argument("--pastas", action="store_true", help="só copia os Marcos da base para as pastas dos processos")
    ap.add_argument("--retratos", action="store_true", help="retrata todos os processos em NCA/aguardando ciência "
                                                               "(passada única; a rodada normal já retrata os que mudam)")
    a = ap.parse_args()
    if a.retratos:
        import fcntl
        trava = open(os.path.join(BASE, ".rodando"), "w")
        try:
            fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("Outra rodada da base já está em andamento.")
            return 1
        return retratar_todos(a.limite)
    if a.pastas:
        print("Pastas com Marcos atualizados: %d." % preencher_pastas())
        return 0
    if a.resumos:
        print("Resumos refeitos: %d." % refazer_resumos())
        a.indice = True
    if a.indice:
        print("Índice: %d processos." % gerar_indice())
        return 0
    return rodar(a.completo, a.limite)


if __name__ == "__main__":
    sys.exit(main())
