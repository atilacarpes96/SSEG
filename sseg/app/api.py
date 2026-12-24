# -*- coding: utf-8 -*-
"""
api.py — a ponte da interface HTML (SSEG.exe 2.0, pywebview) com a lógica que já existia.

Cada método público é chamado pelo JavaScript (window.pywebview.api.<nome>) numa thread própria
e devolve dados simples (dict, list, str). Nada de regra nova aqui: tudo vem dos módulos da 1.x
(instalar, git_sinc, claude_local, busca, gasto, relato) e das funções de sseg_app.
O quadro da 1.x virou "Detalhes": log() manda a linha para a tela e guarda para o Reportar bug.
"""

import base64
import json
import gzip
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
import zipfile

import acesso
import busca
import chrome_devtools
import chat
import claude_local
import espelho
import gasto
import git_sinc
import instalacao
import instalar
import processo
import relato
import sol_aba
import sseg_app as base

CODIGO = re.compile(r"^A\d{8}[A-Z]{2}\d{3}$")


# ---- cards do Início (2.1.13): estado de cada processo na caixa do analista
REGRAS_CARD = {
    "fila": "Na fila: atribuído, ainda sem distribuição",
    "caixa": "Na caixa: distribuído e sem conclusão",
    "vence": "Na caixa, vence em até N dias (ou já venceu)",
    "fora_prazo": "Fora do prazo: na caixa e o prazo já venceu (concluído não conta: saiu das mãos do CBM)",
    "ct": "CT marcada ou pendente: a minuta ainda sem Finalizado (planilha de CT)",
    "ct_chefia": "CT feita, aguardando a chefia finalizar",
    "recurso": "Recurso para redigir: a minuta ainda sem Finalizado (planilha de recursos)",
    "recurso_chefia": "Recurso redigido, aguardando a chefia decidir e finalizar",
    "meta": "Meta da semana: concluídos desde segunda",
}
CORES_CARD = ["laranja", "azul", "verde", "vermelho", "roxo", "amarelo", "cinza"]
CARDS_PADRAO = [
    {"id": "caixa", "nome": "Na caixa", "cor": "laranja", "regra": "caixa", "dias": 7},
    {"id": "vence", "nome": "Vencem em 3 dias", "cor": "vermelho", "regra": "vence", "dias": 3},
    {"id": "fila", "nome": "Na fila", "cor": "cinza", "regra": "fila", "dias": 7},
    {"id": "fora_prazo", "nome": "Fora do prazo", "cor": "vermelho", "regra": "fora_prazo", "dias": 30},
    {"id": "ct", "nome": "CT marcadas", "cor": "roxo", "regra": "ct", "dias": 7},
    {"id": "ct_chefia", "nome": "CT com a chefia", "cor": "cinza", "regra": "ct_chefia", "dias": 7},
    {"id": "recurso", "nome": "Recursos", "cor": "azul", "regra": "recurso", "dias": 7},
    {"id": "recurso_chefia", "nome": "Recursos com a chefia", "cor": "cinza", "regra": "recurso_chefia", "dias": 7},
    {"id": "meta", "nome": "Meta da semana", "cor": "amarelo", "regra": "meta", "dias": 7},
]


def _tem_servidor():
    """Este PC tem o apelido sseg-servidor no ~/.ssh/config (o mesmo teste do sincronizar.py, sem conectar)."""
    try:
        texto = open(os.path.join(os.path.expanduser("~"), ".ssh", "config"), encoding="utf-8", errors="replace").read()
    except OSError:
        return False
    return bool(re.search(r"^\s*Host\s+(.*\s)?sseg-servidor(\s|$)", texto, re.M | re.I))


def _preparo(p, arqs):
    """2.16.0: o que já está pronto antes de abrir (etiqueta da lista): {"palpites": verde/ambar/vermelho/sem, "pre"}.
    Só lê o palpites.json; a validade (CIA nova) quem confere é o quadro azul ao abrir."""
    nomes = {os.path.basename(a) for a in arqs}
    out = {"pre": "pre-analise.txt" in nomes, "reanalise": "cia-ultima.txt" in nomes}
    itens = _ler(os.path.join(p, "palpites.json")).get("itens") or [] if "palpites.json" in nomes else []
    if itens:
        c = {"verde": 0, "ambar": 0, "vermelho": 0, "sem": 0}
        for it in itens:
            k = (it.get("rotulo") or {}).get("classe") if it.get("estado") == "pronto" else None
            c[k if k in c else "sem"] += 1
        out["palpites"] = c
    return out


def _ler(caminho):
    try:
        with open(caminho, encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def estado_caixa(dist, reg, prazo=10, hoje=None):
    """Planilha (distribuicao.json) manda; o marcado à mão (analise.json) só preenche o que ela não tem.
    estado: fila (atribuído, sem distribuição) · caixa (distribuído, sem conclusão) · concluido · sem
    (nenhum dado). Prazo = distribuído + `prazo` dias corridos."""
    import datetime
    hoje = hoje or datetime.date.today()
    g = lambda k: (dist.get(k) or reg.get(k) or "")
    fonte = "planilha" if dist.get("codigo") else ("manual" if any(reg.get(k) for k in ("distribuido", "concluido")) else "")
    e = {"distribuido": g("distribuido"), "concluido": g("concluido"), "resultado": g("resultado"), "protocolo": dist.get("protocolo", ""),
         "tipo": dist.get("tipo", ""), "ct": reg.get("ct", ""), "fonte": fonte, "vence": "", "dias": None, "no_prazo": None,
         "linha": dist.get("linha")}
    if e["distribuido"]:
        d0 = datetime.date.fromisoformat(e["distribuido"])
        e["vence"] = (d0 + datetime.timedelta(days=prazo)).isoformat()
        fim = datetime.date.fromisoformat(e["concluido"]) if e["concluido"] else hoje
        e["dias"] = (fim - d0).days
        e["no_prazo"] = e["dias"] <= prazo
    e["estado"] = "concluido" if e["concluido"] else "caixa" if e["distribuido"] else "fila" if dist.get("codigo") else "sem"
    return e


def _n_analise(tipo):
    """Nº da análise pelo tipo da planilha: "ANÁLISE" = 1, "2º" = 2…; 0 se não der para ler."""
    if re.match(r"^\s*AN[AÁ]LISE\s*$", tipo or "", re.I):
        return 1
    m = re.match(r"^\s*(\d+)", tipo or "")
    return int(m.group(1)) if m else 0


def _tipo_reanalise(e, e2, mr):
    """2.8.12: a planilha dá como concluído e a caixa do SOL o tem de novo = reanálise antes de a linha nova
    entrar na planilha; é a análise seguinte (A00026160AA002 aparecia como 1ª sendo a 2ª, 04/11/2026).
    Não pelo nº dos Marcos: ele conta cada "Distribuição de análise técnica", redistribuição inclusive.
    2.20.7: vale também para a página do processo (A00046913AA002 aparecia "1ª análise" sendo a 2ª).
    2.20.7: também quando a linha da planilha nem tem conclusão: na caixa com N análises já concluídas no SOL
    (Marcos), a atual é no mínimo a N+1."""
    n = _n_analise(e.get("tipo"))
    if e2["estado"] != "caixa" or not n:
        return e2
    feitas = len(mr.get("analises") or [])
    novo = max(n, feitas) + 1 if e["estado"] == "concluido" else max(n, feitas + 1)
    return dict(e2, tipo="%dº" % novo) if novo != n else e2


def _saiu_da_caixa(e, pasta, eu=""):
    """2.5.1: o processo estava na caixa e o servidor viu que saiu (CA ou CIA lançados no SOL): sol-caixa.json ganha
    saiu_em e os Marcos dão o resultado. A planilha, quando atualizar, manda por cima (ela já traz o concluído)."""
    if e["estado"] not in ("caixa", "sem", "concluido"):  # "sem": redistribuído a mim fora da planilha (2.7.11)
        return e
    saiu = _caixa_minha(_ler(os.path.join(pasta, "sol-caixa.json")), eu).get("saiu_em")
    if not saiu:
        return e
    if e["estado"] == "concluido":
        if saiu <= (e["concluido"] or ""):
            return e
        # 2.8.9 (relato do Átila, 03/11/2026): reanálise distribuída e concluída no mesmo dia, antes da planilha do dia
        # seguinte. A linha da planilha é da análise anterior (concluída em julho) e o processo não contava na meta.
        # Vale a saída do SOL; a distribuição dessa análise a planilha ainda não tem.
        e = dict(e, distribuido="", vence="", dias=None, no_prazo=None)
    ultima = max(_ler(os.path.join(pasta, "marcos-resumo.json")).get("analises") or [{}], key=lambda a: a.get("data") or "")
    res = ultima.get("resultado") if (ultima.get("data") or "") >= e["distribuido"] else ""
    e.update(estado="concluido", concluido=saiu, resultado=res if res in ("CA", "CIA") else "", fonte="sol")
    try:
        import datetime
        e["dias"] = (datetime.date.fromisoformat(saiu) - datetime.date.fromisoformat(e["distribuido"])).days
    except ValueError:
        pass
    return e


def sol_caixa_buscar(aba, id_analise, sol_lancar):
    """A análise técnica no SOL (GET /analise-tecnica/<id>), pelo módulo do clone."""
    return sol_lancar.sc.buscar(aba, "%s/%s" % (sol_lancar.sc.API, id_analise))


def _ultima_palavra(nome):
    import unicodedata
    s = unicodedata.normalize("NFKD", str(nome or "")).encode("ascii", "ignore").decode().lower().split()
    return s[-1] if s else ""


def _e_meu(dist, eu):
    """O processo é do analista deste PC? (2.6.10, pedido do Átila: o PPCI atribuído a um analista aparece só para ele.)
    Vale o analista da planilha (distribuicao.json); sem planilha, ou sem o nome deste PC, conta como meu."""
    dono = dist.get("analista") or ""
    return not dono or not eu or _ultima_palavra(dono) == _ultima_palavra(eu)


def _caixa_minha(sc, eu):
    """(2.18.6, 02/12/2026) sol-caixa.json com "leitor" de outro analista: a leitura foi a caixa DELE, no PC dele, e subiu
    pelo sincronizar. Para a minha lista vale como se não houvesse leitura (fica só a identificação: razão, área...)."""
    if sc.get("leitor") and eu and _ultima_palavra(sc["leitor"]) != _ultima_palavra(eu):
        return {k: v for k, v in sc.items() if k not in ("lido_em", "saiu_em")}
    return sc


def _dist_minha(dist, eu, sc, ultima_leitura):
    """2.7.8: processo de outro analista (pela planilha) que o SOL passou para a minha caixa — caso de 30/10/2026, PPCI
    redistribuído com o analista fora. A caixa lida mais recente manda: o processo é meu e a linha da planilha, que é do
    outro, não conta (nem o prazo dela). Devolve (distribuição a usar, é meu)."""
    if _e_meu(dist, eu):
        return dist, True
    if sc.get("lido_em") and sc.get("lido_em") == ultima_leitura and not sc.get("saiu_em"):
        # 2.13.6 (relato do Átila, 17/11/2026: reanálises do Sgt Magalhães redistribuídas a ele saíam sem prazo e a
        # planilha dava 15/11 e 19/11): linha ainda aberta é esta mesma análise, que só mudou de mãos — vale a data
        # de distribuição dela, e o prazo é o da planilha. Linha concluída é a análise anterior do outro: não conta.
        return (dict(dist), True) if dist.get("distribuido") and not dist.get("concluido") else ({}, True)
    # 2.7.11: saiu da minha caixa (concluí) depois da distribuição do outro — continua meu, para descer como concluído
    if sc.get("saiu_em") and (sc.get("lido_em") or "") >= (dist.get("distribuido") or ""):
        return {}, True
    return dist, False


def _na_caixa_do_sol(e, sc, ultima_leitura):
    """2.6.3: a caixa do SOL manda sobre a planilha. A planilha entra uma vez por dia (7h47); a caixa do SOL é lida a
    cada Atualizar (no servidor ou no Chrome deste PC) e grava sol-caixa.json em cada processo dela. Processo da
    leitura mais recente (lido_em = a última data lida neste PC), sem saiu_em, está na caixa, mesmo que a planilha ainda
    não o tenha distribuído ou o dê como concluído antes dessa leitura. Sem a distribuição da planilha, o prazo fica em
    branco até ela chegar. Caso de 20/10/2026: quatro processos distribuídos no dia 19 sumiram do Início."""
    lido = sc.get("lido_em") or ""
    if not lido or sc.get("saiu_em") or lido != ultima_leitura or e["estado"] == "caixa":
        return e
    if e["estado"] == "concluido" and lido <= (e["concluido"] or ""):
        return e
    return dict(e, estado="caixa", fonte="sol", distribuido="", concluido="", resultado="", vence="", dias=None, no_prazo=None)


_IDENT = {}  # caminho do api-<ID>.json → (mtime, dados): ler 30 KB por pasta a cada atualização da tabela pesa


def identificacao(pasta, nomes, dist):
    """Razão social, ocupação predominante, área e dias em análise, como na caixa do SOL (2.3.8).
    Fonte: sol-caixa.json (caixa do SOL lida no servidor) > api-<ID>.json > distribuicao.json."""
    import datetime
    sc = _ler(os.path.join(pasta, "sol-caixa.json"))
    out = {"razao": sc.get("razao_social") or "", "ocupacao": sc.get("ocupacao") or "",
           "area": sc.get("area"), "dias_sol": None}
    if sc.get("dias_analise") is not None and sc.get("lido_em"):
        try:  # o SOL contou na leitura; somam-se os dias desde então
            out["dias_sol"] = sc["dias_analise"] + (datetime.date.today() - datetime.date.fromisoformat(sc["lido_em"])).days
        except ValueError:
            pass
    if not (out["razao"] and out["ocupacao"] and out["area"]):
        apis = [n for n in nomes if n.startswith("api-") and n.endswith(".json")]
        if apis:
            arq = os.path.join(pasta, sorted(apis)[-1])
            try:
                mt = os.path.getmtime(arq)
                if _IDENT.get(arq, (None,))[0] != mt:
                    d = _ler(arq)
                    est = ((d.get("envolvidos") or {}).get("estabelecimentos") or [{}])[0] or {}
                    car = d.get("caracteristica") or {}
                    pred = [o for o in car.get("ocupacoes") or [] if (o.get("ocupacao") or "") == "PREDOMINANTE"]
                    cn = (pred[0].get("cnae") or {}) if pred else {}
                    _IDENT[arq] = (mt, {"razao": est.get("razaoSocial") or "",
                                        "ocupacao": " - ".join(x for x in (cn.get("divisao"), cn.get("descricao")) if x),
                                        "area": car.get("areaConstruida")})
                for k, v in _IDENT[arq][1].items():
                    out[k] = out[k] or v
            except OSError:
                pass
    out["ocupacao"] = out["ocupacao"] or dist.get("ocupacao") or ""
    if not out["area"]:
        try:
            out["area"] = float(dist.get("area") or 0) or None
        except ValueError:
            pass
    return out


class Api:
    def __init__(self):
        self._janela = None
        self._registro = []
        self._dados_git = None
        self._erros_js = []
        self._claude = None
        self._conversas = {}
        self._palpite_rodadas = {}  # código → processo da rodada da IA local (2.9.0)
        self._conf_rodadas = {}     # código → True enquanto a conferência das plantas roda por fora (2.20.15)
        self._fundo_plantas = {}    # código → thread que baixa e lê as pranchas por fora (2.20.15)
        self._trava_conf = threading.Lock()
        self._eventos = []   # últimos eventos do chat (stream-json resumido), para o Reportar bug
        self._hist = {}      # eventos de cada conversa, para a outra tela (celular) montar o chat ao abrir
        self._espelho = None
        self._tunel = None   # SSH de saída até o servidor: o caminho do celular (fase 2)
        self._pasta_web = None
        self._auto_trava = threading.Lock()
        self._antes_da_pagina = None  # lista enquanto a janela do PC não carregou (web_app liga e solta)

    # ---------------------------------------------------------------- infraestrutura
    def _ligar(self, janela):
        self._janela = janela
        self._antes_da_pagina = []
        threading.Thread(target=self._auto_sinc_laco, daemon=True).start()

    # ---------------------------------------------------------------- sincronização automática (2.5.5)
    def _auto_sinc_laco(self):
        """De hora em hora, sem janela: só traz (GitHub e servidor). O envio é quando um processo termina.
        Só o chip pisca de leve. Desliga com "auto_sinc": false no config do SSEG.exe."""
        time.sleep(120)
        while True:
            try:
                self.auto_sincronizar()
            except Exception as e:  # noqa: BLE001 — o laço nunca morre
                self._registro.append("Sincronização automática: " + str(e)[:200])
            time.sleep(3600)

    def auto_sincronizar(self, enviar=False):
        """Uma rodada, sem janela. De hora em hora só TRAZ (GitHub e servidor). `enviar` (quando um processo termina,
        2.5.6) também commita e envia ao GitHub e sobe os processos ao servidor. O que para explica o motivo no
        title do chip."""
        if not self._auto_trava.acquire(blocking=enviar, timeout=300 if enviar else -1):
            return
        try:
            cfg = self._cfg()
            if cfg.get("auto_sinc", True) is False:
                return
            if base.eh_clone(cfg["clone"]):
                self._auto_github(enviar)
            if _tem_servidor():
                self._auto_servidor(enviar)
        finally:
            self._auto_trava.release()

    def _auto_aviso(self, alvo, estado, msg=""):
        self._emitir("autoSinc", alvo, estado, msg)

    def _auto_github(self, enviar):
        clone = self._clone()
        py = instalar.localizar().get("python")
        self._auto_aviso("github", "rodando")
        msg = ""
        try:
            if enviar:
                info = git_sinc.conferir(clone, py)
                if info["atras"] or info["frente"] or info["itens"]:
                    texto = info["mensagem"] or "Atualiza arquivos do SSEG"
                    linhas = git_sinc.sincronizar(clone, "Processo concluído: " + texto, py, "", "")
                else:
                    linhas = []
            else:
                linhas = git_sinc.trazer(clone)
            if linhas:
                self._registro.append("— GitHub (automático) —")
                self._registro.extend(linhas)
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            msg = "parou: " + str(e).strip().splitlines()[0][:200]
            self._registro.append("GitHub (automático) " + msg)
        self._dados_git = None
        self._auto_aviso("github", "fim", msg)

    def _auto_servidor(self, enviar):
        self._auto_aviso("servidor", "rodando")
        msg = ""
        try:
            plano = self.servidor_planejar()
            if plano["conflito"]:
                c = plano["conflito"]  # 2.7.7: diz qual arquivo; a tela do chip mostra o mais novo e o que muda
                msg = "%s mudou%s no PC e no servidor: clique no chip para ver qual é o mais novo e escolher" % (
                    c[0] + (" e mais %d" % (len(c) - 1) if len(c) > 1 else ""), "" if len(c) == 1 else "ram")
            elif enviar and (plano["sobe"] or plano["desce"]):
                linhas = self.servidor_aplicar({})
                self._registro.extend(["— Servidor (automático) —", *linhas])
            elif plano["desce"]:
                self._registro.extend(["— Servidor (automático) —", *self._sseg_py("trazer").strip().splitlines()])
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
            msg = "parou: " + str(e).strip().splitlines()[0][:200]
            self._registro.append("Servidor (automático) " + msg)
        self._auto_aviso("servidor", "fim", msg)

    def _checar_conclusao(self, lista):
        """Processo que terminou (CA ou CIA lançados, ou marcado concluído) dispara o envio: commit e push no GitHub e
        subida dos processos ao servidor. A primeira vez só grava a referência; ela vive ao lado do config."""
        arq = os.path.join(os.path.dirname(base.arquivo_config()), "concluidos-vistos.json")
        agora = sorted(x["codigo"] for x in lista if x["estado"] == "concluido")
        try:
            with open(arq, encoding="utf-8") as fh:
                antes = set(json.load(fh))
        except (OSError, ValueError):
            antes = None
        if antes is not None and set(agora) == antes:
            return
        try:
            with open(arq, "w", encoding="utf-8") as fh:
                json.dump(agora, fh)
        except OSError:
            return
        novos = set(agora) - (antes if antes is not None else set(agora))
        if novos:
            self._registro.append("Concluído: %s — enviando." % ", ".join(sorted(novos)))
            threading.Thread(target=lambda: self.auto_sincronizar(enviar=True), daemon=True).start()

    def _pagina_carregou(self):
        guardado, self._antes_da_pagina = self._antes_da_pagina or [], None
        for js in guardado:
            try:
                self._janela.evaluate_js(js)
            except Exception:  # noqa: BLE001
                pass

    def _emitir(self, funcao, *args):
        """SSEG.<funcao>(args) na janela do PC e em cada tela aberta pelo navegador (espelho)."""
        js = "SSEG.%s(%s)" % (funcao, ", ".join(json.dumps(a, ensure_ascii=False) for a in args))
        if self._janela and self._antes_da_pagina is not None:
            # evaluate_js antes de a página carregar espera por ela até 20 s: era a abertura de 20 s
            # com o espelho ligado (2.2.2). Guarda e manda quando a página carregar.
            self._antes_da_pagina.append(js)
        elif self._janela:
            try:
                self._janela.evaluate_js(js)
            except Exception:  # janela fechando
                pass
        if self._espelho:
            self._espelho.emitir(funcao, args)

    def _log(self, *linhas):
        self._registro.extend(linhas)
        self._emitir("log", list(linhas))

    def _cfg(self):
        cfg = base.ler_config()
        casa = os.path.expanduser("~")
        cfg.setdefault("clone", os.path.join(casa, "Documents", "SSEG"))
        cfg.setdefault("processos", os.path.join(casa, "Desktop", "print ppci"))
        return cfg

    def _clone(self):
        return self._cfg()["clone"]

    def erro_js(self, msg):
        """window.onerror da página: vai para o quadro e, no build, para previa-erros.txt."""
        self._erros_js.append(str(msg))
        self._log("✗ erro na tela: " + str(msg)[:300])

    def registro(self):
        return self._registro[-200:]

    # ---------------------------------------------------------------- início
    def inicio(self):
        cfg = self._cfg()
        try:
            fluxos = claude_local.ler_fluxos(cfg["clone"])
        except (OSError, ValueError, KeyError):
            fluxos = []
        return {"versao": base.VERSAO, "painel": base.PAINEL_URL, "config": cfg, "fluxos": fluxos,
                "primeira_vez": not base.eh_clone(cfg["clone"]) or not os.path.isdir(cfg["processos"]),
                "instalacao": "--instalacao" in sys.argv or not instalacao.rodando_instalado(),
                "continuar": "--instalacao" in sys.argv and instalacao.rodando_instalado()}

    # ---------------------------------------------------------------- instalação (2.2.0)
    def instalacao_passos(self):
        """Os passos da tela Instalação, na ordem. `auto`: o programa faz sozinho; os outros pedem o analista
        (`instrucao` diz o quê, e a tela confere sozinha até o passo ficar ok)."""
        cfg, ins, prog, pas = self._cfg(), instalacao.estado(), self.estado_programas(), self.estado_pastas()
        sem_prog = [i["nome"] for i in prog["itens"] if not i["ok"] and "falta entrar" not in i["nome"]]
        # 2.6.3: esperando o administrador liberar, confere de verdade a cada 20 s — a tela avança sozinha
        esperando = acesso.chave_publica() and acesso.tem_apelido() and not self._cfg().get("servidor_quem")
        agora = time.time()
        if esperando and agora - getattr(self, "_srv_teste_t", 0) > 20:
            self._srv_teste_t = agora
            srv = self.servidor_acesso(True)
        else:
            srv = self.servidor_acesso(False)
        reg = chrome_devtools.registrado()
        reg_ok = bool(reg) and "--autoConnect" in (reg.get("args") or [])
        _porta, depuracao = chrome_devtools.porta_depuracao()
        if srv["quem"]:
            det_srv = "Conectado como %s." % srv["quem"]["analista"]
        elif srv["chave"] and srv["apelido"]:
            det_srv = ("O código de acesso já foi gerado. Falta o administrador autorizar: mande o código a ele e "
                       "clique em Testar conexão.")
        else:
            det_srv = "Guarda os seus processos e prepara a caixa. Peça o acesso ao administrador."
        return [
            {"id": "programa", "auto": True, "titulo": "SSEG instalado neste PC", "ok": ins["aberto_daqui"] and ins["atalho_mesa"],
             "detalhe": "Em %s, com atalho na Área de Trabalho e no Menu Iniciar." % ins["pasta"]
             if ins["frozen"] else "Rodando pelo .py (desenvolvimento).", "acao": "Instalar e reabrir"},
            {"id": "programas", "auto": True, "titulo": "Git, Python, Poppler, Node.js e Claude Code",
             "ok": not sem_prog, "detalhe": "Falta: " + ", ".join(sem_prog) if sem_prog else "Tudo instalado.",
             "acao": "Instalar o que falta"},
            {"id": "pastas", "auto": True, "titulo": "Pasta do SSEG e pasta dos processos", "ok": pas["ok"],
             "detalhe": "%s e %s" % (pas["clone"], pas["processos"]), "acao": "Criar"},
            {"id": "chrome_registro", "auto": True, "titulo": "Chrome ligado ao Claude Code", "ok": reg_ok,
             "detalhe": "Registrado." if reg_ok else "O Claude vai ler o SOL pelo Chrome que você já usa.",
             "acao": "Registrar"},
            {"id": "claude", "titulo": "Entrar no Claude Code", "ok": prog["logado"],
             "detalhe": "Logado." if prog["logado"] else "Com a sua conta do Claude, pelo navegador, uma vez.",
             "instrucao": "Vai abrir uma janela com um link. Entre com a sua conta do Claude no navegador; esta tela avança sozinha.",
             "acao": "Entrar"},
            {"id": "analista", "titulo": "Quem é você", "ok": bool(cfg.get("analista")),
             "detalhe": cfg.get("analista") or "O nome como está na escala.",
             "instrucao": "Escolha o seu nome na lista.", "acao": "Escolher"},
            self._passo_chrome(depuracao),
            {"id": "servidor", "titulo": "Servidor (opcional)", "ok": bool(srv["quem"]), "opcional": True,
             "chave": bool(srv["chave"] and srv["apelido"]), "detalhe": det_srv,
             "instrucao": "Pedir acesso gera uma mensagem pronta; mande ao administrador (o botão abre o WhatsApp). "
                          "Quando ele liberar, esta tela percebe sozinha.",
             "acao": "Testar conexão" if srv["chave"] and srv["apelido"] else "Pedir acesso"},
        ]

    def _passo_chrome(self, depuracao):
        """Liberar o Chrome para o Claude (2.6.3): antes de mandar ao chrome://inspect, confere se há Chrome e se ele é
        novo o bastante — no Chrome antigo a opção não existe e o analista ficava perdido (Sgt Magalhães, 20/10/2026)."""
        p = {"id": "chrome_debug", "titulo": "Liberar o Chrome para o Claude", "ok": depuracao, "modo": "inspect",
             "endereco": chrome_devtools.INSPECT,
             "detalhe": "Ligado: o SSEG lê a sua caixa do SOL e o Claude lê o SOL pelo seu Chrome." if depuracao else
             "Uma vez só: deixar o SSEG e o Claude lerem o SOL no Chrome em que você entra.",
             "instrucao": "1. Clique no botão: abre o Chrome (o endereço já fica copiado).\n"
                          "2. Se a página não abrir sozinha, clique na barra de endereço do Chrome, cole (Ctrl+V) e aperte Enter.\n"
                          "3. Marque a caixa \"Allow remote debugging\" (Permitir depuração remota) e deixe a aba aberta.\n"
                          "Esta tela avança sozinha. Depois, quando o Chrome perguntar \"Permitir\", clique em Permitir.",
             "acao": "Abrir no Chrome"}
        if depuracao or os.name != "nt":
            return p
        v = chrome_devtools.versao_chrome()
        if not chrome_devtools.chrome_exe():
            p.update(titulo="Instalar o Google Chrome", modo="baixar", detalhe="O SSEG lê o SOL pelo Google Chrome, e ele não está neste PC.",
                     instrucao="Clique no botão: abre a página do Chrome. Baixe, instale e abra o Chrome. Esta tela avança sozinha.",
                     acao="Baixar o Chrome")
        elif v and v < chrome_devtools.CHROME_MINIMO:
            p.update(titulo="Atualizar o Chrome", modo="atualizar",
                     detalhe="O Chrome deste PC é a versão %d; o SSEG precisa da %d ou mais nova." % (v, chrome_devtools.CHROME_MINIMO),
                     instrucao="1. Clique no botão: abre a tela \"Sobre o Google Chrome\", que procura a atualização sozinha.\n"
                               "2. Quando aparecer \"Reiniciar\", clique (as abas voltam abertas).\n"
                               "Se a página não abrir, cole o endereço (já copiado) na barra do Chrome. Se o Chrome disser que "
                               "a atualização é bloqueada pelo administrador do PC, clique em Reportar ao Claude.",
                     acao="Atualizar o Chrome", endereco="chrome://settings/help")
        return p

    def chrome_abrir_passo(self, modo):
        """Botão do passo do Chrome: abre a página certa e deixa o endereço copiado (o Chrome às vezes não abre
        endereço chrome:// vindo de outro programa, e o analista cola)."""
        if modo == "baixar":
            webbrowser.open("https://www.google.com/chrome/")
            return
        endereco = "chrome://settings/help" if modo == "atualizar" else chrome_devtools.INSPECT
        try:
            self.copiar(endereco)
        except (OSError, subprocess.SubprocessError):
            pass
        chrome_devtools.abrir_inspect(endereco)
        self._log("Abri %s no Chrome (o endereço está copiado: se não abriu, cole na barra de endereço)." % endereco)

    def instalacao_programa(self):
        """Copia o .exe para a pasta de programas, cria os atalhos e reabre de lá (esta janela fecha)."""
        destino = instalacao.instalar(lambda l: self._log(l))
        if destino and not instalacao.rodando_instalado():
            instalacao.reabrir_instalado(base.ambiente_limpo())
            self._log("Abrindo o SSEG instalado; esta janela fecha. O arquivo baixado pode ir para a lixeira.")
            if self._janela:
                threading.Timer(1.5, self._janela.destroy).start()
            return {"reabrindo": True}
        return {"reabrindo": False}

    # ---------------------------------------------------------------- barra de estado
    def estado_programas(self):
        achados = instalar.localizar()
        self._claude = achados.get("claude")
        logado = bool(self._claude) and instalar.claude_logado(self._claude)
        itens, quebrado = [], []
        for chave, nome, _id in instalar.PROGRAMAS:
            ok = bool(achados.get(chave))
            erro = instalar.roda(chave, achados[chave]) if ok else None  # existe, mas roda? (2.3.6)
            if erro:
                quebrado.append(nome + ": " + erro)
            extra = (" — " + erro) if erro else "" if chave != "claude" or not ok else (" (logado)" if logado else " (falta entrar)")
            itens.append({"nome": nome + extra, "ok": ok and not erro and (chave != "claude" or logado)})
        falta = instalar.faltando(achados)
        return {"ok": not falta and not quebrado and logado, "falta": bool(falta), "logado": logado,
                "quebrado": quebrado, "itens": itens}

    def estado_pastas(self):
        cfg = self._cfg()
        clone_ok, proc_ok = base.eh_clone(cfg["clone"]), os.path.isdir(cfg["processos"])
        # operante (2.3.6): o clone tem os scripts e a pasta dos processos aceita gravar
        problemas = []
        if clone_ok and not os.path.isfile(os.path.join(cfg["clone"], "sseg", "scripts", "sseg.py")):
            problemas.append("o clone não tem sseg/scripts/sseg.py")
        if proc_ok:
            teste = os.path.join(cfg["processos"], ".sseg-teste-gravacao")
            try:
                with open(teste, "w") as fh:
                    fh.write("ok")
                os.remove(teste)
            except OSError as e:
                problemas.append("não consigo gravar na pasta dos processos (%s)" % e.strerror)
        if not clone_ok:
            problemas.append("a pasta do SSEG não é um clone do Git")
        if not proc_ok:
            problemas.append("a pasta dos processos não existe")
        return {"ok": not problemas, "clone": cfg["clone"], "processos": cfg["processos"],
                "clone_ok": clone_ok, "processos_ok": proc_ok, "problemas": problemas}

    def estado_servidor(self):
        """Sem conectar: só confere se este PC tem o apelido sseg-servidor no ~/.ssh/config.
        Quem não tem servidor fica neutro, não em alerta."""
        cfg = os.path.join(os.path.expanduser("~"), ".ssh", "config")
        try:
            texto = open(cfg, encoding="utf-8", errors="replace").read()
        except OSError:
            texto = ""
        tem = bool(re.search(r"^\s*Host\s+(.*\s)?sseg-servidor(\s|$)", texto, re.M | re.I))
        return {"configurado": tem}

    def estado_github(self):
        clone = self._clone()
        if not base.eh_clone(clone):
            return {"ok": False, "erro": "A pasta do SSEG não é um clone (Configuração → Pastas)."}
        try:
            d = base.verificar(clone)
        except RuntimeError as e:
            return {"ok": False, "erro": str(e)}
        self._dados_git = d
        return {"ok": not d["atras"] and not d["sujos"] and not d["frente"], **d}

    def versao_nova(self):
        return base.versao_nova_do_programa()

    # ---------------------------------------------------------------- configuração
    def salvar_pastas(self, clone, processos):
        cfg = self._cfg()
        cfg.update({"clone": clone.strip(), "processos": processos.strip()})
        base.gravar_config(cfg)
        return cfg

    def escolher_pasta(self, atual=""):
        import webview
        r = self._janela.create_file_dialog(webview.FOLDER_DIALOG, directory=atual or "")
        return r[0] if r else None

    def criar_pastas(self, clone, processos):
        self.salvar_pastas(clone, processos)
        linhas = base.preparar_pastas(clone.strip(), processos.strip())
        self._log("— Pastas —", *linhas)
        return linhas

    def instalar_tudo(self):
        resto = instalar.instalar(lambda l: self._log(l))
        return {"resto": resto, **self.estado_programas()}

    def entrar_claude(self):
        claude = self._claude or instalar.localizar().get("claude")
        if not claude:
            raise RuntimeError("Instale o Claude Code antes (\"Instalar o que falta\").")
        instalar.abrir_login(claude)
        self._log("Abri a janela de login: entre pelo navegador e depois clique em \"Conferir\".")

    # ---------------------------------------------------------------- conversas e processos
    def prompt(self, fluxo_id, codigo=""):
        f = self._fluxo(fluxo_id)
        return claude_local.montar_prompt(f, codigo)

    def _fluxo(self, fluxo_id):
        for f in claude_local.ler_fluxos(self._clone()):
            if f["id"] == fluxo_id:
                return f
        raise RuntimeError("Tipo de conversa desconhecido: " + fluxo_id)

    def abrir_conversa(self, fluxo_id, codigo=""):
        f = self._fluxo(fluxo_id)
        p = claude_local.montar_prompt(f, codigo)
        claude = self._claude or instalar.localizar().get("claude")
        if not claude:
            raise RuntimeError("Falta o Claude Code (Configuração → Programas).")
        claude_local.iniciar(self._clone(), f, p, claude)
        self._log("— Conversa — %s aberta (%s)." % (f["titulo"], f["modelo_texto"]))

    def processos(self):
        """Pastas de processo (A000…) na pasta dos processos, a mais mexida primeiro. Só lê nomes e datas."""
        raiz = self._cfg()["processos"]
        out = []
        try:
            nomes = [n for n in os.listdir(raiz) if CODIGO.match(n) and os.path.isdir(os.path.join(raiz, n))]
        except OSError:
            return out
        eu = self._cfg().get("analista") or ""
        # 2.18.6: leitura da caixa feita no PC de outro analista (leitor, carimbado pela porta) não é a minha caixa
        caixa_sol = {n: _caixa_minha(_ler(os.path.join(raiz, n, "sol-caixa.json")), eu) for n in nomes}
        ultima = self._ultima_caixa = max([s.get("lido_em") or "" for s in caixa_sol.values()] + [""])
        for n in nomes:
            p = os.path.join(raiz, n)
            arqs = [os.path.join(p, a) for a in os.listdir(p)]
            quando = max([os.path.getmtime(a) for a in arqs] + [os.path.getmtime(p)])
            reg = os.path.join(p, "analise.json")
            dist, meu = _dist_minha(_ler(os.path.join(p, "distribuicao.json")), eu, caixa_sol[n], ultima)
            e = _saiu_da_caixa(estado_caixa(dist, _ler(reg), self._cfg().get("prazo_caixa", 10)), p, eu)
            mr = _ler(os.path.join(p, "marcos-resumo.json"))
            if not e.get("tipo"):  # 2.7.8: fora da planilha (processo de outro analista na minha caixa), o nº vem dos Marcos
                n_an = mr.get("analise")
                e["tipo"] = ("ANÁLISE" if n_an == 1 else "%dº" % n_an) if isinstance(n_an, int) and n_an > 0 else ""
            e2 = _tipo_reanalise(e, _na_caixa_do_sol(e, caixa_sol[n], ultima), mr)
            out.append(dict(e2, meu=meu,
                            **identificacao(p, os.listdir(p), dist),
                            codigo=n, quando=quando, arquivos=len(arqs), analise=os.path.exists(reg),
                            cts=_ler(os.path.join(p, "ct.json")).get("itens") or [],
                            recursos=_ler(os.path.join(p, "recurso.json")).get("itens") or [],
                            cia=any(re.match(r"CIA \d+", os.path.basename(a)) for a in arqs),
                            preparo=_preparo(p, arqs)))
        out.sort(key=lambda x: -x["quando"])
        try:
            self._checar_conclusao(out)
        except Exception:  # noqa: BLE001 — a lista do Início nunca depende do envio
            pass
        return out  # todos: os cards contam tudo; a tabela mostra os 30 primeiros sem filtro

    def processo_pre_analise(self, codigo):
        """Refaz a pré-análise documental deste processo agora, pelo script (sem Claude, uns segundos)."""
        pasta = self._pasta_proc(codigo)
        cfg = self._cfg()
        py = instalar.localizar().get("python")
        script = os.path.join(cfg["clone"], "sseg", "scripts", "pre_analise.py")
        if not py or not os.path.exists(script):
            raise RuntimeError("Falta o Python ou o SSEG nesta pasta (Configuração).")
        if not os.path.isdir(pasta):
            raise RuntimeError("Não há pasta %s na pasta dos processos." % codigo)
        env = {**os.environ, "PYTHONUTF8": "1"}
        pop = instalar.localizar().get("poppler")
        if pop:  # 2.20.14: as lições leem o texto das pranchas; o pdftotext do Git (sem acento) vem antes no PATH
            env["PATH"] = os.path.dirname(pop) + os.pathsep + env.get("PATH", "")
        p = subprocess.run([py, script, codigo, "--forcar", "--pasta", cfg["processos"]], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900, creationflags=base.SEM_JANELA,
                           stdin=subprocess.DEVNULL, env=env)
        saida = (p.stdout or "").strip()
        if p.returncode or " erro " in saida or "sem-json" in saida:
            raise RuntimeError((saida or p.stderr or "a pré-análise não rodou").strip()[-400:])
        self._log("Pré-análise refeita: " + saida)
        return saida

    def processo_memorial(self, codigo):
        """Botão "Memorial SOL" (2.6.4): abre o print do memorial da análise mais recente. Sem print na pasta, gera
        aqui mesmo do JSON do SOL que a pasta tem (memorial_sol.py, PDF pelo Chrome/Edge deste PC)."""
        pasta = self._pasta_proc(codigo)
        num = lambda f: int((re.search(r"memorial SOL (\d+)\.pdf$", f) or [0, 0])[1])  # noqa: E731
        achados = sorted((f for f in os.listdir(pasta) if num(f)), key=num)
        if not achados:
            memorial_sol, = self._scripts_do_clone("memorial_sol")
            feitos = memorial_sol.gerar(pasta)
            achados = [os.path.basename(f) for f in feitos if f.endswith(".pdf")]
            if not achados:
                raise RuntimeError("Não consegui gerar o print do memorial (veja Detalhes).")
            self._log("Print do memorial gerado: " + achados[-1])
        base.abrir(os.path.join(pasta, achados[-1]))
        return achados[-1]

    def processo_congelar(self, codigo, refazer=False):
        """Guarda o memorial como está no SOL agora (memorial N.pdf e licenciamento N.json), no servidor, e traz para este PC.
        Só lê o SOL. Fazer antes de lançar a CIA: depois que o RT corrige, o memorial do SOL já é outro."""
        self._pasta_proc(codigo)
        try:
            r = acesso.chamar_json("sol-congelar", codigo, *(["--refazer"] if refazer else []), timeout=300)
        except RuntimeError as e:
            if "administrador" not in str(e):
                raise
            r = self._snapshot_no_pc("congelar", codigo, refazer=refazer)
        if r.get("ok") and not r.get("no_pc"):
            self._trazer_processo()
        self._log("Memorial congelado %s: %s" % (codigo, ", ".join(r.get("arquivos") or []) or "; ".join(r.get("avisos") or [])))
        return r

    def processo_salvar(self, codigo, resultado="CIA"):
        """Depois de emitir a CIA no SOL: baixa a CIA (CIA N.pdf), confere o memorial congelado e sincroniza tudo com o
        servidor e com a pasta dos prints deste PC. resultado "CA": só confere que o CA saiu e sincroniza."""
        self._pasta_proc(codigo)
        try:
            r = acesso.chamar_json("sol-salvar", codigo, *(["--ca"] if resultado == "CA" else []), timeout=300)
        except RuntimeError as e:
            if "administrador" not in str(e):
                raise
            r = self._snapshot_no_pc("salvar", codigo, resultado=resultado)
        if r.get("ok"):
            self._marcar_concluido(codigo, resultado)
            try:
                if not r.get("no_pc"):
                    self._trazer_processo()
                self.servidor_aplicar({})  # no PC: sobe o memorial e a CIA guardados aqui
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
                r.setdefault("avisos", []).append("sincronização: " + str(e)[:200])
        self._log("Processo salvo %s: %s" % (codigo, ", ".join(r.get("arquivos") or []) or "; ".join(r.get("avisos") or [])))
        return r

    def _snapshot_no_pc(self, acao, codigo, **kw):
        """(2.18.5, relato do Sd Patrick, 02/12/2026) O servidor só congela o memorial e baixa a CIA com a sessão do SOL
        do administrador. Os outros analistas fazem isso aqui, na aba do SOL em que entraram (como a caixa, 2.6.3);
        o Concluir sobe o resultado ao servidor depois."""
        (snap,) = self._scripts_do_clone("sol_snapshot")
        raiz = self._cfg()["processos"]
        pop = instalar.localizar().get("poppler")  # o pdftotext da CIA baixada
        if pop and os.path.dirname(pop) not in os.environ.get("PATH", ""):
            os.environ["PATH"] = os.path.dirname(pop) + os.pathsep + os.environ.get("PATH", "")
        fn = snap.congelar if acao == "congelar" else snap.salvar
        try:
            r = sol_aba.na_aba_logada(lambda aba: fn(codigo, aba=aba, raiz=raiz, **kw))
        except PermissionError:
            r = {"ok": False, "arquivos": [], "avisos": ["o SOL recusou a leitura: a sessão da aba caiu. Entre de novo no SOL e clique outra vez."]}
        except (LookupError, OSError, ValueError, RuntimeError) as e:
            r = {"ok": False, "arquivos": [], "avisos": [str(e)[:300]]}
        r["no_pc"] = True
        return r

    def _marcar_concluido(self, codigo, resultado):
        """2.7.10 (pedido do Átila): o botão vira "Processo concluído". Grava em analise.json a data, CIA/CA e o nº da
        análise (Marcos): quando o processo volta numa análise nova, o nº muda e o botão volta a "Concluir processo"."""
        import datetime
        pasta = self._pasta_proc(codigo)
        reg = self._reg()
        d = reg.ler(pasta)
        d["conclusao"] = {"em": datetime.datetime.now().isoformat(timespec="minutes"), "resultado": resultado,
                          "analise": _ler(os.path.join(pasta, "marcos-resumo.json")).get("analise")}
        reg.gravar(pasta, d)

    def _trazer_processo(self):
        """Desce do servidor o que ele tem de mais novo (não sobe nada)."""
        return self._sseg_py("trazer")

    def processo_situacao(self, codigo, campos):
        """Janela do processo: distribuído, concluído, resultado e CT à mão (quando a planilha não tem)."""
        livres = {k: v for k, v in (campos or {}).items() if k in ("distribuido", "concluido", "resultado", "ct")}
        pasta = self._pasta_proc(codigo)
        try:
            d = self._reg().situacao(pasta, **livres)
        except ValueError as e:
            raise RuntimeError(str(e))
        return estado_caixa(_ler(os.path.join(pasta, "distribuicao.json")), d, self._cfg().get("prazo_caixa", 10))

    def cards(self, lista=None):
        """Cards do Início (2.1.13): sem argumento lê; com a lista, grava. [] volta ao padrão."""
        cfg = self._cfg()
        if lista is not None:
            if not isinstance(lista, list) or len(lista) > 24:
                raise RuntimeError("Lista de cards inválida.")
            limpa = []
            for c in lista:
                if not isinstance(c, dict) or c.get("regra") not in REGRAS_CARD:
                    raise RuntimeError("Card com regra desconhecida.")
                limpa.append({"id": str(c.get("id") or secrets.token_hex(3))[:16], "nome": str(c.get("nome") or "")[:40],
                              "cor": c.get("cor") if c.get("cor") in CORES_CARD else "cinza", "regra": c["regra"],
                              "dias": max(1, min(365, int(c.get("dias") or 7)))})
            if limpa:
                cfg["cards"] = limpa
            else:
                cfg.pop("cards", None)
            base.gravar_config(cfg)
        # card salvo com regra que saiu (aguardando, cia, ca e no_prazo, tiradas na 2.2.2) some sozinho
        salvos = [c for c in cfg.get("cards") or [] if c.get("regra") in REGRAS_CARD]
        return {"cards": salvos or CARDS_PADRAO, "padrao": CARDS_PADRAO, "regras": REGRAS_CARD,
                "cores": CORES_CARD, "prazo": cfg.get("prazo_caixa", 10), **self._meta(cfg)}

    # ---------------------------------------------------------------- analista e escala (2.1.15)
    def _escala(self, forcar=False):
        """escala.json do servidor (horas de cada analista por dia, da planilha Escala Análise), guardado ao
        lado da config. Velho de 6 h, busca de novo por trás e devolve o que tem; só espera a busca se ainda
        não há arquivo ou se `forcar`. Sem servidor neste PC, fica com o que tiver (ou nada)."""
        arq = os.path.join(os.path.dirname(base.arquivo_config()), "escala.json")
        try:
            velho = time.time() - os.path.getmtime(arq) > 6 * 3600
        except OSError:
            velho = None
        tentou = getattr(self, "_escala_tentou", 0)
        if (forcar or (velho is not False and time.time() - tentou > 600)) and _tem_servidor():
            self._escala_tentou = time.time()
            if forcar or velho is None:
                self._buscar_escala(arq)
            else:
                threading.Thread(target=self._buscar_escala, args=(arq,), daemon=True).start()
        return _ler(arq)

    def _buscar_escala(self, arq):
        try:
            d = acesso.chamar_json("escala")  # a porta devolve só a linha do analista (o admin recebe tudo)
            if isinstance(d, dict) and isinstance(d.get("horas"), dict):
                with open(arq + ".tmp", "w", encoding="utf-8") as fh:
                    json.dump(d, fh, ensure_ascii=False)
                os.replace(arq + ".tmp", arq)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            pass

    def _meta(self, cfg):
        """Meta da semana: pela escala (horas de seg. a dom. ÷ 6, meio arredonda para cima, × PPCI por período)
        quando há analista escolhido e a linha dele na escala; senão, o número digitado."""
        import datetime
        ppp = cfg.get("ppci_por_periodo", 2)
        info = {"fonte": "manual", "por_periodo": ppp, "auto": cfg.get("meta_auto", True), "analista": cfg.get("analista", ""),
                "manual": cfg.get("meta_semana", 10)}
        if info["auto"] and info["analista"]:
            esc = self._escala()
            horas = (esc.get("horas") or {}).get(info["analista"])
            if horas is not None:
                hoje = datetime.date.today()
                seg = hoje - datetime.timedelta(days=hoje.weekday())
                h = sum(float(horas.get((seg + datetime.timedelta(days=i)).isoformat(), 0)) for i in range(7))
                per = int(h / 6 + 0.5)
                info.update(fonte="escala", horas=h, periodos=per, gerado=esc.get("gerado", ""))
                return {"meta": per * ppp, "meta_info": info}
            info["sem_escala"] = True
        return {"meta": cfg.get("meta_semana", 10), "meta_info": info}

    def analista(self, nome=None):
        """Quem usa este PC (o nome como está na escala). Sem argumento, só lê; devolve também os nomes da escala."""
        cfg = self._cfg()
        if nome is not None:
            nome = re.sub(r"\s+", " ", str(nome)).strip()[:60]
            if not nome:
                raise RuntimeError("Escolha ou escreva o seu nome.")
            cfg["analista"] = nome
            base.gravar_config(cfg)
        esc = self._escala(forcar=nome is None and not cfg.get("analista"))
        return {"analista": cfg.get("analista", ""), "nomes": sorted(esc.get("horas") or {}), "gerado": esc.get("gerado", "")}

    # ---------------------------------------------------------------- tela Quadro (2.1.14)
    def _quadro(self):
        """quadro.py mora em sseg/scripts; no .exe vem empacotado (--hidden-import quadro)."""
        try:
            import quadro
        except ImportError:
            import sys
            sys.path.insert(0, os.path.join(self._clone(), "sseg", "scripts"))
            import quadro
        return quadro, self._cfg()["processos"]

    def quadro(self):
        """Tarefas soltas (quadro.json). Os processos a tela tira da lista de processos()."""
        q, raiz = self._quadro()
        d = q.ler(raiz)
        r = {"cartoes": d["cartoes"], "processos": d["processos"], "aguardando": q.AGUARDANDO,
             "colunas": q.COLUNAS, "nomes": q.NOMES, "secao": None, "erro_secao": ""}
        if self._cfg().get("servidor_quem") and acesso.tem_apelido():  # Quadro da seção (2.3.0), pelo servidor
            try:
                s = acesso.chamar_json("quadro", timeout=20)
                r.update(secao=s.get("cartoes") or [], eu=s.get("eu", ""), admin=s.get("admin", False))
                if "programa" in s:  # só o administrador recebe (2.6.10)
                    r["programa"] = s.get("programa") or []
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
                r["erro_secao"] = str(e)[:200]
        return r

    def quadro_secao(self, acao, *args):
        """adicionar(titulo, coluna) · pegar(id) · soltar(id) · alterar(id, campos) · remover(id) · restaurar(cartao, pos)."""
        pedido = json.dumps({"acao": acao, "args": list(args)}, ensure_ascii=False).encode("utf-8")
        return acesso.chamar_json("quadro-mexer", entrada=pedido, timeout=20)

    def quadro_programa(self, acao, *args):
        """Quadro do Programa (só o admin): adicionar(titulo, coluna) · alterar(id, campos) · remover(id) · restaurar(cartao, pos)."""
        pedido = json.dumps({"acao": acao, "args": list(args), "onde": "programa"}, ensure_ascii=False).encode("utf-8")
        return acesso.chamar_json("quadro-mexer", entrada=pedido, timeout=20)

    def quadro_mexer(self, acao, *args):
        """adicionar(titulo, coluna) · alterar(id, campos) · remover(id) · restaurar(cartao, pos) ·
        processo(codigo, estado, coluna, aguardando)."""
        q, raiz = self._quadro()
        try:
            if acao == "adicionar":
                return q.adicionar(raiz, args[0], "", args[1] if len(args) > 1 else "afazer")
            if acao == "processo":
                if not CODIGO.match(str(args[0])):
                    raise ValueError("código inválido")
                return q.processo(raiz, args[0], *args[1:4])
            if acao == "alterar":
                livres = {k: v for k, v in (args[1] or {}).items() if k in ("coluna", "titulo", "checklist", "pegou")}
                return q.alterar(raiz, args[0], **livres)
            if acao == "remover":
                return q.remover(raiz, args[0])
            if acao == "restaurar":
                return q.restaurar(raiz, args[0], args[1] if len(args) > 1 else None)
        except ValueError as e:
            raise RuntimeError(str(e))
        raise RuntimeError("ação inválida: %s" % acao)

    def meta_semana(self, valor=None, auto=None, por_periodo=None):
        """Meta de processos fechados por semana (card do Início): o número à mão, se vem da escala e
        quantos PPCI por período de 6 h. Sem argumento, só lê."""
        cfg = self._cfg()
        if valor is not None:
            n = int(valor)
            if not 1 <= n <= 200:
                raise RuntimeError("Meta entre 1 e 200.")
            cfg["meta_semana"] = n
        if auto is not None:
            cfg["meta_auto"] = bool(auto)
        if por_periodo is not None:
            n = int(por_periodo)
            if not 1 <= n <= 20:
                raise RuntimeError("PPCI por período entre 1 e 20.")
            cfg["ppci_por_periodo"] = n
        if (valor, auto, por_periodo) != (None, None, None):
            base.gravar_config(cfg)
        return self._meta(cfg)

    def abrir_processo(self, codigo):
        if not CODIGO.match(codigo):
            raise RuntimeError("Código inválido.")
        base.abrir(os.path.join(self._cfg()["processos"], codigo))

    def abrir_pasta(self, qual):
        base.abrir(self._cfg()[qual])

    # ---------------------------------------------------------------- janela do processo (2.1)
    def _pasta_proc(self, codigo):
        if not CODIGO.match(codigo or ""):
            raise RuntimeError("Código de processo no formato A00012345AA001.")
        return os.path.join(self._cfg()["processos"], codigo)

    def _reg(self):
        return processo._registro(self._clone())

    def processo_abrir(self, codigo):
        """Só lê: pasta, JSON do SOL, checklist e analise.json. Não sobe o Claude."""
        pasta = self._pasta_proc(codigo)
        if not os.path.isdir(pasta):
            raise RuntimeError("Não há pasta %s na pasta dos processos." % codigo)
        d = processo.montar(self._clone(), pasta)
        eu = self._cfg().get("analista") or ""
        sc_ = _caixa_minha(_ler(os.path.join(pasta, "sol-caixa.json")), eu)
        dist, _ = _dist_minha(_ler(os.path.join(pasta, "distribuicao.json")), eu, sc_, getattr(self, "_ultima_caixa", ""))
        e = _saiu_da_caixa(estado_caixa(dist, d["analise"], self._cfg().get("prazo_caixa", 10)), pasta, eu)
        d["caixa"] = _tipo_reanalise(e, _na_caixa_do_sol(e, sc_, getattr(self, "_ultima_caixa", "")),
                                     _ler(os.path.join(pasta, "marcos-resumo.json")))
        # cabeçalho enxuto (2.3.13): código, razão social, medidas; CT e recurso só quando existem
        d["razao"] = identificacao(pasta, os.listdir(pasta), dist)["razao"]
        d["cts"] = _ler(os.path.join(pasta, "ct.json")).get("itens") or []
        d["recursos"] = _ler(os.path.join(pasta, "recurso.json")).get("itens") or []
        d["marcos"] = _ler(os.path.join(pasta, "marcos-resumo.json"))  # protocolo, análises e recursos do SOL
        c = self._conversas.get(codigo)
        d["ocupado"] = bool(c and c.ocupado)
        try:  # 2.20.15: piloto da conferência de plantas por fora; quem vê o botão está no script do clone
            d["conferir_plantas"] = bool(self._conferir().liberado(eu))
        except Exception:  # noqa: BLE001 — clone atrasado: sem o botão
            d["conferir_plantas"] = False
        return d

    def processo_registro(self, codigo):
        return self._reg().ler(self._pasta_proc(codigo))

    def processo_marcar(self, codigo, grupo, chave, valor):
        if grupo not in ("passos", "itens", "marcas"):
            raise RuntimeError("grupo inválido")
        return self._reg().marcar(self._pasta_proc(codigo), grupo, chave, valor)

    def processo_pendencia(self, codigo, texto):
        return self._reg().pendencia(self._pasta_proc(codigo), texto, origem="analista")

    def processo_exigencia(self, codigo, texto, medida="", fundamento="", origem="analista"):
        """Do analista entra como texto final; "Pôr na CIA" num bloco do Claude entra como rascunho."""
        origem = "claude" if origem == "claude" else "analista"
        return self._reg().exigencia(self._pasta_proc(codigo), texto, medida, fundamento, origem=origem)

    def processo_nova_rodada(self, codigo):
        """2.17.3: "Começar reanálise" tira da tela as notificações e as pendências da rodada anterior (gravadas até o
        dia da última CIA emitida). As pendências sem resposta voltam na mensagem do "Começar". Ficam guardadas no analise.json ("arquivo_cia"); a CIA antiga está no PDF da pasta."""
        import datetime
        pasta = self._pasta_proc(codigo)
        u = self._palpite().ultima_cia(pasta)
        if not u or not u.get("data"):
            return {"n": 0}
        try:
            dia = datetime.datetime.strptime(u["data"][:10], "%Y-%m-%d") + datetime.timedelta(days=1)
        except ValueError:
            return {"n": 0}
        data_br = "%s/%s/%s" % (u["data"][8:10], u["data"][5:7], u["data"][:4])
        r = self._reg().arquivar_rodada(pasta, dia.timestamp(), "rodada da CIA de " + data_br)
        nova = self._marcar_rodada(codigo, "Reanálise depois da CIA de " + data_br)
        return dict(r, n=r["exigencias"], cia=data_br, conversa_nova=nova)

    def processo_perguntas(self, codigo, perguntas):
        """Perguntas de um bloco sseg-perguntas viram pendências (a mesma pergunta não duplica)."""
        reg, pasta = self._reg(), self._pasta_proc(codigo)
        existentes = {re.sub(r"\s+", " ", p["texto"]).strip().lower() for p in reg.ler(pasta)["pendencias"]}
        for q in perguntas or []:
            t = (q.get("texto") or "").strip()
            if t and re.sub(r"\s+", " ", t).lower() not in existentes:
                reg.pendencia(pasta, t, origem="claude")   # a parecida com uma já registrada não entra (2.3.22)
                existentes.add(re.sub(r"\s+", " ", t).lower())

    def processo_responder(self, codigo, pares):
        """[[texto da pergunta, resposta]]: grava a resposta na pendência e marca como enviada ao Claude."""
        reg, pasta = self._reg(), self._pasta_proc(codigo)
        d = reg.ler(pasta)
        for texto, resp in pares or []:
            alvo = re.sub(r"\s+", " ", texto).strip().lower()
            achou = False
            for p in d["pendencias"]:
                if re.sub(r"\s+", " ", p["texto"]).strip().lower() == alvo:
                    p.update(resposta=resp, enviada=True, feita=True)  # respondida = resolvida: sai do topo (2.3.10)
                    achou = True
            # pergunta repetida não vira pendência nova (2.3.22): a resposta vai para a parecida que já existe
            par = None if achou or not hasattr(reg, "parecida") else reg.parecida(d, texto)  # clone antigo: sem
            if par:
                par.update(resposta=resp, enviada=True, feita=True)
        reg.gravar(pasta, d)

    def ditado_servidor(self, audio_b64):
        """🎤 no PC (2.8.10, relato do Átila em 04/11/2026: o Win+H abre o painel e não escreve no campo da janela).
        A tela grava o áudio (webm/opus, base64) e ele vai pela entrada padrão do SSH ao servidor, que transcreve com o
        faster-whisper do transcritor (sseg/scripts/ditado.py do clone do servidor). Devolve o texto."""
        if not self.estado_servidor()["configurado"]:
            raise RuntimeError("Sem servidor neste PC: o microfone transcreve no servidor (Configuração → Servidor).")
        dados = base64.b64decode(audio_b64 or "")
        if len(dados) < 1000:
            raise RuntimeError("Não gravou áudio (o Windows liberou o microfone para o programa?).")
        if len(dados) > 20 * 1024 * 1024:
            raise RuntimeError("Gravação longa demais: fale em partes de até uns 5 minutos.")
        try:
            p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "sseg-servidor",
                                "cd ~/SSEG && ~/transcritor/venv/bin/python sseg/scripts/ditado.py -"],
                               input=dados, capture_output=True, timeout=300, creationflags=base.SEM_JANELA)
        except subprocess.TimeoutExpired:
            raise RuntimeError("O servidor demorou demais para transcrever; tente uma fala mais curta.")
        except OSError as e:
            raise RuntimeError("Não consegui falar com o servidor (%s)." % e)
        texto = p.stdout.decode("utf-8", "replace").strip()
        if p.returncode != 0:
            erro = p.stderr.decode("utf-8", "replace").strip().splitlines()
            raise RuntimeError("O servidor não transcreveu: %s" % (erro[-1] if erro else "código %d" % p.returncode))
        self._log("🎤 transcrito no servidor (%d KB de áudio, %d caracteres)." % (len(dados) // 1024, len(texto)))
        return texto

    def norma_pdf(self, rotulo, consulta=""):
        """Bloco sseg-norma: o programa acha o PDF oficial e a página (mecanismo da busca 1.2.2)."""
        nome = busca.pdf_citado(rotulo) or busca._pdf_rt_novo(rotulo, self._clone())
        if not nome:
            raise RuntimeError("Não achei o PDF de \"%s\" em normas/pdf." % rotulo)
        caminho = os.path.join(self._clone(), "sseg", "normas", "pdf", nome)
        if consulta:
            pg = busca.pagina(caminho, consulta, rotulo, base.pdftotext())
        else:  # link de item no texto (2.8.0): página em que o item abre a linha, fora do sumário
            pg, _assunto = busca.pagina_item(caminho, rotulo, base.pdftotext())
        base.abrir_pdf(caminho, pg)
        aviso = busca.norma_status(rotulo, self._clone()).get("aviso")
        self._log("PDF %s aberto na página %d (pedido: \"%s\") — conferir o item ali antes de citar.%s"
                  % (nome, pg, rotulo[:80], (" ⚠ " + aviso) if aviso else ""))
        return pg

    def normas_status(self, rotulos):
        """Links de item no texto (2.8.0): para cada rótulo, se há PDF, aviso de versão e o assunto do item
        (título que o programa leu no PDF, para o analista ir guardando número e assunto)."""
        clone, out = self._clone(), []
        for r in (rotulos or [])[:200]:
            st = busca.norma_status(r, clone)
            if st["pdf"]:
                try:
                    pg, st["assunto"] = busca.pagina_item(os.path.join(clone, "sseg", "normas", "pdf", st["pdf"]), r, base.pdftotext())
                    st["pagina"] = pg
                except (OSError, subprocess.SubprocessError):
                    st["assunto"] = ""
            out.append(st)
        return out

    def painel_caso(self, codigo, area=None, altura=None, ascendente=None):
        """Quadros do checklist (2.20.0): rota da tabela, linha × campo 4, definidora, laudo e linha do tempo, todos de
        dados (pre-analise.json, marcos-resumo.json, transcrição conferida). Área e altura corrigidas pelo analista
        refazem a rota sem gravar nada; nenhum Claude."""
        try:
            (m,) = self._scripts_do_clone("painel_caso")
        except ImportError:
            raise RuntimeError("O SSEG desta pasta está atrás do programa (falta o painel_caso.py): clique em Sincronizar com o GitHub.")
        pasta = self._pasta_proc(codigo)
        sol_laudo = ""
        try:
            sol_laudo = processo.montar(self._clone(), pasta).get("laudo") or ""
        except Exception:  # sem JSON do SOL: o quadro do laudo fica só com o pre-analise.json
            pass
        extra = {} if ascendente in (None, "") else {"ascendente": ascendente}   # clone atrasado não conhece o campo
        return m.montar(pasta, area, altura, sol_laudo, **extra)

    def processo_citacoes(self, codigo):
        """Aviso de citação (2.20.20): {id da exigência salva: [avisos]}. Busca de texto nas normas, sem Claude; só avisa."""
        self._palpite()   # acerta o Poppler deste PC
        try:
            (m,) = self._scripts_do_clone("citacoes")
        except ImportError:
            raise RuntimeError("clique em Sincronizar com o GitHub")
        pasta = self._pasta_proc(codigo)
        return m.do_processo(pasta, self._reg().ler(pasta)["exigencias"])

    def chat_imagem(self, codigo, item):
        """Uma imagem do bloco sseg-imagem (2.20.20): página ou figura de norma, ou recorte de planta do processo."""
        self._palpite()
        try:
            (m,) = self._scripts_do_clone("imagem_chat")
        except ImportError:
            raise RuntimeError("clique em Sincronizar com o GitHub")
        dados, tipo, origem = m.carregar(item, self._pasta_proc(codigo) if codigo else None)
        return {"src": "data:%s;base64,%s" % (tipo, base64.b64encode(dados).decode()), "origem": origem}

    def vigencia(self, protocolo):
        """Bloco sseg-vigencia (2.20.0): o que vale pela data de protocolo (painel_caso.TRANSICOES, regra das Instruções)."""
        (m,) = self._scripts_do_clone("painel_caso")
        return {"protocolo": protocolo, "normas": m.vigencia(str(protocolo or "")[:10]), "transicoes": m.TRANSICOES}

    def banco_modelo(self, trecho, texto=None):
        """Bloco sseg-modelo (2.20.0): o modelo validado do banco que começa com o trecho e, com o texto final, o que
        mudou palavra a palavra. O texto do modelo vem do arquivo do banco, nunca do Claude."""
        try:
            (m,) = self._scripts_do_clone("banco_modelo")
        except ImportError as e:
            if not os.path.exists(os.path.join(self._clone(), "sseg", "scripts", "banco_modelo.py")):
                raise RuntimeError("O SSEG desta pasta está atrás do programa (falta o banco_modelo.py): clique em Sincronizar com o GitHub.")
            raise RuntimeError("banco_modelo.py não carregou no programa: %s" % e)
        return m.modelo(trecho or "", texto or None)

    def tabela_exigencias(self, pedido):
        """Bloco sseg-tabela (2.19.0): a coluna do caso lida da transcrição conferida (scripts/dados/tabelas/), com o
        texto das notas. O Claude só diz qual tabela, divisão e altura; as células vêm daqui, nunca do modelo."""
        try:
            (m,) = self._scripts_do_clone("tabelas")
        except ImportError:
            raise RuntimeError("O SSEG desta pasta está atrás do programa (falta o tabelas.py): clique em Sincronizar com o GitHub.")
        if not hasattr(m, "dados_linha"):
            raise RuntimeError("O tabelas.py desta pasta é antigo: clique em Sincronizar com o GitHub.")
        p = pedido or {}
        fonte = str(p.get("fonte") or "b").lower()
        fonte = "rt05" if fonte.startswith("rt") else "b"
        return m.dados_linha(fonte, p.get("tabela"), p.get("divisao"), p.get("coluna"), p.get("altura"))

    def processo_atualizar(self, codigo, colecao, id_, campos):
        """O programa muda resposta/feita da pendência e final/fundamento da exigência. Rascunho não."""
        livres = {"pendencias": {"resposta", "feita", "enviada"}, "exigencias": {"final", "fundamento", "medida", "achado", "pedido", "pranchas"}}[colecao]
        campos = {k: v for k, v in (campos or {}).items() if k in livres}
        return self._reg().atualizar(self._pasta_proc(codigo), colecao, id_, **campos)

    # ---- Lançar no SOL (2.6.5, autorizado pelo Átila em 20/10/2026): script, sem Claude. Grava no "Outros" do item pela
    # aba do SOL logada do analista (sol_lancar.py), lê de volta e confere. Nunca conclui a análise nem emite a CIA.
    def _id_analise(self, codigo):
        """id da análise técnica: o da caixa lida (sol-caixa.json). Sem ele (2.18.3, relato do Sd Patrick, 02/12/2026:
        analista novo, sem a caixa lida neste PC), lê a caixa na hora na aba do SOL, como o Atualizar do Início, e
        tenta de novo. O JSON do licenciamento não traz esse id (0 de 60 api-*.json)."""
        arq = os.path.join(self._pasta_proc(codigo), "sol-caixa.json")
        i = _ler(arq).get("id_analise")
        if i:
            return i
        try:
            self.caixa_no_pc()
        except (LookupError, OSError, RuntimeError) as e:
            raise RuntimeError("Não sei o id da análise deste processo e não consegui ler a caixa do SOL neste PC (%s). "
                               "Abra o SOL no Chrome, entre e tente de novo." % str(e)[:200])
        i = _ler(arq).get("id_analise")
        if not i:
            raise RuntimeError("Li a caixa do SOL e este processo não está nela: o SOL só deixa lançar na análise que "
                               "está na sua caixa. Confira no SOL se ele foi distribuído para você.")
        return i

    def _sol_lancar(self):
        """sol_lancar.py do clone. O .exe novo chega antes do git pull do clone (rodada de hora em hora): script velho,
        sem o que este .exe chama, faz o pull na hora e recarrega (relato do Átila, 27/10/2026: "a_aprovar() takes 2
        positional arguments but 3 were given")."""
        import inspect
        _s, m = self._scripts_do_clone("sol_caixa", "sol_lancar")
        if "reprovados" in inspect.signature(m.a_aprovar).parameters and hasattr(m, "CORRECOES"):
            return m
        try:
            self._registro.extend(git_sinc.trazer(self._clone()))
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            raise RuntimeError("Os scripts do SSEG neste PC estão atrás do programa e o git pull não saiu (%s). "
                               "Clique em Sincronizar com o GitHub e tente de novo." % str(e)[:200])
        _s, m = self._scripts_do_clone("sol_caixa", "sol_lancar")
        if "reprovados" not in inspect.signature(m.a_aprovar).parameters:
            raise RuntimeError("Os scripts do SSEG neste PC estão atrás do programa: clique em Sincronizar com o GitHub e tente de novo.")
        return m

    def sol_lancar_plano(self, codigo, grupos):
        """Só lê o SOL: para cada {medida, texto}, o item que casa, status atual, o que já está no Outros e as opções."""
        sol_lancar = self._sol_lancar()
        ida = self._id_analise(codigo)
        try:
            return sol_aba.na_aba_logada(lambda aba: [dict(sol_lancar.plano(aba, ida, g.get("medida") or "", g.get("texto") or ""),
                                                           medida=g.get("medida") or "") for g in grupos or []])
        except PermissionError:
            raise RuntimeError("O SOL recusou a leitura: a sessão da aba caiu. Entre de novo no SOL e tente outra vez.")

    def sol_lancar_aprovar_lista(self, codigo, notificados, reprovados=False):
        """Só lê: os itens em "Analisar" que não estão entre os notificados (viram Aprovado no lançamento). Com
        `reprovados` (aprovar tudo, 2.6.16): [{nome, status}], incluindo os Reprovados."""
        sol_lancar = self._sol_lancar()
        ida = self._id_analise(codigo)
        def ler(aba):
            l = sol_lancar.a_aprovar(sol_caixa_buscar(aba, ida, sol_lancar), notificados, reprovados)
            return [{"nome": i["nome"], "status": (i["resultado"] or {}).get("statusResultadoAtec") or ""} for i in l] if reprovados else [i["nome"] for i in l]
        return sol_aba.na_aba_logada(ler)

    def sol_lancar(self, codigo, lancamentos, aprovar=False, notificados=None, reprovados=False):
        """Grava cada {item, texto, ids} no SOL e confere; com `aprovar`, aprova o que não está em `notificados` e não
        está Reprovado (pedido do Átila, 20/10/2026); no fim recarrega a aba do SOL. {itens, aprovados, falhas}.
        As exigências (ids) lançadas ficam marcadas."""
        sol_lancar = self._sol_lancar()
        ida, pasta = self._id_analise(codigo), self._pasta_proc(codigo)
        extra = {"aprovados": [], "falhas": []}
        # dois grupos para o mesmo item do SOL (ex.: duas medidas fora do campo 4 no "Adicionar correções") viram um
        # lançamento só, com os textos em sequência: o "Outros" do item guarda um texto, e o segundo apagava o primeiro
        juntos = {}
        for l in lancamentos or []:
            j = juntos.setdefault(l["item"], {"item": l["item"], "texto": "", "ids": []})
            j["texto"] = (j["texto"].rstrip() + "\n\n" + l["texto"].lstrip("\n")) if j["texto"] else l["texto"]
            j["ids"] += l.get("ids") or []
        lancamentos = list(juntos.values())

        def rodar(aba):
            try:
                return _lancar_todos(aba)
            finally:
                sol_lancar.recarregar(aba)  # a tela do SOL não relê sozinha (relato do Átila, 20/10/2026: só com F5)

        def _lancar_todos(aba):
            out = []
            for l in lancamentos or []:
                try:
                    r = sol_lancar.lancar(aba, ida, l["item"], l["texto"])
                except PermissionError as e:
                    out.append({"item": l["item"], "ok": False, "aviso": str(e)})
                    break  # sessão caiu: não adianta tentar os outros
                except (RuntimeError, LookupError, ValueError, OSError) as e:
                    r = {"item": l["item"], "ok": False, "aviso": str(e)}
                out.append(r)
            if aprovar and not any("sessão" in (r.get("aviso") or "") for r in out):
                try:
                    extra.update(sol_lancar.aprovar_restantes(aba, ida, notificados or [l["item"] for l in lancamentos or []],
                                                             reprovados and not lancamentos))
                except (RuntimeError, OSError, ValueError, PermissionError) as e:
                    extra["falhas"].append(("aprovar o resto", str(e)))
            return out
        res = sol_aba.na_aba_logada(rodar)
        if extra["aprovados"]:
            self._log("✓ Marcados como Aprovado no SOL: " + ", ".join(extra["aprovados"]))
        for n, m in extra["falhas"]:
            self._log("✗ Aprovar no SOL, %s: %s" % (n, m))
        agora = time.strftime("%Y-%m-%d %H:%M")
        for l, r in zip(lancamentos or [], res):
            self._log(("✓ Lançado no SOL e conferido: " if r.get("ok") else "✗ Lançar no SOL, ") + l["item"]
                      + ("" if r.get("ok") else ": " + (r.get("aviso") or "falhou")))
            if r.get("ok") or r.get("conferido") is False:  # gravou (mesmo sem conferir): marca, para não lançar duas vezes sem ver
                reg = self._reg()
                for eid in l.get("ids") or []:
                    e = next((x for x in reg.ler(pasta)["exigencias"] if x["id"] == eid), None)
                    if e:
                        reg.atualizar(pasta, "exigencias", eid, lancado=agora, lancado_item=l["item"], lancado_final=e.get("final") or "",
                                      lancado_conferido=bool(r.get("ok")))
        return {"itens": res, "aprovados": extra["aprovados"], "falhas": [list(f) for f in extra["falhas"]]}

    def processo_aplicar_revisao(self, codigo, id_, texto, fundamento="", ignorar=False):
        """Revisão final (2.6.7): o analista escolheu Aplicar (troca o texto final pela sugestão do revisor e guarda o
        anterior em final_antes_revisao) ou Ignorar (só registra). Devolve a exigência."""
        pasta, reg = self._pasta_proc(codigo), self._reg()
        e = next((x for x in reg.ler(pasta)["exigencias"] if x["id"] == id_), None)
        if not e:
            raise RuntimeError("A exigência %s não existe mais na coluna CIA." % id_)
        agora = time.strftime("%Y-%m-%d %H:%M")
        if ignorar:
            return reg.atualizar(pasta, "exigencias", id_, revisao="ignorada " + agora)
        campos = {"final": texto.replace("\r\n", "\n").rstrip(), "final_antes_revisao": e.get("final") or "", "revisao": "aplicada " + agora}
        if fundamento:
            campos["fundamento"] = fundamento
        self._log("Revisão final aplicada em %s (%s)." % (id_, e.get("medida") or "sem medida"))
        return reg.atualizar(pasta, "exigencias", id_, **campos)

    def processo_remover(self, codigo, colecao, id_):
        self._reg().remover(self._pasta_proc(codigo), colecao, id_)

    def processo_mover(self, codigo, id_, delta):
        reg = self._reg()
        pasta = self._pasta_proc(codigo)
        d = reg.ler(pasta)
        ex = d["exigencias"]
        i = next((k for k, e in enumerate(ex) if e["id"] == id_), None)
        j = None if i is None else i + int(delta)
        if i is not None and 0 <= j < len(ex):
            ex[i], ex[j] = ex[j], ex[i]
            reg.gravar(pasta, d)
        return d

    def processo_laudo(self, codigo):
        return processo.montar(self._clone(), self._pasta_proc(codigo))["laudo"]

    def abrir_sol(self, url):
        """Na aba do SOL em que o analista já entrou (2.3.17, sol_aba.py: aba nova cai no login).
        Sem aba logada ou sem a depuração do Chrome, abre como antes: aba nova no Chrome."""
        if not url.startswith(processo.SOL):
            raise RuntimeError("Endereço fora do SOL.")
        ok, msg = sol_aba.abrir(url)
        if ok:
            return {"aba": True, "msg": msg}
        c = chrome_devtools.chrome_exe()
        if c:
            subprocess.Popen([c, url], creationflags=base.SEM_JANELA)
        else:
            webbrowser.open(url)
        return {"aba": False, "msg": "Aberto em aba nova (%s): vai pedir login." % msg}

    def abrir_pasta_processo(self, codigo):
        base.abrir(self._pasta_proc(codigo))

    # ---- Palpites da IA local (2.9.0, pedido do Átila em 14/11/2026). Na reanálise, um modelo de visão no Ollama do PC
    # olha recortes da planta nova e dá palpite se cada exigência da última CIA foi cumprida. Tudo é do script do clone
    # (palpite_local.py); aqui só a ponte: ler o palpites.json para o quadro azul, ligar a rodada em segundo plano,
    # baixar as plantas pela aba do SOL logada (só leitura) e gravar a conferência do analista. Nunca decide nada.
    def _palpite(self):
        try:
            (m,) = self._scripts_do_clone("palpite_local")
        except ImportError:
            raise RuntimeError("O SSEG desta pasta está atrás do programa (falta o palpite_local.py): clique em Sincronizar com o GitHub.")
        pop = instalar.localizar().get("poppler")
        if pop:   # recarregar zera o POPPLER por um instante: a imagem que outra chamada está abrindo acha por aqui (2.20.20)
            os.environ["SSEG_POPPLER"] = os.path.dirname(pop)
        m.POPPLER = os.path.dirname(pop) if pop else ""
        return m

    def palpites(self, codigo, rodar=True):
        """Estado para o quadro azul: palpites.json do processo, IA local deste PC, plantas que faltam. Com item na
        fila e a IA ligada, sobe a rodada em segundo plano (uma por processo, no Python do PC)."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        e = m.estado(pasta)
        itens = e["palpites"].get("itens") or []
        fila = any(i.get("estado") == "fila" for i in itens)
        # 2.13.8: sem classificação (ou de uma CIA anterior), a IA local classifica sozinha; não precisa mais do Claude
        falta_classificar = e.get("reanalise") and (not itens or e["velho"]) and hasattr(m, "automatico")
        if rodar and (fila and not e["velho"] or falta_classificar) and e["ia"]["pronta"] and not e["rodando"]:
            e["rodando"] = self._palpites_rodar(codigo, pasta)
        return e

    # ---- Conferência das plantas por fora (2.20.15, piloto do Átila, 23/12/2026): conferir_plantas.py do clone recorta as
    # pranchas e pergunta a um segundo Claude, sem ferramentas, enquanto a conversa segue. Só grava achados para o analista
    # marcar; nunca escreve na CIA.
    def _conferir(self):
        self._palpite()   # acerta o Poppler e recarrega o palpite_local do clone
        (m,) = self._scripts_do_clone("conferir_plantas")
        return m

    def plantas_fundo(self, codigo):
        """Baixa as pranchas, lê as camadas e refaz a pré-análise com elas, sem segurar a tela. Avisa em SSEG.plantas."""
        t = self._fundo_plantas.get(codigo)
        if t and t.is_alive():
            return True

        def ir():
            ev = {"t": "fundo", "ok": False, "msg": "", "novas": [], "camadas": ""}
            try:
                antes = set(((self.processo_abrir(codigo) or {}).get("pre_analise") or {}).get("marcas") or [])
                c = self.camadas(codigo, False)
                if c.get("ok"):
                    ev.update(ok=True, camadas=c["texto"], achados=sum(1 for f in c["fatos"] if not f["obs"] and not f.get("ia")))
                else:
                    ev["msg"] = c.get("msg") or "não consegui ler as pranchas"
                pre = (self.processo_abrir(codigo) or {}).get("pre_analise") or {}
                if pre.get("refazer"):
                    self.processo_pre_analise(codigo)
                    pre = (self.processo_abrir(codigo) or {}).get("pre_analise") or {}
                ev["novas"] = [m for m in pre.get("marcas") or [] if m not in antes]
            except Exception as e:  # noqa: BLE001 — a conversa já começou; aqui só se avisa
                ev.update(ok=False, msg=str(e)[:200])
            self._emitir("plantas", codigo, ev)
        t = threading.Thread(target=ir, daemon=True)
        self._fundo_plantas[codigo] = t
        t.start()
        return True

    def conferir_plantas(self, codigo, resto=False):
        """Botão "Conferir plantas" (ou "Conferir o resto", só os recortes ainda não vistos): começa a rodada por fora e volta
        na hora. O fim chega em SSEG.plantas."""
        m, pasta = self._conferir(), self._pasta_proc(codigo)
        if not m.liberado(self._cfg().get("analista") or ""):
            raise RuntimeError("A conferência das plantas ainda está em teste.")
        e = m.estado(pasta, bool(self._conf_rodadas.get(codigo)))
        if e.get("em_dia") and not (resto and e.get("resto")):
            return True  # 2.20.17: já olhadas; mostrar o resultado não gasta cota
        py, claude = instalar.localizar().get("python"), self._claude or instalar.localizar().get("claude")
        if not py or not claude:
            raise RuntimeError("Falta o Python ou o Claude Code (Configuração → Programas).")
        with self._trava_conf:
            if self._conf_rodadas.get(codigo):
                return True
            self._conf_rodadas[codigo] = True

        def ir():
            ev = {"t": "conferencia", "ok": False, "msg": "", "n": 0}
            try:
                t = self._fundo_plantas.get(codigo)
                if t and t.is_alive():
                    t.join(900)  # as pranchas já estão baixando: espera em vez de baixar duas vezes
                faltam = {p["lado"] for p in self._palpite().plantas(pasta) if not p["tem"]}
                if faltam:
                    r = self.palpites_plantas(codigo)
                    if not r.get("ok") and "depois" in faltam and not r.get("baixadas"):
                        raise RuntimeError("não consegui baixar as pranchas: " + (r.get("msg") or "o SOL não respondeu"))
                env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("_PYI_", "_MEIPASS"))}
                env["PYTHONUTF8"] = "1"
                pop = instalar.localizar().get("poppler")
                if pop:
                    env["PATH"] = os.path.dirname(pop) + os.pathsep + env.get("PATH", "")
                    env["SSEG_POPPLER"] = os.path.dirname(pop)
                p = subprocess.run([py, os.path.join(self._clone(), "sseg", "scripts", "conferir_plantas.py"), "rodar", "--pasta", pasta,
                                    "--claude", claude] + (["--resto"] if resto else []), capture_output=True, stdin=subprocess.DEVNULL,
                                   timeout=7200 if resto else 1800,
                                   creationflags=base.SEM_JANELA, env=env)
                d = m.ler(pasta)
                if p.returncode or d.get("estado") != "pronto":
                    raise RuntimeError(d.get("erro") or p.stderr.decode("utf-8", "replace").strip()[-200:] or "a conferência parou")
                ev.update(ok=True, n=len(d["achados"]))
                self._log("Plantas de %s conferidas por fora: %d achado(s), %d s." % (codigo, ev["n"], d.get("segundos") or 0))
            except Exception as e:  # noqa: BLE001
                ev["msg"] = str(e)[:250]
                self._log("Conferência das plantas de %s: %s" % (codigo, ev["msg"]))
            finally:
                self._conf_rodadas.pop(codigo, None)
            self._emitir("plantas", codigo, ev)
        threading.Thread(target=ir, daemon=True).start()
        return True

    def conferencia_plantas(self, codigo):
        roda = bool(self._conf_rodadas.get(codigo))
        return dict(self._conferir().estado(self._pasta_proc(codigo), roda), rodando=roda)

    def conferencia_recorte(self, codigo, ident):
        return "data:image/jpeg;base64," + base64.b64encode(self._conferir().recorte(self._pasta_proc(codigo), ident)).decode()

    def conferencia_responder(self, codigo, n, resposta):
        self._conferir().responder(self._pasta_proc(codigo), n, resposta)
        return True

    def _palpites_rodar(self, codigo, pasta):
        p = self._palpite_rodadas.get(codigo)
        if p and p.poll() is None:
            return True
        py = instalar.localizar().get("python")
        script = os.path.join(self._clone(), "sseg", "scripts", "sseg.py")
        if not py or not os.path.exists(script):
            return False
        env = {**os.environ, "PYTHONUTF8": "1"}
        pop = instalar.localizar().get("poppler")
        if pop:  # o pdftotext do Git (sem -bbox) vem antes no PATH
            env["PATH"] = os.path.dirname(pop) + os.pathsep + env.get("PATH", "")
            env["SSEG_POPPLER"] = os.path.dirname(pop)
        self._palpite_rodadas[codigo] = subprocess.Popen(
            # 2.13.8: "auto" classifica pela IA local o que ainda não foi classificado e roda; clone antigo só tem "rodar"
            [py, script, "palpite", "--pasta", pasta, "auto" if hasattr(self._palpite(), "automatico") else "rodar"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, creationflags=base.SEM_JANELA, env=env)
        self._log("IA local: a rodada dos palpites de %s começou em segundo plano." % codigo)
        return True

    def palpites_recorte(self, codigo, n, k, lado="depois"):
        """Imagem do recorte k da exigência n (planta nova, ou a anterior com lado="antes"), como data: URL."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        it = next((i for i in m.ler(pasta).get("itens") or [] if i.get("n") == n), None)
        try:
            r = it["recortes"][k]
            r = r["antes"] if lado == "antes" else r
        except (TypeError, KeyError, IndexError):
            raise RuntimeError("Não há esse recorte.")
        try:
            dados = m.recorte_tela(pasta, r)
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            raise RuntimeError("Não consegui gerar o recorte (%s). A planta está em %s?" % (str(e)[:160], os.path.join(pasta, m.SUB)))
        return "data:image/jpeg;base64," + base64.b64encode(dados).decode()

    def palpites_plantas(self, codigo, so_ativas=False):
        """Baixa para <pasta>/plantas/ as pranchas que faltam (as ativas e as que a última CIA analisou), pela aba do
        SOL em que o analista já entrou. Só leitura. Depois refaz os recortes do que já estava classificado.
        so_ativas: só as que o analista vai analisar (botão "Elementos gráficos")."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        (sc,) = self._scripts_do_clone("sol_caixa")

        def baixar(aba):
            aba.c.s.settimeout(600)  # prancha grande em base64 passa dos 120 s da leitura de caixa

            def um(ident):
                d = sc._consultar(aba, sc.BAIXAR, "%s/%s" % (sc.ARQUIVO, ident))
                if d["status"] != 200:
                    raise RuntimeError("o SOL respondeu %s" % d["status"])
                return base64.b64decode(d.get("b64") or "")
            return m.baixar_plantas(pasta, um, ("depois",)) if so_ativas else m.baixar_plantas(pasta, um)
        try:
            r = sol_aba.na_aba_logada(baixar)
        except PermissionError:
            return {"ok": False, "acao": "sol", "msg": "O SOL recusou a leitura: a sessão da aba caiu. Entre de novo no SOL."}
        except LookupError as e:
            return {"ok": False, "acao": "sol", "msg": str(e)}
        except OSError as e:
            return {"ok": False, "acao": "chrome", "msg": str(e)}
        if r["baixadas"]:
            self._log("%d prancha(s) de %s baixada(s) do SOL para a pasta do processo (subpasta plantas, não sai do PC)."
                      % (len(r["baixadas"]), codigo), *("  ! " + f for f in r["falhas"]))
            if m.ler(pasta).get("itens"):
                try:
                    m.preparar(pasta, [])  # a classificação já gravada vale: só os recortes são refeitos
                except RuntimeError:
                    pass
        return dict(r, ok=not r["falhas"], msg="; ".join(r["falhas"]))

    def palpites_responder(self, codigo, respostas):
        """Conferência do analista em cada exigência ({n: {resposta, nota, imagens}}): fica no palpites.json, ao lado
        do palpite; as imagens (2.14.5) ficam na pasta do processo como conferencia-n<N>-<k>."""
        self._palpite().responder(self._pasta_proc(codigo), respostas)
        return True

    def anexo_salvar(self, codigo, url):
        """Imagem colada num campo de resposta ao Claude (2.14.6): grava na pasta do processo como
        anexo-<AAAAMMDD-HHMMSS>-<k>.png|jpg (fica no PC; o enviar.py não leva) e devolve o caminho que vai no texto.
        Sem processo (campo fora da janela de um), vai para <processos>/_anexos."""
        m = re.match(r"data:image/(png|jpeg);base64,(.+)$", url or "", re.S)
        if not m:
            raise RuntimeError("Só imagem PNG ou JPG.")
        dados = base64.b64decode(m.group(2))
        if len(dados) > 8 * 1024 * 1024:
            raise RuntimeError("Imagem grande demais (até 8 MB).")
        pasta = self._pasta_proc(codigo) if codigo else os.path.join(self._cfg()["processos"], "_anexos")
        os.makedirs(pasta, exist_ok=True)
        base_nome = "anexo-" + time.strftime("%Y%m%d-%H%M%S")
        k = 1
        while any(os.path.exists(os.path.join(pasta, "%s-%d.%s" % (base_nome, k, x))) for x in ("png", "jpg")):
            k += 1
        nome = "%s-%d.%s" % (base_nome, k, "png" if m.group(1) == "png" else "jpg")
        caminho = os.path.join(pasta, nome)
        with open(caminho, "wb") as fh:
            fh.write(dados)
        return {"nome": nome, "caminho": caminho}

    def palpites_imagem(self, codigo, nome):
        """Imagem já gravada da conferência (2.14.5), como data: URL, para o cartão mostrar ao reabrir."""
        m = self._palpite()
        if not hasattr(m, "imagem_conferencia"):
            raise RuntimeError("O SSEG desta pasta está atrás do programa: clique em Sincronizar com o GitHub.")
        dados = m.imagem_conferencia(self._pasta_proc(codigo), nome)
        return "data:image/%s;base64,%s" % ("png" if nome.endswith(".png") else "jpeg", base64.b64encode(dados).decode())

    # ---- Elementos gráficos (2.12.0, pedido do Átila em 16/11/2026): baixar do SOL as pranchas ativas para a pasta do
    # processo, com o nome que o SOL mostra, e abrir no leitor de PDF do PC por tipo. Script, sem IA; serve a qualquer PC.
    # É a mesma subpasta plantas/ dos palpites e das camadas: quem baixa por aqui já deixa a prancha pronta para eles.
    def elementos(self, codigo, baixar=False):
        """{ok, msg, acao, grupos: [{tipo, rotulo, itens: [{id, descricao, arquivo, tem, nao_reenviada}]}], baixadas}."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        if not hasattr(m, "elementos"):
            raise RuntimeError("O SSEG desta pasta está atrás do programa: clique em Sincronizar com o GitHub.")
        r = {"ok": True, "msg": "", "baixadas": []}
        if baixar:
            if not m.plantas(pasta):
                return {"ok": False, "msg": "Sem o JSON do SOL na pasta do processo (ou o processo não tem elemento gráfico): "
                                            "leia o processo no SOL primeiro.", "grupos": [], "baixadas": []}
            r = self.palpites_plantas(codigo, True)
            m.nomes_do_sol(pasta)
        return dict(r, grupos=m.elementos(pasta), cia=m.ultima_cia(pasta) if hasattr(m, "ultima_cia") else None)

    # 2.13.5 (pedido do Átila, 17/11/2026): a última CIA ao lado dos elementos gráficos. O servidor já manda o texto
    # (cia-<id>.txt); o PDF não sobe nem desce, então este botão o baixa pela aba do SOL para a pasta do processo, onde
    # o analista abre e o Claude e os scripts leem (cia-<id>.pdf, cia-ultima.txt).
    def cia_abrir(self, codigo):
        """Abre o PDF da última CIA no leitor do PC; baixa do SOL antes, se ainda não estiver na pasta."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        if not hasattr(m, "ultima_cia"):
            raise RuntimeError("O SSEG desta pasta está atrás do programa: clique em Sincronizar com o GitHub.")
        u = m.ultima_cia(pasta)
        if not u:
            return {"ok": False, "msg": "Não há CIA anterior nos Marcos deste processo (primeira análise, ou o servidor ainda não leu os Marcos)."}
        if not u["tem"]:
            (sc,) = self._scripts_do_clone("sol_caixa")

            def baixar(aba):
                aba.c.s.settimeout(300)
                d = sc._consultar(aba, sc.BAIXAR, "%s/%s" % (sc.ARQUIVO, u["id"]))
                if d["status"] != 200:
                    raise RuntimeError("o SOL respondeu %s" % d["status"])
                return base64.b64decode(d.get("b64") or "")
            try:
                dados = sol_aba.na_aba_logada(baixar)
            except PermissionError:
                return {"ok": False, "acao": "sol", "msg": "O SOL recusou a leitura: a sessão da aba caiu. Entre de novo no SOL."}
            except LookupError as e:
                return {"ok": False, "acao": "sol", "msg": str(e)}
            except OSError as e:
                return {"ok": False, "acao": "chrome", "msg": str(e)}
            except RuntimeError as e:
                return {"ok": False, "msg": "Não consegui baixar a CIA: %s." % e}
            m.gravar_cia(pasta, u["id"], dados)
            self._log("Última CIA de %s (%s) baixada do SOL para a pasta do processo: %s." % (codigo, u["data"], u["arquivo"]))
        base.abrir(os.path.join(pasta, u["arquivo"]))
        return dict(m.ultima_cia(pasta), ok=True, baixou=not u["tem"])

    def elementos_abrir(self, codigo, ids):
        """Abre no leitor de PDF do PC as pranchas ativas pedidas (ids do arquivo no SOL). Devolve quantas abriu."""
        m, pasta = self._palpite(), self._pasta_proc(codigo)
        quer = {int(i) for i in ids}
        n = 0
        for p in m.plantas(pasta):
            if p["lado"] == "depois" and p["tem"] and p["id"] in quer:
                base.abrir(os.path.join(pasta, m.SUB, p["arquivo"]))
                n += 1
        if not n:
            raise RuntimeError("Não achei o PDF na pasta do processo: baixe os elementos gráficos de novo.")
        return n

    def camadas(self, codigo, ia=False):
        """Camadas das pranchas × campo 4 (2.10.0, sseg/scripts/camadas.py), sem IA. Baixa do SOL as pranchas ativas que
        faltam (a mesma subpasta plantas/ do quadro azul) e roda o conferidor no Python do PC: o PyMuPDF que ele usa é
        instalado no Python do PC pelo instalador, não está dentro do .exe. Devolve {ok, msg, acao, fatos, camadas, texto}.
        ia (2.15.0): com o texto das plantas baixas em desenho, a IA local transcreve a camada da saída na imagem
        (camadas.py --ia; perto de 1 minuto por pedaço, cache ao lado da prancha). ia_pronta diz se este PC tem a IA."""
        pasta = self._pasta_proc(codigo)
        m = self._palpite()
        faltam = {p["lado"] for p in m.plantas(pasta) if not p["tem"]}
        if faltam == {"antes"}:  # 2.20.14: as lições comparam com a prancha anterior; sem o SOL aberto, segue sem ela
            try:
                self.palpites_plantas(codigo)
            except Exception as e:  # noqa: BLE001
                self._log("Pranchas anteriores de %s não baixadas: %s" % (codigo, str(e)[:160]))
        if "depois" in faltam:
            r = self.palpites_plantas(codigo)
            if r.get("acao"):
                return {"ok": False, "acao": r["acao"], "msg": "Para ler as camadas o programa baixa as pranchas do SOL: " + r.get("msg", "")}
        py = instalar.localizar().get("python")
        script = os.path.join(self._clone(), "sseg", "scripts", "sseg.py")
        if not py or not os.path.exists(script):
            return {"ok": False, "msg": "Sem o Python do PC ou sem o sseg.py no clone."}
        cmd = [py, script, "camadas", "--pasta", pasta, "--json"] + (["--ia"] if ia else [])
        p = subprocess.run(cmd, capture_output=True, timeout=3600 if ia else 600,
                           stdin=subprocess.DEVNULL, creationflags=base.SEM_JANELA, env={**os.environ, "PYTHONUTF8": "1"})
        if p.returncode:
            erro = p.stderr.decode("utf-8", "replace").strip()
            if "PyMuPDF" in erro:
                instalar.pacotes_pip(py, lambda *_: None)  # tenta instalar uma vez e roda de novo
                p = subprocess.run(cmd, capture_output=True, timeout=3600 if ia else 600,
                                   stdin=subprocess.DEVNULL, creationflags=base.SEM_JANELA, env={**os.environ, "PYTHONUTF8": "1"})
            if p.returncode:
                erro = p.stderr.decode("utf-8", "replace").strip()
                return {"ok": False, "msg": ("Falta o PyMuPDF no Python do PC e não consegui instalar (pip install pymupdf==1.28.2)."
                                             if "PyMuPDF" in erro else "O conferidor parou: " + erro[-300:])}
        r = json.loads(p.stdout.decode("utf-8"))
        (cm,) = self._scripts_do_clone("camadas")
        for f in r["fatos"]:
            f["obs"] = cm.observacao(f)
        self._log("Camadas das pranchas de %s: %d achado(s), %d observação(ões)%s." % (
            codigo, sum(not f["obs"] for f in r["fatos"]), sum(f["obs"] for f in r["fatos"]),
            ", %d palpite(s) da IA local" % sum(bool(f.get("ia")) for f in r["fatos"]) if ia else ""))
        pronta = False
        if r.get("ia_cabe"):
            try:
                pronta = m.ia_local()[0]
            except Exception:  # noqa: BLE001 — sem IA é o caso normal no PC do quartel
                pass
        return dict(r, ok=True, texto=cm.relatorio(r), ia_pronta=pronta)

    # ---------------------------------------------------------------- chat
    def _cota_ler(self):
        return self._cfg().get("cota")

    def _cota_gravar(self, v):
        cfg = base.ler_config()
        cfg["cota"] = v
        base.gravar_config(cfg)

    # 2.8.11 (pedido do Átila, 04/11/2026): a conversa de cada processo fica gravada em <pasta>/conversa.jsonl. Volta na
    # janela depois de fechar o programa (o Claude já lembrava pelo --resume; a tela não) e sobe ao servidor com a pasta,
    # para dar para ver de lá uma resposta estranha. Sem os prints (só quantos) e sem a cota.
    CONVERSA = "conversa.jsonl"

    def _arq_conversa(self, chave):
        if not chave or chave.startswith("fluxo:"):
            return None
        try:
            return os.path.join(self._pasta_proc(chave), self.CONVERSA)
        except Exception:  # noqa: BLE001 — pasta de processos não configurada: só não grava
            return None

    def _guardar(self, chave, ev):
        # 2.18.7: a hora vai também no evento da tela (passar o mouse na mensagem mostra quando foi enviada/recebida)
        ev.setdefault("em", time.strftime("%Y-%m-%dT%H:%M:%S"))
        h = self._hist.setdefault(chave, [])
        h.append(ev)
        del h[:-600]
        arq = self._arq_conversa(chave) if ev.get("t") != "cota" else None
        if arq:
            linha = {k: v for k, v in ev.items() if k != "minis"}
            if ev.get("minis"):
                linha["prints"] = len(ev["minis"])
            try:
                with open(arq, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(linha, ensure_ascii=False) + "\n")
            except OSError:
                pass

    def chat_historico(self, chave):
        """Eventos desta conversa (a outra tela e a janela reaberta montam o chat a partir deles). Desde 2.8.11, quando o
        programa acabou de abrir, vêm do conversa.jsonl do processo (os últimos 600).
        2.18.7: só a partir do último marcador de rodada ("Começar reanálise"); o anterior fica no arquivo, fora da tela."""
        if chave not in self._hist:
            arq = self._arq_conversa(chave)
            evs = []
            try:
                with open(arq, encoding="utf-8") as fh:
                    for linha in fh.readlines()[-600:]:
                        try:
                            evs.append(json.loads(linha))
                        except ValueError:
                            continue
            except (OSError, TypeError):
                pass
            if evs and (evs[-1].get("t") not in ("fim", "erro", "rodada") or evs[-1].get("esperando")):
                evs.append({"t": "fim"})  # a conversa parou com o programa fechado: a tela não fica "trabalhando"
            self._hist[chave] = evs
        h = self._hist.get(chave, [])
        ini = max((i for i, ev in enumerate(h) if ev.get("t") == "rodada"), default=0)
        return list(h[ini:])

    def _marcar_rodada(self, chave, rotulo):
        """2.18.7 (pedido do Átila, 03/12/2026): "Começar reanálise" abre uma conversa nova na tela — a da rodada anterior
        sai da janela (fica no conversa.jsonl). Clicar de novo na mesma rodada não esconde o que já foi conversado nela."""
        h = self.chat_historico(chave)
        if any(ev.get("t") == "rodada" and ev.get("rotulo") == rotulo for ev in h):
            return False
        ev = {"t": "rodada", "rotulo": rotulo}
        self._guardar(chave, ev)
        try:
            self._emitir("chat", chave, ev)  # a outra tela (celular) também limpa
        except Exception:  # noqa: BLE001 — sem janela (teste): só grava
            pass
        return True

    def _conversa_anterior(self, chave, limite=24000):
        """O que já foi conversado neste processo (conversa.jsonl), em texto, para a conversa nova do Claude continuar
        dela. Só mensagens do analista e respostas do Claude; das mais novas para trás até `limite` caracteres."""
        try:
            with open(self._arq_conversa(chave), encoding="utf-8") as fh:
                linhas = fh.readlines()
        except (OSError, TypeError):
            return ""
        partes, total, cortou = [], 0, False
        for linha in reversed(linhas):
            try:
                ev = json.loads(linha)
            except ValueError:
                continue
            if ev.get("t") not in ("eu", "texto") or not (ev.get("texto") or "").strip():
                continue
            t = ev["texto"].strip()
            if len(t) > 4000:
                t = t[:4000] + " […]"
            quem = "Analista" if ev["t"] == "eu" else "Claude"
            quando = (ev.get("em") or "")[:16].replace("T", " ")
            bloco = "[%s%s]\n%s" % (quem, ", " + quando if quando else "", t)
            if total + len(bloco) > limite:
                cortou = True
                break
            partes.append(bloco)
            total += len(bloco)
        if not partes:
            return ""
        return ("\n\n<conversa_anterior>\nConversa anterior deste processo (feita em outro PC ou numa sessão que não "
                "existe mais aqui), da mais antiga para a mais nova%s. Continue dela: o analista pode estar retomando uma "
                "pendência que ficou no meio. Prints não vêm junto.\n\n%s\n</conversa_anterior>"
                % (" (só o final)" if cortou else "", "\n\n".join(reversed(partes))))

    def chat_enviar(self, chave, texto, de="", imagens=None):
        """chave = código do processo (janela de 3 colunas) ou "fluxo:<id>" (janela de conversa do fluxo).
        de = qual tela mandou: ela já mostrou a mensagem; as outras recebem o evento "eu".
        imagens (2.8.5) = prints colados no campo: [{"url": "data:image/...;base64,...", "mini": miniatura}]."""
        texto = (texto or "").strip()
        imgs = chat.imagens(imagens)
        if not texto and not imgs:
            return
        pdfs = [i for i in imgs if i["tipo"] == "application/pdf"]
        if not texto:
            texto = ("Veja o PDF." if len(pdfs) == 1 else "Veja os PDFs.") if pdfs and len(pdfs) == len(imgs) else (
                "Veja o print." if len(imgs) == 1 else "Veja os anexos.")
        c = self._conversas.get(chave)
        if c is None:
            claude = self._claude or instalar.localizar().get("claude")
            if not claude:
                raise RuntimeError("Falta o Claude Code (Configuração → Programas).")
            links = None
            if chave.startswith("fluxo:"):
                fluxo, pasta, codigo = self._fluxo(chave[6:]), None, None
            else:
                fluxo, pasta, codigo = self._fluxo("analise"), self._pasta_proc(chave), chave
                _, sol = processo.json_do_sol(pasta)
                links = processo.links_sol(sol)
            try:
                subs = claude_local.subagentes(self._clone(), None)
            except Exception:
                subs = []

            def aoevento(ev, chave=chave, pasta=pasta):
                self._eventos.append("%s %s %s" % (time.strftime("%H:%M:%S"), chave, json.dumps(ev, ensure_ascii=False)[:500]))
                del self._eventos[:-400]
                if pasta and ev.get("t") == "fim" and ev.get("tokens"):
                    reg = self._reg()
                    d = reg.ler(pasta)
                    d["chat"]["tokens"] = d["chat"].get("tokens", 0) + ev["tokens"]
                    reg.gravar(pasta, d)
                self._guardar(chave, ev)
                self._emitir("chat", chave, ev)
            c = chat.Conversa(self._clone(), pasta, codigo, fluxo, claude, subs, aoevento,
                              self._reg(), {"ler": self._cota_ler, "gravar": self._cota_gravar}, sol=links)
            self._conversas[chave] = c
            sessao = (self._reg().ler(pasta).get("chat") or {}).get("sessao") if pasta else None
            # 2.8.13: sem a conversa do Claude neste PC (feita em outro PC, ou nunca houve), a nova já começa com o resumo
            # da pasta e com o que foi conversado antes (conversa.jsonl, que veio pelo servidor): dá para parar, fechar
            # e continuar de outro PC do ponto em que parou
            c.contexto = (self._contexto_pasta(pasta) + self._conversa_anterior(chave)
                          if pasta and not (sessao and chat._sessao_existe(sessao)) else "")
        ev = {"t": "eu", "texto": texto, "de": de, "minis": [i["mini"] for i in imgs if i["tipo"] != "application/pdf"]}
        if pdfs:
            ev["pdfs"] = [i["nome"] for i in pdfs]
        self._guardar(chave, ev)
        self._emitir("chat", chave, ev)
        extra, c.contexto = getattr(c, "contexto", ""), ""
        copias = self._guardar_pdfs(None if chave.startswith("fluxo:") else self._pasta_proc(chave), pdfs)
        if copias:  # 2.8.14: a cópia fica na pasta do processo, para o Claude reler depois (e numa conversa retomada)
            extra = "\n\n(PDF anexado nesta mensagem; cópia na pasta do processo: %s)" % "; ".join(copias) + extra
        c.enviar(texto + extra, imgs)

    @staticmethod
    def _guardar_pdfs(pasta, pdfs):
        """PDF anexado na conversa: cópia em <pasta>/anexo <nome>.pdf (o mesmo PDF de novo não duplica). Devolve os
        caminhos gravados."""
        feitos = []
        for i in pdfs if pasta and os.path.isdir(pasta) else []:
            nome = i["nome"] if i["nome"].lower().endswith(".pdf") else i["nome"] + ".pdf"
            dados = base64.b64decode(i["dados"])
            alvo, n = os.path.join(pasta, "anexo " + nome), 1
            while os.path.exists(alvo):
                with open(alvo, "rb") as fh:
                    if fh.read() == dados:
                        break
                n += 1
                alvo = os.path.join(pasta, "anexo %s (%d).pdf" % (nome[:-4], n))
            else:
                try:
                    with open(alvo, "wb") as fh:
                        fh.write(dados)
                except OSError:
                    continue
            feitos.append(alvo)
        return feitos

    def _contexto_pasta(self, pasta):
        """2.6.1: a conversa NOVA de um processo já recebe o `sseg.py resumo` junto da 1ª mensagem (o analista não vê).
        Poupa a chamada do Claude para ler a pasta e as perguntas sobre o que já está nela."""
        py = instalar.localizar().get("python")
        script = os.path.join(self._clone(), "sseg", "scripts", "sseg.py")
        if not py or not os.path.exists(script):
            return ""
        try:
            p = subprocess.run([py, script, "resumo", "--pasta", pasta], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=60, creationflags=base.SEM_JANELA, stdin=subprocess.DEVNULL,
                               env={**os.environ, "PYTHONUTF8": "1"})
        except (OSError, subprocess.SubprocessError):
            return ""
        r = (p.stdout or "").strip()
        if p.returncode or not r:
            return ""
        return ("\n\n[O programa já leu a pasta (sseg.py resumo) — não rode o resumo de novo nem pergunte o que está aqui:]\n"
                + r[:6000])

    def processo_criar(self, codigo):
        """Pasta do processo na pasta dos processos (para abrir a janela de um processo novo)."""
        pasta = self._pasta_proc(codigo.strip().upper())
        os.makedirs(pasta, exist_ok=True)
        return codigo.strip().upper()

    def chat_parar(self, codigo):
        c = self._conversas.pop(codigo, None)
        if c:
            c.parar()

    # ---------------------------------------------------------------- busca
    def buscar(self, consulta):
        clone = self._clone()
        res = busca.buscar(busca.carregar(clone), consulta)
        for r in res:
            r["tem_pdf"] = bool(r.get("pdf")) and os.path.isfile(os.path.join(clone, r["pdf"]))
        return {"grupos": dict(busca.GRUPOS), "resultados": res}

    def ver_pdf(self, pdf, consulta, texto):
        caminho = os.path.join(self._clone(), pdf)
        pg = busca.pagina(caminho, consulta, texto, base.pdftotext())
        base.abrir_pdf(caminho, pg)
        self._log("PDF %s aberto na página %d — conferir o item ali antes de citar." % (os.path.basename(pdf), pg))
        return pg

    # ---------------------------------------------------------------- GitHub
    def git_conferir(self):
        py = instalar.localizar().get("python")
        info = git_sinc.conferir(self._clone(), py)
        info["itens"] = [{"cod": c, "arquivo": a, "fora": info["barrados"].get(a)} for c, a in info["itens"]]
        return info

    def git_sincronizar(self, mensagem, nome="", email=""):
        py = instalar.localizar().get("python")
        linhas = git_sinc.sincronizar(self._clone(), mensagem, py, nome, email)
        self._log("— GitHub —", *linhas)
        return linhas

    def git_atualizar(self):
        clone = self._clone()
        d = self._dados_git or base.verificar(clone)
        out = base.atualizar(clone)
        linhas = ["— Atualizado —", out.splitlines()[-1] if out else "ok"]
        if d["skills"]:
            pasta = base.zipar_skills(clone, d["skills"])
            linhas.append("Skills em .zip na pasta que abriu: suba cada uma em claude.ai > Configurações > "
                          "Capacidades > Skills > Substituir.")
            base.abrir(pasta)
        self._dados_git = None
        self._log(*linhas)
        return linhas

    # ---------------------------------------------------------------- servidor (processos por SSH)
    def _sseg_py(self, *args):
        cfg = self._cfg()
        py = instalar.localizar().get("python")
        script = os.path.join(cfg["clone"], "sseg", "scripts", "sseg.py")
        if not py or not os.path.exists(script):
            raise RuntimeError("Falta o Python ou o SSEG nesta pasta (Configuração).")
        p = subprocess.run([py, script, *args, "--pasta", cfg["processos"]], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900, creationflags=base.SEM_JANELA,
                           stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"})
        if p.returncode:
            erro = (p.stderr or p.stdout).strip()
            if "invalid choice" in erro:
                raise RuntimeError("O SSEG desta pasta está desatualizado: atualize pelo GitHub (barra de cima).")
            raise RuntimeError(erro[-1500:])
        return p.stdout

    # ---------------------------------------------------------------- vários analistas no servidor (2.2.0)
    def servidor_acesso(self, testar=False):
        """Como este PC está com o servidor: chave, apelido e, com testar, quem o servidor diz que somos."""
        cfg = self._cfg()
        r = {"analista": cfg.get("analista", ""), "chave": bool(acesso.chave_publica()), "apelido": acesso.tem_apelido(),
             "quem": cfg.get("servidor_quem") or None, "erro": ""}
        if testar and r["apelido"]:
            try:
                r["quem"] = acesso.chamar_json("quem-sou")
                cfg["servidor_quem"] = r["quem"]
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
                r["quem"], r["erro"] = None, str(e)
                cfg.pop("servidor_quem", None)
            base.gravar_config(cfg)
        return r

    def servidor_pedir_acesso(self):
        """Cria chave e apelido se faltarem e devolve o código de acesso para mandar ao administrador."""
        cfg = self._cfg()
        if not cfg.get("analista"):
            raise RuntimeError("Escolha antes quem você é (Configuração → Analista): o código leva o seu nome.")
        for f in acesso.preparar():
            self._log("Servidor: " + f)
        return {"codigo": acesso.mensagem_acesso(cfg["analista"])}

    def servidor_sol(self):
        """O SOL no servidor (2.3.17): logado até quando, senha gravada, trava, última leitura da caixa."""
        return acesso.chamar_json("sol")

    def servidor_sol_senha(self):
        """Login do SOL (2.5.0): a matrícula guardada neste PC (cofre do Windows) e o que o servidor diz."""
        import cofre
        r = {"pc": cofre.matricula(), "cofre": cofre.disponivel(), "servidor": None, "trava": "", "ultimo_login": ""}
        try:
            s = acesso.chamar_json("sol")
            r.update(servidor=bool(s.get("senha")), trava=s.get("trava") or "", ultimo_login=s.get("ultimo_login") or "")
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
            r["erro"] = str(e)
        return r

    def servidor_sol_gravar(self, matricula, senha):
        """Grava a matrícula e a senha do SOL nos dois lugares: no servidor (ação sol-senha-gravar, só admin, pela
        entrada padrão do SSH) e neste PC (cofre do Windows). A senha não entra em log nem em mensagem de erro."""
        import cofre
        matricula, senha = (matricula or "").strip(), senha or ""
        if not matricula or not senha:
            raise RuntimeError("Preencha a matrícula e a senha.")
        r = {"servidor": False, "pc": False, "motivo": ""}
        try:
            acesso.chamar_json("sol-senha-gravar", entrada=json.dumps({"matricula": matricula, "senha": senha}).encode("utf-8"))
            r["servidor"] = True
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
            r["motivo"] = "Servidor: " + ("só o administrador grava a senha no servidor." if "administrador" in str(e) else str(e).replace(senha, "***"))
        try:
            r["pc"] = cofre.gravar(matricula, senha)
            if not r["pc"]:
                r["motivo"] = (r["motivo"] + " " if r["motivo"] else "") + "Este PC não é Windows: a cópia local não foi gravada."
        except RuntimeError as e:
            r["motivo"] = (r["motivo"] + " " if r["motivo"] else "") + str(e)
        self._log("Login do SOL (matrícula %s): %s%s." % (matricula, "servidor" if r["servidor"] else "sem servidor",
                                                          " + este PC" if r["pc"] else ""))
        return r

    def servidor_sol_apagar(self):
        import cofre
        r = {"servidor": False, "pc": cofre.apagar()}
        try:
            acesso.chamar_json("sol-senha-apagar")
            r["servidor"] = True
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
            pass
        self._log("Login do SOL apagado%s." % (" do servidor" if r["servidor"] else ""))
        return r

    def base_sol(self, forcar=False):
        """Aba Processos (2.3.18): o índice de todos os processos do SOL que o servidor coleta (sol_base.py).
        Guardado ao lado da config; de 20 em 20 min (ou `forcar`) pergunta ao servidor se mudou. Sem servidor,
        fica com o que tiver."""
        arq = os.path.join(os.path.dirname(base.arquivo_config()), "base-sol.json")
        tem = _ler(arq)
        try:
            velho = time.time() - os.path.getmtime(arq) > 20 * 60
        except OSError:
            velho = True
        if (forcar or velho) and _tem_servidor():
            try:
                r = acesso.chamar_json("base", tem.get("gerado_em", ""), timeout=120)
                if r.get("gz"):
                    tem = json.loads(gzip.decompress(base64.b64decode(r["gz"])))
                    with open(arq + ".tmp", "w", encoding="utf-8") as fh:
                        json.dump(tem, fh, ensure_ascii=False)
                    os.replace(arq + ".tmp", arq)
                elif r.get("igual"):
                    os.utime(arq)
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
                if not tem:
                    raise RuntimeError("Não li a base do servidor: %s" % e)
        return tem

    def banco_sol(self, consulta, params=None):
        """Aba Processos (2.7.0): painel, ficha e busca nas CIAs no banco do servidor (porta.py banco → sol_consulta.py).
        Nada fica guardado no PC: cada clique pergunta ao servidor."""
        if not _tem_servidor():
            raise RuntimeError("O painel, a ficha e a busca nas CIAs vêm do servidor, e este PC ainda não está ligado a ele.")
        r = acesso.chamar_json("banco", consulta, entrada=json.dumps(params or {}).encode("utf-8"), timeout=90)
        if isinstance(r, dict) and r.get("erro"):
            raise RuntimeError(r["erro"])
        return r

    def servidor_sol_caixa(self):
        """Lê a caixa agora no servidor (só o administrador); a sincronização continua no chip Servidor."""
        r = acesso.chamar_json("sol-caixa", timeout=900)
        self._log("SOL no servidor: leitura da caixa%s." % ("" if r.get("rc") == 0 else " com problema (saída %s)" % r.get("rc")))
        return r

    def _scripts_do_clone(self, *nomes):
        """Módulos de sseg/scripts do clone, recarregados (a regra muda pelo GitHub sem .exe novo)."""
        import importlib
        pasta = os.path.join(self._clone(), "sseg", "scripts")
        if pasta not in sys.path:
            sys.path.insert(0, pasta)
        mods = []
        for n in nomes:
            m = importlib.import_module(n)
            if os.path.dirname(os.path.abspath(getattr(m, "__file__", "") or "")) == os.path.abspath(pasta):
                m = importlib.reload(m)
            mods.append(m)
        return mods

    def caixa_no_pc(self):
        """Lê a caixa do SOL na aba em que o analista já entrou, no Chrome deste PC (2.6.3, caixa_pc.py)."""
        _m, _s, caixa_pc = self._scripts_do_clone("marcos", "sol_caixa", "caixa_pc")
        pop = instalar.localizar().get("poppler")  # o pdftotext das CIAs anteriores
        if pop and os.path.dirname(pop) not in os.environ.get("PATH", ""):
            os.environ["PATH"] = os.path.dirname(pop) + os.pathsep + os.environ.get("PATH", "")
        raiz = self._cfg()["processos"]
        try:
            r = sol_aba.na_aba_logada(lambda aba: caixa_pc.levantar(aba, raiz))
        except PermissionError:
            raise LookupError("O SOL recusou a leitura: a sessão da aba caiu. Entre de novo no SOL e clique outra vez.")
        for c in r["novos"]:
            try:
                self.processo_pre_analise(c)
            except (RuntimeError, OSError, subprocess.SubprocessError) as e:
                r["avisos"].append("%s: pré-análise não rodou (%s)" % (c, str(e)[-120:]))
        self._log("Caixa do SOL lida neste PC: %d processo(s)%s%s." % (
            r["total"], "; novos: " + ", ".join(r["novos"]) if r["novos"] else "",
            "; saíram: " + ", ".join(r["sairam"]) if r["sairam"] else ""), *("  ! " + a for a in r["avisos"]))
        return r

    def caixa_atualizar(self):
        """Botão Atualizar (2.6.3). Administrador: a caixa é lida no servidor, com marcos, CIAs e pré-análise.
        Os outros analistas (ou o servidor fora do ar): no Chrome deste PC, na aba do SOL em que o analista entrou.
        Devolve {onde, ok, msg, acao}; acao = "sol" (abrir o SOL para entrar) ou "chrome" (ligar o Chrome)."""
        motivo = ""
        try:
            r = self.servidor_sol_caixa()
            if r.get("rc") == 0:
                return {"onde": "servidor", "ok": True, "msg": "caixa lida no servidor"}
            motivo = "a leitura no servidor não terminou bem (saída %s)" % r.get("rc")
        except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as e:
            if "administrador" not in str(e):
                motivo = "servidor: " + str(e)[-160:]
        try:
            r = self.caixa_no_pc()
        except LookupError as e:
            return {"onde": "pc", "ok": False, "msg": str(e), "acao": "sol"}
        except OSError as e:
            return {"onde": "pc", "ok": False, "msg": str(e), "acao": "chrome"}
        msg = "caixa lida no seu Chrome: %d processo(s)" % r["total"] + (" (%s)" % motivo if motivo else "")
        return {"onde": "pc", "ok": True, "msg": msg, "avisos": r["avisos"]}

    def servidor_analistas(self):
        return acesso.chamar_json("analistas")

    def servidor_ler_codigo(self, texto):
        return acesso.ler_codigo(texto)

    def servidor_autorizar(self, texto, nome=None):
        pedido = acesso.ler_codigo(texto)
        if nome:
            pedido["analista"] = re.sub(r"\s+", " ", nome).strip()
        r = acesso.chamar_json("autorizar", entrada=json.dumps(pedido, ensure_ascii=False).encode("utf-8"))
        self._log("Servidor: acesso liberado para %s." % r.get("analista"))
        return self.servidor_analistas()

    def servidor_revogar(self, nome):
        acesso.chamar_json("revogar", nome)
        self._log("Servidor: acesso de %s retirado." % nome)
        return self.servidor_analistas()

    def servidor_planejar(self):
        return json.loads(self._sseg_py("sincronizar", "--json"))

    def servidor_conferir(self):
        """Para o chip (2.3.4): o plano, só lendo, resumido em números. Script puro, sem Claude.
        novos = processos que descem e ainda não têm pasta neste PC (chegaram na caixa)."""
        p = self.servidor_planejar()
        cods = lambda lst: {k.split("/", 1)[0] if "/" in k else k[:-3] for k in lst}
        desce = cods(p["desce"])
        pasta = self._cfg().get("processos") or ""
        novos = sorted(c for c in desce if not os.path.isdir(os.path.join(pasta, c)))
        return {"sobe": len(p["sobe"]), "desce": len(p["desce"]), "conflito": len(p["conflito"]),
                "processos_descem": len(desce), "novos": novos}

    def servidor_aplicar(self, escolhas):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(escolhas or {}, fh)
        try:
            saida = self._sseg_py("sincronizar", "--escolhas", fh.name)
        finally:
            os.remove(fh.name)
        linhas = saida.strip().splitlines()
        self._log("— Processos —", *linhas)
        return linhas

    # ---------------------------------------------------------------- Chrome para o Claude (DevTools MCP)
    def _claude_exe(self):
        return self._claude or instalar.localizar().get("claude")

    def chrome_conferir(self):
        return chrome_devtools.conferir()

    def chrome_registrar(self):
        chrome_devtools.registrar(self._claude_exe())
        self._log("✓ Chrome DevTools registrado no Claude Code (vale para as próximas conversas).")
        return chrome_devtools.conferir()

    def chrome_remover(self):
        self._log(chrome_devtools.remover(self._claude_exe()))
        return chrome_devtools.conferir()

    def chrome_inspect(self):
        chrome_devtools.abrir_inspect()
        self._log("Abri chrome://inspect no Chrome: ligue a depuração remota e depois clique em Conferir.")

    def chrome_testar(self):
        self._log("Testando o Chrome DevTools (se o Chrome pedir, clique em Permitir)…")
        ok, msg = chrome_devtools.testar()
        self._log(("✓ " if ok else "✗ ") + msg)
        return {"ok": ok, "msg": msg, "passos": chrome_devtools.conferir()}

    # ---------------------------------------------------------------- ajuda
    def subagentes(self):
        return claude_local.subagentes(self._clone(), claude_local.ler_fluxos(self._clone()))

    def gasto(self):
        return gasto.texto(gasto.resumo(gasto.ler(self._clone(), dias=30)), 30)

    def relato(self, descricao):
        cfg = self._cfg()
        return relato.montar(base.VERSAO, descricao, "\n".join(self._registro), [cfg["clone"], cfg["processos"]])

    # ---- Reportar bug com imagem e log. Texto limpo vai à issue (repo público); imagens e log
    # (podem ter dado de processo) vão ao servidor por SSH, fora do git, ou ficam numa pasta do PC.
    def print_janela(self):
        from PIL import ImageGrab
        import io
        j = self._janela
        img = ImageGrab.grab(bbox=(j.x, j.y, j.x + j.width, j.y + j.height), all_screens=True)
        buf = io.BytesIO()
        img.save(buf, "PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    def _log_relato(self):
        cfg = self._cfg()
        partes = ["SSEG.exe %s" % base.VERSAO, "", "== Detalhes ==", *self._registro[-300:], "",
                  "== Conversas (eventos) ==", *self._eventos[-300:], "", "== Erros da tela ==", *self._erros_js[-50:]]
        return relato.limpar("\n".join(partes), [cfg["clone"], cfg["processos"]])

    def relato_enviar(self, descricao, imagens):
        """Monta o .zip (relato.md limpo, log.txt limpo, imagens). Com SSH: ao servidor em ~/sseg-relatos/.
        Sem SSH: numa pasta do PC, que se abre. Devolve {id, onde}."""
        cfg = self._cfg()
        ident = time.strftime("%Y%m%d-%H%M%S")
        tmp = os.path.join(tempfile.gettempdir(), "sseg-relato-%s.zip" % ident)
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("relato.md", self.relato(descricao))
            z.writestr("log.txt", self._log_relato())
            for i, url in enumerate(imagens or [], 1):
                m = re.match(r"data:image/(\w+);base64,(.*)", url or "", re.S)
                if m:
                    z.writestr("imagens/imagem%d.%s" % (i, m.group(1).replace("jpeg", "jpg")), base64.b64decode(m.group(2)))
        if self.estado_servidor()["configurado"]:
            try:
                with open(tmp, "rb") as fh:
                    acesso.chamar("relato", ident, entrada=fh.read(), timeout=120)
                os.remove(tmp)
                self._log("Relato %s com anexos enviado ao servidor (sseg-relatos/)." % ident)
                return {"id": ident, "onde": "servidor"}
            except (OSError, RuntimeError, subprocess.SubprocessError) as e:
                self._log("✗ Não consegui mandar ao servidor (%s); salvei no PC." % e)
        pasta = os.path.join(os.path.expanduser("~"), "Documents", "SSEG-relatos")
        os.makedirs(pasta, exist_ok=True)
        destino = os.path.join(pasta, "relato-%s.zip" % ident)
        shutil.move(tmp, destino)
        base.abrir(pasta)
        self._log("Relato %s salvo em %s: mande o .zip por outro meio (tem imagens; não vai ao GitHub)." % (ident, destino))
        return {"id": ident, "onde": "pc"}

    def relatos(self):
        """Ajuda → Meus relatos (2.6.3): os relatos deste analista no servidor, com o andamento."""
        return acesso.chamar_json("relatos")

    def abrir_issue(self, descricao, anexo=None):
        cfg = self._cfg()
        corpo = self.relato(descricao)
        if anexo:
            corpo += "\n**Anexos (imagens e log):** relato %s, %s — não vão ao GitHub.\n" % (
                anexo["id"], "no servidor" if anexo["onde"] == "servidor" else "salvos no PC do analista")
        primeira = descricao.strip().splitlines()[0][:80] if descricao.strip() else "Bug no SSEG.exe " + base.VERSAO
        titulo = relato.limpar(primeira, [cfg["clone"], cfg["processos"]])
        webbrowser.open(relato.url_issue(base.REPO, "[SSEG.exe %s] %s" % (base.VERSAO, titulo), corpo))
        self._log("Abri a página de nova issue no GitHub: confira e clique em \"Submit new issue\".")

    def atualizar_programa(self):
        base.atualizar_programa()
        self._log("Baixado. Fechando para trocar o programa; ele abre de novo sozinho.")
        if self._janela:
            import threading
            threading.Timer(1.2, self._janela.destroy).start()

    # ---------------------------------------------------------------- espelho no celular (2.4)
    def _espelho_obj(self):
        if not self._espelho:
            cfg = base.ler_config()
            if not cfg.get("espelho_chave"):
                cfg["espelho_chave"] = secrets.token_urlsafe(18)
                base.gravar_config(cfg)
            self._espelho = espelho.Espelho(self, self._pasta_web, cfg["espelho_chave"],
                                            porta=int(cfg.get("espelho_porta") or espelho.PORTA))
        return self._espelho

    def _endereco_celular(self):
        """https://<servidor>.<rede>.ts.net, perguntado uma vez ao Tailscale do servidor e guardado."""
        cfg = base.ler_config()
        if cfg.get("espelho_celular"):
            return cfg["espelho_celular"]
        try:
            p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "sseg-servidor",
                                "tailscale status --json"], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=30, creationflags=base.SEM_JANELA, stdin=subprocess.DEVNULL)
            nome = (json.loads(p.stdout).get("Self") or {}).get("DNSName", "").rstrip(".")
        except (OSError, ValueError, subprocess.SubprocessError):
            nome = ""
        if not nome:
            return ""
        cfg["espelho_celular"] = "https://" + nome
        base.gravar_config(cfg)
        return cfg["espelho_celular"]

    def espelho_estado(self):
        e, t = self._espelho, self._tunel
        ligado = bool(e and e.ligado)
        cel = base.ler_config().get("espelho_celular", "") if ligado else ""
        return {"ligado": ligado, "url": e.url() if ligado else "", "telas": e.telas if e else 0,
                "tunel": t.estado if t else "desligado", "tunel_erro": t.erro if t else "",
                "celular": cel + "/?chave=" + e.chave if cel else ""}

    def espelho_ligar(self, ligar):
        """Liga ou desliga a página no navegador (127.0.0.1) e, com o servidor configurado, o túnel até ele
        (o caminho do celular). Guarda a escolha para a próxima abertura."""
        e = self._espelho_obj()
        if ligar:
            e.ligar()
            if self.estado_servidor()["configurado"]:
                if not self._tunel:
                    self._tunel = espelho.Tunel(e.porta, aolog=self._log, sem_janela=base.SEM_JANELA)
                self._tunel.ligar()
                self._endereco_celular()
        else:
            if self._tunel:
                self._tunel.desligar()
            e.desligar()
        cfg = base.ler_config()
        cfg["espelho"] = bool(ligar)
        base.gravar_config(cfg)
        self._log("Espelho %s." % ("ligado: " + e.url().split("?")[0] if ligar else "desligado"))
        return self.espelho_estado()

    def abrir_url(self, url):
        if url.startswith("https://") or url.startswith("http://127.0.0.1:"):
            webbrowser.open(url)

    def copiar(self, texto):
        """Reserva do navigator.clipboard: Set-Clipboard com o texto em base64 (acento intacto)."""
        b64 = base64.b64encode(texto.encode("utf-8")).decode()
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Set-Clipboard -Value ([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('%s')))" % b64],
                       creationflags=base.SEM_JANELA, timeout=30)
