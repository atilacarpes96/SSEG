#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sincronizar.py — processos entre o PC e o servidor, nos dois sentidos, por SSH. Nada passa
pelo GitHub.

Sobe o que mudou no PC (como o `enviar`, em todos os processos) e desce o que está mais novo no
servidor: memorial, JSON, CIA e o registro processos/<código>.md. Vale a mesma lista do
`enviar.py` (ENVIA): planta nunca vai, e nunca vem.

COMO DECIDE (por arquivo, comparando com a última sincronização, guardada em
sseg/processos/.sincronizacao.json no clone do PC):
  - só o PC mudou ........... sobe
  - só o servidor mudou ..... desce
  - os dois mudaram ......... CONFLITO, resolvido sozinho (04/11/2026, pedido do Átila): fica o lado que contém tudo
                              o que o outro tem (só acrescentou); senão o gravado por último. A versão que sai fica
                              guardada em sseg/processos/substituidos-sinc/. Gravados com menos de 1 min de diferença e
                              com mudança dos dois lados: o analista escolhe (PC, servidor ou deixar)
  - apagado de um lado ...... não apaga do outro (apagar não se propaga)

O mesmo arquivo roda nos dois lados: no PC (comandos abaixo) e no servidor, chamado pelo SSH
com `remoto-listar`, `remoto-receber` e `remoto-entregar` — os arquivos vão num pacote tar
pelo próprio SSH, sem nome de arquivo na linha de comando.

USO (no PC)
  python sseg.py sincronizar --pasta "<print ppci>" [--simular] [--json] [--escolhas escolhas.json]
  python sseg.py trazer      --pasta "<print ppci>"     # só desce
"""

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import enviar  # noqa: E402 — a lista do que pode sair do PC é uma só

CODIGO = re.compile(r"^A\d{8}[A-Z]{2}\d{3}$")
PROC_CLONE = os.path.normpath(os.path.join(AQUI, "..", "processos"))  # registro <código>.md e a base
BASE = os.path.join(PROC_CLONE, ".sincronizacao.json")
SCRIPT_REMOTO = "SSEG/sseg/scripts/porta.py"  # a porta filtra pelo analista da chave (2.2.0)
SEM_JANELA = 0x08000000 if os.name == "nt" else 0

FALTA_SSH = """Falta a ligação com o servidor neste PC ({motivo}).
No SSEG.exe: Configuração → Servidor → "Pedir acesso", mande o código ao administrador e,
quando ele liberar, "Testar conexão"."""


# --------------------------------------------------------------------- comum aos dois lados

def chave_valida(k):
    """'<código>/<arquivo da lista>' ou '<código>.md' (registro). Barra caminho fora da pasta e arquivo escondido
    (".analise-xxxx.json" é o temporário do analise_registro.py: subiu ao servidor em 20/10/2026)."""
    if "/" in k:
        cod, nome = k.split("/", 1)
        return (bool(CODIGO.match(cod)) and nome not in ("", ".", "..") and not nome.startswith(".") and not re.search(r"[\\/:]", nome)
                and enviar.selecionar([nome])[0] == [nome])
    return k.endswith(".md") and bool(CODIGO.match(k[:-3]))


def _sha(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 16), b""):
            h.update(bloco)
    return h.hexdigest()


def manifesto(raiz_codigos, raiz_registro):
    """{chave: sha256}. Processos em <raiz_codigos>/<código>/, registros em <raiz_registro>/<código>.md."""
    m = {}
    if os.path.isdir(raiz_codigos):
        for cod in os.listdir(raiz_codigos):
            d = os.path.join(raiz_codigos, cod)
            if CODIGO.match(cod) and os.path.isdir(d):
                for n in os.listdir(d):
                    k = cod + "/" + n
                    if os.path.isfile(os.path.join(d, n)) and chave_valida(k):
                        m[k] = _sha(os.path.join(d, n))
    if os.path.isdir(raiz_registro):
        for n in os.listdir(raiz_registro):
            if os.path.isfile(os.path.join(raiz_registro, n)) and chave_valida(n):
                m[n] = _sha(os.path.join(raiz_registro, n))
    return m


def empacotar(arquivos):
    """{chave: caminho} → bytes de um tar."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for k, caminho in sorted(arquivos.items()):
            tar.add(caminho, arcname=k, recursive=False)
    return buf.getvalue()


def desempacotar(dados, destino_de, presos=None):
    """Grava cada arquivo do tar em destino_de(chave). Chave inválida, ou destino None, é ignorada. Devolve as gravadas.
    Arquivo aberto em outro programa (Windows: PDF aberto no leitor não deixa trocar) não derruba o resto: vai para
    `presos` e fica como estava; a próxima sincronização tenta de novo (relato de 20/10/2026, memorial SOL aberto)."""
    import time
    feitas = []
    with tarfile.open(fileobj=io.BytesIO(dados), mode="r") as tar:
        for mb in tar.getmembers():
            if not mb.isfile() or not chave_valida(mb.name):
                continue
            alvo = destino_de(mb.name)
            if not alvo:  # a porta do servidor recusa o que não é do analista
                continue
            os.makedirs(os.path.dirname(alvo), exist_ok=True)
            tmp = alvo + ".sseg-tmp"
            with tar.extractfile(mb) as src, open(tmp, "wb") as dst:
                dst.write(src.read())
            for tentativa in range(4):  # o leitor às vezes solta o arquivo em instantes
                try:
                    os.replace(tmp, alvo)
                    break
                except PermissionError:
                    time.sleep(0.5)
            else:
                os.remove(tmp)
                if presos is None:
                    raise PermissionError("arquivo aberto em outro programa: %s" % alvo)
                presos.append(mb.name)
                continue
            os.utime(alvo, (mb.mtime, mb.mtime))
            feitas.append(mb.name)
    return feitas


# ------------------------------------------------------------------- lado do servidor

RAIZ_SERVIDOR = PROC_CLONE  # no servidor, ~/SSEG/sseg/processos guarda as duas coisas


def _no_servidor(k):
    return os.path.join(RAIZ_SERVIDOR, *k.split("/"))


def remoto(acao):
    if acao == "remoto-listar":
        sys.stdout.write(json.dumps(manifesto(RAIZ_SERVIDOR, RAIZ_SERVIDOR)))
    elif acao == "remoto-receber":
        print(json.dumps(desempacotar(sys.stdin.buffer.read(), _no_servidor)))
    elif acao == "remoto-entregar":
        pedidas = [k for k in json.loads(sys.stdin.read()) if chave_valida(k) and os.path.isfile(_no_servidor(k))]
        sys.stdout.buffer.write(empacotar({k: _no_servidor(k) for k in pedidas}))


# ------------------------------------------------------------------------ lado do PC

class Servidor:
    """Transporte por SSH. O teste troca por um que chama `remoto` direto numa pasta."""

    def __init__(self, host):
        self.host = host

    def _ssh(self, acao, entrada=b""):
        p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", self.host,
                            "python3 %s %s" % (SCRIPT_REMOTO, acao)], input=entrada, capture_output=True,
                           timeout=600, creationflags=SEM_JANELA)
        if p.returncode == 255:
            raise RuntimeError(FALTA_SSH.format(motivo="o servidor não aceitou a conexão: "
                                                + p.stderr.decode("utf-8", "replace").strip()[-160:]))
        if p.returncode and SCRIPT_REMOTO.endswith("porta.py") and b"No such file" in p.stderr:
            return self._ssh_antigo(acao, entrada)  # servidor ainda sem a porta (antes do git pull de lá)
        if p.returncode:
            raise RuntimeError("Erro no servidor: " + p.stderr.decode("utf-8", "replace").strip()[-400:])
        return p.stdout

    def _ssh_antigo(self, acao, entrada):
        p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", self.host,
                            "python3 SSEG/sseg/scripts/sincronizar.py " + acao], input=entrada, capture_output=True,
                           timeout=600, creationflags=SEM_JANELA)
        if p.returncode:
            raise RuntimeError("Erro no servidor: " + p.stderr.decode("utf-8", "replace").strip()[-400:])
        return p.stdout

    def listar(self):
        return json.loads(self._ssh("remoto-listar") or b"{}")

    def receber(self, dados):
        return json.loads(self._ssh("remoto-receber", dados) or b"[]")

    def entregar(self, chaves):
        return self._ssh("remoto-entregar", json.dumps(chaves).encode("utf-8"))


def conferir_ssh(host):
    """Mensagem do que falta, ou None. Só olha o PC (não conecta)."""
    if host != "sseg-servidor":
        return None
    cfg = os.path.join(os.path.expanduser("~"), ".ssh", "config")
    try:
        texto = open(cfg, encoding="utf-8", errors="replace").read()
    except OSError:
        return FALTA_SSH.format(motivo="não há ~/.ssh/config")
    if not re.search(r"^\s*Host\s+(.*\s)?sseg-servidor(\s|$)", texto, re.M | re.I):
        return FALTA_SSH.format(motivo="o apelido sseg-servidor não está em ~/.ssh/config")
    return None


def _ler_base():
    try:
        with open(BASE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _gravar_base(base):
    os.makedirs(os.path.dirname(BASE), exist_ok=True)
    with open(BASE, "w", encoding="utf-8") as fh:
        json.dump(base, fh, ensure_ascii=False, indent=1, sort_keys=True)


# Arquivos que ninguém edita à mão: saem do SOL, da planilha ou de script (2.6.3). Mudou dos dois lados = duas
# leituras do mesmo SOL; vale a do servidor, sem perguntar. Antes isso virava conflito, e o conflito segurava o
# Atualizar inteiro (nada descia até o analista escolher).
GERADO = re.compile(r"^(sol-caixa|marcos|marcos-resumo|historico|facts|pre-analise|distribuicao|ct|recurso)\.(json|txt)$"
                    r"|^(anterior-)?api-\d+\.json$|^cia-(\d+|ultima)\.(pdf|txt)$|^memorial SOL \d+\.(pdf|txt)$|^licenciamento \d+\.json$")


def gerado(k):
    return bool(GERADO.match(k.rsplit("/", 1)[-1]))


def comparar(local, remoto_m, base):
    """Plano de três vias: {sobe, desce, conflito, apagado_pc, apagado_servidor, iguais}."""
    p = {"sobe": [], "desce": [], "conflito": [], "apagado_pc": [], "apagado_servidor": [], "iguais": 0}
    for k in sorted(set(local) | set(remoto_m)):
        L, R, B = local.get(k), remoto_m.get(k), base.get(k)
        if L == R:
            p["iguais"] += 1
        elif L is None:
            p["apagado_pc" if R == B else "desce"].append(k)
        elif R is None:
            p["apagado_servidor" if L == B else "sobe"].append(k)
        elif R == B:
            p["sobe"].append(k)
        elif L == B or gerado(k):
            p["desce"].append(k)
        else:
            p["conflito"].append(k)
    return p


def _no_pc(pasta_ppci):
    def caminho(k):
        if "/" in k:
            cod, nome = k.split("/", 1)
            return os.path.join(pasta_ppci, cod, nome)
        return os.path.join(PROC_CLONE, k)
    return caminho


def planejar(pasta_ppci, servidor, auto=True):
    local = manifesto(pasta_ppci, PROC_CLONE)
    plano = comparar(local, servidor.listar(), _ler_base())
    if auto and plano["conflito"]:
        _resolver(pasta_ppci, servidor, plano)
    return plano


# ---- Conflito resolvido sozinho (04/11/2026, pedido do Átila: "geralmente vai ser o mais novo"). Primeiro vê se um
# lado só acrescentou ao outro (conversa.jsonl, exigência nova na análise): esse fica e nada se perde. Senão fica o
# gravado por último. Gravados quase juntos (< 1 min) com mudança dos dois lados: não há como saber, vai ao analista.

def _contem(a, b):
    """True se tudo o que há em b também está em a (a só acrescentou)."""
    if isinstance(a, dict) and isinstance(b, dict):
        return all(k in a and _contem(a[k], v) for k, v in b.items())
    if isinstance(a, list) and isinstance(b, list):
        if all(isinstance(x, dict) and "id" in x for x in a + b):
            da = {x["id"]: x for x in a}
            return all(x["id"] in da and _contem(da[x["id"]], x) for x in b)
        return len(b) <= len(a) and all(_contem(x, y) for x, y in zip(a, b))
    return a == b


def decidir(nome, pc, srv, t_pc, t_srv):
    """('pc' | 'servidor' | '', motivo) para um conflito, com os bytes e a hora de gravação de cada lado."""
    if nome.endswith(".json"):
        try:
            a, b = json.loads(pc.decode("utf-8")), json.loads(srv.decode("utf-8"))
            if _contem(a, b):
                return "pc", "o do PC tem tudo o que o do servidor tem, e mais"
            if _contem(b, a):
                return "servidor", "o do servidor tem tudo o que o do PC tem, e mais"
        except (ValueError, UnicodeDecodeError):
            pass
    elif nome.endswith((".md", ".txt", ".jsonl")):
        la = pc.decode("utf-8", "replace").splitlines()
        lb = srv.decode("utf-8", "replace").splitlines()
        if la[:len(lb)] == lb or set(lb) <= set(la):
            return "pc", "o do PC só acrescentou ao do servidor"
        if lb[:len(la)] == la or set(la) <= set(lb):
            return "servidor", "o do servidor só acrescentou ao do PC"
    if abs(t_pc - t_srv) < 60:
        return "", "gravados quase juntos, com mudança dos dois lados"
    return ("pc", "o do PC é o mais novo") if t_pc > t_srv else ("servidor", "o do servidor é o mais novo")


# 30/11/2026 (Átila: "informações não podem ser escritas por cima"): o analise.json mudado nos dois lados não fica
# mais com "o mais novo". A conversa nova no PC zerou a análise e apagou no servidor os rascunhos gravados ali.
JUNTAR_JSON = ("analise.json",)


def _ident(x):
    return x.get("quando") or x.get("id")


def _juntar(novo, velho):
    """Junta dois valores de JSON: chave de um lado só fica; valor simples diferente fica o do lado mais novo; lista de
    itens com "id" vira a união (mesmo id com "quando" diferente são dois itens: o do lado velho ganha id novo)."""
    if isinstance(novo, dict) and isinstance(velho, dict):
        out = {k: (_juntar(v, velho[k]) if k in velho else v) for k, v in novo.items()}
        out.update({k: v for k, v in velho.items() if k not in novo})
        return out
    if isinstance(novo, list) and isinstance(velho, list):
        if novo + velho and all(isinstance(x, dict) and "id" in x for x in novo + velho):
            out = [dict(x) for x in novo]
            pos = {x["id"]: i for i, x in enumerate(out)}
            for x in velho:
                i = pos.get(x["id"])
                if i is None:
                    pos[x["id"]] = len(out)
                    out.append(x)
                elif _ident(out[i]) == _ident(x) or not (out[i].get("quando") and x.get("quando")):
                    out[i] = _juntar(out[i], x)
                else:  # outro item com o mesmo número
                    pref = str(x["id"]).rstrip("0123456789")
                    n = max([int(str(y["id"])[len(pref):]) for y in out
                             if str(y["id"]).startswith(pref) and str(y["id"])[len(pref):].isdigit()] + [0])
                    y = dict(x, id="%s%d" % (pref, n + 1))
                    pos[y["id"]] = len(out)
                    out.append(y)
            return out
        if all(not isinstance(x, (dict, list)) for x in novo + velho):
            return novo + [x for x in velho if x not in novo]
    return novo


def juntar_json(pc, srv, pc_mais_novo):
    """Bytes do JSON dos dois lados juntos, sem perder nada; o que está em "removidos" (apagado de propósito) não volta."""
    a, b = json.loads(pc.decode("utf-8")), json.loads(srv.decode("utf-8"))
    d = _juntar(a, b) if pc_mais_novo else _juntar(b, a)
    fora = set(d.get("removidos") or [])
    for k, v in list(d.items()):
        if isinstance(v, list) and v and all(isinstance(x, dict) and "id" in x for x in v):
            d[k] = [x for x in v if "%s|%s" % (k, _ident(x)) not in fora]
    return json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8")


def juntar_jsonl(pc, srv):
    """Linhas dos dois lados, sem repetir, em ordem de "em" (hora em que foi gravada); a ordem de cada lado se mantém."""
    vistas, linhas = set(), []
    for i, l in enumerate(pc.decode("utf-8", "replace").splitlines() + srv.decode("utf-8", "replace").splitlines()):
        if l.strip() and l not in vistas:
            vistas.add(l)
            try:
                em = json.loads(l).get("em") or ""
            except (ValueError, AttributeError):
                em = ""
            linhas.append((em, i, l))
    return ("\n".join(l for _e, _i, l in sorted(linhas)) + "\n").encode("utf-8")


def _resolver(pasta_ppci, servidor, plano, guardar=False):
    """Passa a sobe/desce os conflitos que dá para decidir (plano["auto"] = {chave: {lado, motivo}}). `guardar`
    (na hora de aplicar) copia a versão que sai para sseg/processos/substituidos-sinc/<data-hora>/."""
    import time
    no_pc, auto = _no_pc(pasta_ppci), {}
    try:
        with tarfile.open(fileobj=io.BytesIO(servidor.entregar(plano["conflito"])), mode="r") as tar:
            remotos = {mb.name: (mb.mtime, tar.extractfile(mb).read()) for mb in tar.getmembers() if mb.isfile()}
    except (RuntimeError, OSError, tarfile.TarError):
        return plano
    pasta_bak = os.path.join(PROC_CLONE, "substituidos-sinc", time.strftime("%Y%m%d-%H%M%S"))
    for k in list(plano["conflito"]):
        if k not in remotos or not os.path.isfile(no_pc(k)):
            continue
        with open(no_pc(k), "rb") as fh:
            b_pc = fh.read()
        t_srv, b_srv = remotos[k]
        lado, motivo = decidir(k, b_pc, b_srv, int(os.path.getmtime(no_pc(k))), int(t_srv))
        junto = None
        if k.endswith(".jsonl") and not motivo.endswith("acrescentou ao do servidor") and not motivo.endswith("acrescentou ao do PC"):
            # conversa continuada nos dois PCs (2.8.13): junta as linhas dos dois lados pela hora ("em"), sem perder nada
            junto, lado, motivo = juntar_jsonl(b_pc, b_srv), "pc", "juntei as mensagens dos dois lados"
        if k.split("/")[-1] in JUNTAR_JSON and "tem tudo" not in motivo:
            try:
                junto = juntar_json(b_pc, b_srv, int(os.path.getmtime(no_pc(k))) >= int(t_srv))
                lado, motivo = "pc", "juntei os dois lados (nada se perde)"
            except (ValueError, UnicodeDecodeError):
                pass
        if not lado:
            continue
        if junto is not None and guardar:
            with open(no_pc(k), "wb") as fh:
                fh.write(junto)
        if guardar:
            alvo = os.path.join(pasta_bak, ("servidor-" if lado == "pc" else "pc-") + k.replace("/", "__"))
            os.makedirs(pasta_bak, exist_ok=True)
            with open(alvo, "wb") as fh:
                fh.write(b_srv if lado == "pc" else b_pc)
        plano["conflito"].remove(k)
        plano["sobe" if lado == "pc" else "desce"].append(k)
        auto[k] = {"lado": lado, "motivo": motivo}
    if auto:
        plano["auto"] = auto
    return plano


def aplicar(pasta_ppci, servidor, escolhas=None, so_descer=False):
    """Executa o plano. escolhas = {chave em conflito: 'pc' | 'servidor' | 'deixar'}."""
    escolhas = escolhas or {}
    base = _ler_base()
    local = manifesto(pasta_ppci, PROC_CLONE)
    plano = comparar(local, servidor.listar(), base)
    fixos = {k: v for k, v in escolhas.items() if v in ("pc", "servidor", "deixar")}
    abertos = [k for k in plano["conflito"] if k not in fixos]
    if abertos:  # o que o analista não escolheu, decide sozinho (e guarda a versão que sai)
        p2 = _resolver(pasta_ppci, servidor, dict(plano, conflito=list(abertos), sobe=[], desce=[]), guardar=True)
        for k, a in (p2.get("auto") or {}).items():
            if not (so_descer and a["lado"] == "pc"):
                escolhas[k] = a["lado"]
        plano["auto"] = {k: a for k, a in (p2.get("auto") or {}).items() if k in escolhas}
    no_pc = _no_pc(pasta_ppci)
    sobe = [] if so_descer else plano["sobe"] + [k for k in plano["conflito"] if escolhas.get(k) == "pc"]
    desce = plano["desce"] + [k for k in plano["conflito"] if escolhas.get(k) == "servidor"]
    if sobe:
        servidor.receber(empacotar({k: no_pc(k) for k in sobe}))
    presos = []
    if desce:
        desempacotar(servidor.entregar(desce), no_pc, presos)
    # nova base: o que ficou igual dos dois lados; apagado de um lado mantém a referência antiga
    local, remoto_m = manifesto(pasta_ppci, PROC_CLONE), servidor.listar()
    nova = {k: v for k, v in local.items() if remoto_m.get(k) == v}
    for k in plano["apagado_pc"] + plano["apagado_servidor"]:
        if k in base:
            nova[k] = base[k]
    _gravar_base(nova)
    resto = [k for k in plano["conflito"] if escolhas.get(k) not in ("pc", "servidor")]
    return {"subiu": sobe, "desceu": [k for k in desce if k not in presos], "conflito_pendente": resto, "presos": presos,
            "auto": plano.get("auto") or {}}


# ---- O que muda num conflito (2.7.7, pedido do Átila em 30/10/2026): qual lado é o mais novo e o que difere, para o
# analista saber qual escolher. Só lê: a cópia do servidor vem num tar para a memória e nada é gravado.

def _curto(v, n=70):
    t = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[:n - 1] + "…"


def _diff_json(a, b, caminho="", saida=None, limite=12):
    """Diferenças entre o JSON do PC (a) e o do servidor (b), em frases curtas. Lista de objetos com "id" casa pelo id."""
    saida = [] if saida is None else saida
    if len(saida) >= limite or a == b:
        return saida
    if isinstance(a, dict) and isinstance(b, dict):
        for k in list(a) + [k for k in b if k not in a]:
            if len(saida) >= limite:
                break
            c = caminho + "." + k if caminho else k
            if k not in b:
                saida.append("só no PC: %s = %s" % (c, _curto(a[k])))
            elif k not in a:
                saida.append("só no servidor: %s = %s" % (c, _curto(b[k])))
            else:
                _diff_json(a[k], b[k], c, saida, limite)
        return saida
    if isinstance(a, list) and isinstance(b, list):
        if all(isinstance(x, dict) and "id" in x for x in a + b):
            da, db = {x["id"]: x for x in a}, {x["id"]: x for x in b}
            for i in list(da) + [i for i in db if i not in da]:
                c = "%s[%s]" % (caminho, i)
                if i not in db:
                    saida.append("só no PC: %s %s" % (c, _curto(da[i].get("texto") or da[i].get("final") or da[i])))
                elif i not in da:
                    saida.append("só no servidor: %s %s" % (c, _curto(db[i].get("texto") or db[i].get("final") or db[i])))
                else:
                    _diff_json(da[i], db[i], c, saida, limite)
            return saida
        if len(a) != len(b):
            saida.append("%s: %d item(ns) no PC, %d no servidor" % (caminho or "lista", len(a), len(b)))
            return saida
        for i, (x, y) in enumerate(zip(a, b)):
            _diff_json(x, y, "%s[%d]" % (caminho, i), saida, limite)
        return saida
    saida.append("%s: PC %s · servidor %s" % (caminho or "valor", _curto(a, 45), _curto(b, 45)))
    return saida


def diferencas(nome, pc, srv):
    """O que muda do arquivo do PC para o do servidor (bytes dos dois)."""
    if nome.endswith(".json"):
        try:
            d = _diff_json(json.loads(pc.decode("utf-8")), json.loads(srv.decode("utf-8")))
            return d or ["mesmo conteúdo; só a formatação difere"]
        except (ValueError, UnicodeDecodeError):
            pass
    if nome.endswith((".md", ".txt", ".json")):
        import difflib
        la = pc.decode("utf-8", "replace").splitlines()
        lb = srv.decode("utf-8", "replace").splitlines()
        so_pc = [l for l in difflib.ndiff(la, lb) if l.startswith("- ")]
        so_srv = [l for l in difflib.ndiff(la, lb) if l.startswith("+ ")]
        linhas = ["%d linha(s) só no PC, %d só no servidor" % (len(so_pc), len(so_srv))]
        linhas += ["só no PC: " + _curto(l[2:]) for l in so_pc[:5] if l[2:].strip()]
        linhas += ["só no servidor: " + _curto(l[2:]) for l in so_srv[:5] if l[2:].strip()]
        return linhas
    return ["arquivo binário: PC %d bytes, servidor %d bytes" % (len(pc), len(srv))]


def detalhar(pasta_ppci, servidor, chaves):
    """{chave: {pc: mtime, servidor: mtime, mais_novo: 'pc'|'servidor'|'', mudancas: [...]}} para os conflitos."""
    no_pc, r = _no_pc(pasta_ppci), {}
    with tarfile.open(fileobj=io.BytesIO(servidor.entregar(chaves)), mode="r") as tar:
        remotos = {mb.name: (mb.mtime, tar.extractfile(mb).read()) for mb in tar.getmembers() if mb.isfile()}
    for k in chaves:
        if k not in remotos or not os.path.isfile(no_pc(k)):
            continue
        t_srv, b_srv = remotos[k]
        t_pc = int(os.path.getmtime(no_pc(k)))
        with open(no_pc(k), "rb") as fh:
            b_pc = fh.read()
        mais = "" if abs(t_pc - t_srv) < 60 else ("pc" if t_pc > t_srv else "servidor")
        r[k] = {"pc": t_pc, "servidor": int(t_srv), "mais_novo": mais, "mudancas": diferencas(k, b_pc, b_srv)}
    return r


def texto_plano(p):
    linhas = ["sobe para o servidor: %d · desce para o PC: %d · iguais: %d"
              % (len(p["sobe"]), len(p["desce"]), p["iguais"])]
    for rot, ch in (("sobe", "sobe"), ("desce", "desce"), ("CONFLITO (mudou dos dois lados)", "conflito")):
        for k in p[ch]:
            linhas.append("  %s  %s" % (rot, k))
    for k, a in (p.get("auto") or {}).items():
        linhas.append("  (mudou dos dois lados: fica o do %s, %s)  %s" % ("PC" if a["lado"] == "pc" else "servidor", a["motivo"], k))
    if p["apagado_pc"]:
        linhas.append("  apagado no PC, fica no servidor: " + ", ".join(p["apagado_pc"]))
    return "\n".join(linhas)


def args_parser(sp_sinc, sp_trazer):
    for sp in (sp_sinc, sp_trazer):
        sp.add_argument("--pasta", help="pasta print ppci (padrão: a de sseg/processos/local.json)")
        sp.add_argument("--servidor", help="host ssh (padrão: SSEG_SERVIDOR ou sseg-servidor)")
    sp_sinc.add_argument("--simular", action="store_true", help="só mostra o plano")
    sp_sinc.add_argument("--json", action="store_true", help="plano em JSON (para o SSEG.exe)")
    sp_sinc.add_argument("--escolhas", help="JSON {chave: pc|servidor|deixar} para os conflitos")


def principal(args, so_descer=False):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pasta = args.pasta
    if not pasta:
        try:
            pasta = json.load(open(os.path.join(PROC_CLONE, "local.json"), encoding="utf-8"))["print_ppci"]
        except (OSError, ValueError, KeyError):
            raise SystemExit("Informe --pasta (a pasta print ppci) ou rode \"Criar / conferir pastas\" no programa SSEG.")
    host = args.servidor or os.environ.get("SSEG_SERVIDOR") or "sseg-servidor"
    falta = conferir_ssh(host)
    if falta:
        raise SystemExit(falta)
    srv = Servidor(host)
    try:
        if getattr(args, "simular", False) or getattr(args, "json", False):
            p = planejar(pasta, srv)
            if args.json and p["conflito"]:
                try:  # detalhe é ajuda: se falhar, a tela de escolha continua como antes
                    p["detalhes"] = detalhar(pasta, srv, p["conflito"])
                except (RuntimeError, OSError, tarfile.TarError) as e:
                    p["detalhes_erro"] = str(e)[:200]
            print(json.dumps(p, ensure_ascii=False) if args.json else texto_plano(p))
            return
        escolhas = json.load(open(args.escolhas, encoding="utf-8")) if getattr(args, "escolhas", None) else {}
        r = aplicar(pasta, srv, escolhas, so_descer)
    except RuntimeError as e:
        raise SystemExit(str(e))
    print("subiu %d, desceu %d" % (len(r["subiu"]), len(r["desceu"])))
    for k in r["desceu"]:
        print("  ↓ " + k)
    for k in r["subiu"]:
        print("  ↑ " + k)
    for k, a in (r.get("auto") or {}).items():
        print("  = %s: mudou dos dois lados, ficou o do %s (%s; o outro guardado em processos/substituidos-sinc)"
              % (k, "PC" if a["lado"] == "pc" else "servidor", a["motivo"]))
    for k in r.get("presos") or []:
        print("  ! não atualizei %s: está aberto em outro programa (feche o arquivo; a próxima sincronização traz)" % k)
    if r["conflito_pendente"]:
        print("conflito sem escolha (nada sobrescrito): " + ", ".join(r["conflito_pendente"]))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].startswith("remoto-"):
        remoto(sys.argv[1])
