#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
preparar_caixa.py — deixa a reanálise pronta no servidor antes de o analista abrir o processo (30/11/2026, pedido do
Átila: "quando eu abrisse o projeto no sseg.exe o amarelo já estaria feito e o azul já poderia ter os palpites").

Roda no fim do sol_caixa.py (8h, 12h e 16h), em segundo plano, nos processos da caixa que são reanálise
(têm cia-ultima.txt). Para cada um, só o que falta:
  1. despachos de recurso e de inviabilidade (despachos.py) — o fato do histórico em cada exigência;
  2. as plantas que a última CIA analisou e as novas (palpite_local.baixar_plantas), pela sessão do SOL do servidor;
  2b. com as pranchas na pasta, a pré-análise é refeita (as lições de planta precisam delas; também quando entra lição
     nova), em pre_analise_em_dia;
  3. a IA local do PC de casa classifica, monta os fatos e dá a cor (palpite_local.automatico). PC de casa fora:
     fica para a próxima rodada; o analista vê "só pré-análise" e o Claude do chat julga com `palpite veredito`;
  4. o resumo-ia.md (resumo_ia.py), que a 1ª mensagem do chat leva;
  4b. laudo de inviabilidade em texto corrido: o quadro do checklist (laudo_quadro.py, Sonnet, uma vez por laudo);
  5. numa 2ª volta, depois de todos: o 2º palpite da IA local em 4 passos (dossie_local.py), à parte da cor.
1ª análise (sem CIA anterior, com pre-analise.txt): pranchas ativas, camadas.txt (camadas.py, sem IA), o quadro do laudo e o resumo-ia.md
com os pontos da pré-análise e as pendências abertas (primeira()).

Endereço da IA local: variável SSEG_OLLAMA ou a 1ª linha de ~/sseg-acesso/ollama.txt (fora do Git).
Uma rodada por vez (trava em processos/.preparar-caixa.lock).

  python3 preparar_caixa.py [código ...]     sem código: os da caixa (processos/.caixa/caixa.json)
"""
import fcntl
import glob
import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
PROCESSOS = os.path.normpath(os.path.join(AQUI, "..", "processos"))
if not os.environ.get("SSEG_OLLAMA"):
    try:
        with open(os.path.expanduser("~/sseg-acesso/ollama.txt"), encoding="utf-8") as fh:
            os.environ["SSEG_OLLAMA"] = fh.readline().strip()
    except OSError:
        pass
sys.path.insert(0, AQUI)
import palpite_local as pl  # noqa: E402  (lê SSEG_OLLAMA ao importar)


def _log(t):
    print("%s %s" % (time.strftime("%H:%M:%S"), t), flush=True)


def pre_analise_em_dia(cod, p):
    """(23/12/2026, ok do Átila) A pré-análise do sol_caixa.py sai antes de as pranchas baixarem: aqui, já com elas na
    pasta, refaz. Também quando entrou lição nova. Vale para os processos dos outros analistas (sem modelo)."""
    try:
        import pre_analise
        motivo = pre_analise.refazer(p)
        if not motivo:
            return ""
        pre_analise.PROCESSOS = os.path.dirname(p)
        sit, txt = pre_analise.pre_analisar(cod)
        return "pré-análise refeita (%s): %s" % (motivo, txt if sit == "feita" else sit + " " + txt)
    except Exception as e:  # noqa: BLE001 — sem ela, o resto segue
        return "pré-análise: %s" % str(e)[:80]


def preparar(cod, sessao):
    """Devolve uma linha com o que foi feito no processo."""
    p = os.path.join(PROCESSOS, cod)
    if not os.path.isdir(p):
        return ""
    if not pl.exigencias(p):
        return primeira(cod, p, sessao) if os.path.isfile(os.path.join(p, "pre-analise.txt")) else ""
    feito = []
    try:
        import despachos
        if despachos.pendentes(p):
            n, falhas = despachos.baixar(p, sessao().pdf)
            feito.append("%d despacho(s)%s" % (n, " (%d falha)" % len(falhas) if falhas else ""))
    except Exception as e:  # noqa: BLE001 — sem despacho o resto segue
        feito.append("despachos: %s" % str(e)[:80])
    if any(not x["tem"] for x in pl.plantas(p)):
        try:
            r = pl.baixar_plantas(p, sessao().pdf)
            feito.append("%d planta(s)%s" % (len(r["baixadas"]), " (%d falha)" % len(r["falhas"]) if r["falhas"] else ""))
        except Exception as e:  # noqa: BLE001
            feito.append("plantas: %s" % str(e)[:80])
    feito.append(pre_analise_em_dia(cod, p))
    sit = pl.situacao(p)
    if sit["estado"] != "palpites":  # IA local (PC de casa), sem token: vale também para os outros analistas
        n, motivo = pl.automatico(p, aviso=lambda t: None)
        feito.append(motivo or "%d palpite(s)" % n)
    feito.append(laudo(p))
    feito = [f for f in feito if f]
    try:
        import resumo_ia
        resumo_ia.gravar(p)
    except Exception:  # noqa: BLE001
        pass
    s = pl.situacao(p)
    return "%s: %s → %s (%d✓ %d? %d✗ %d sem cor)" % (cod, ", ".join(feito) or "nada a baixar", s["estado"],
                                                     s["verde"], s["ambar"], s["vermelho"], s["sem"])


def primeira(cod, p, sessao):
    """1ª análise (30/11/2026, pedido do Átila: "deixa tudo pronto na hora de entrar com o chatbot"): baixa as pranchas
    ativas, lê as camadas × campo 4 (camadas.txt, sem IA) e grava o resumo-ia.md com a abertura da 1ª análise
    (pontos da pré-análise e pendências abertas). Camadas só são lidas de novo quando chega prancha nova."""
    feito = []
    if any(not x["tem"] for x in pl.plantas(p)):
        try:
            r = pl.baixar_plantas(p, sessao().pdf, lados=("depois",))
            feito.append("%d planta(s)%s" % (len(r["baixadas"]), " (%d falha)" % len(r["falhas"]) if r["falhas"] else ""))
        except Exception as e:  # noqa: BLE001
            feito.append("plantas: %s" % str(e)[:80])
    feito.append(pre_analise_em_dia(cod, p))
    cam = os.path.join(p, "camadas.txt")
    pdfs = glob.glob(os.path.join(glob.escape(os.path.join(p, pl.SUB)), "*.pdf"))
    if pdfs and (not os.path.isfile(cam) or os.path.getmtime(cam) < max(os.path.getmtime(f) for f in pdfs)):
        try:
            import camadas
            r = camadas.processo(p)
            with open(cam, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(camadas.relatorio(r))
            feito.append("camadas: %d achado(s)" % sum(not camadas.observacao(f) for f in r["fatos"]))
        except Exception as e:  # noqa: BLE001 — sem PyMuPDF ou PDF quebrado: o resumo diz "ainda não lidas"
            feito.append("camadas: %s" % str(e)[:80])
    feito.append(laudo(p))
    feito = [f for f in feito if f]
    try:
        import resumo_ia
        resumo_ia.gravar(p)
    except Exception as e:  # noqa: BLE001
        feito.append("resumo: %s" % str(e)[:80])
    return "%s: 1ª análise, %s" % (cod, ", ".join(feito) or "nada a baixar")


SEM_MODELO = set()  # processos de outro analista: o servidor não chama modelo (main preenche)


def laudo(p):
    """Laudo de inviabilidade em texto corrido: o quadro do checklist sai pronto (laudo_quadro.py, Sonnet, uma vez por
    texto de laudo)."""
    if os.path.basename(p) in SEM_MODELO:
        return ""
    try:
        import laudo_quadro
        r = laudo_quadro.gerar(p)
        return "" if r in ("sem laudo", "já montado", "laudo rotulado: o script parte") else "laudo: " + r
    except Exception as e:  # noqa: BLE001 — sem claude no PATH ou resposta quebrada: fica o botão do checklist
        return "laudo: %s" % str(e)[:80]


def da_caixa():
    for arq in (os.path.join(PROCESSOS, ".caixa", "caixa.json"),):
        try:
            with open(arq, encoding="utf-8") as fh:
                return [i["codigo"] for i in json.load(fh).get("itens") or [] if i.get("codigo")]
        except (OSError, ValueError, KeyError):
            continue
    return []


# 11/12/2026 (Átila: "daria pra ver pela planilha os processos na caixa dele e, com o meu login, fazer a pré-análise"):
# os distribuídos e não concluídos destes analistas também são preparados, pela sessão do SOL do servidor (coleta ampla
# liberada em 17/11/2026). Sem Claude do servidor: despachos, plantas, camadas, palpite da IA local (se ligada),
# resumo-ia.md. O que pede Claude (cor do quadro azul sem a IA local, quadro do laudo) fica para o Claude do próprio
# analista, no chat do SSEG.exe dele (o resumo-ia.md já manda julgar com `palpite veredito`).
OUTROS = [n.strip() for n in os.environ.get("SSEG_PREPARAR_OUTROS", "Sd Patrick").split(",") if n.strip()]


def distribuidos(analistas):
    """Códigos com distribuicao.json de um destes analistas e sem conclusão (a planilha da distribuição)."""
    out = []
    for arq in sorted(glob.glob(os.path.join(PROCESSOS, "A*", "distribuicao.json"))):
        try:
            with open(arq, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            continue
        if d.get("analista") in analistas and not d.get("concluido"):
            out.append(os.path.basename(os.path.dirname(arq)))
    return out


def main(codigos):
    trava = open(os.path.join(PROCESSOS, ".preparar-caixa.lock"), "w")
    try:
        fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        _log("já há uma preparação rodando; esta sai.")
        return 0
    global SEM_MODELO
    if not codigos:
        codigos = da_caixa()
        SEM_MODELO = {c for c in distribuidos(OUTROS) if c not in codigos}
        codigos += sorted(SEM_MODELO)
    ses = []

    def sessao():  # só abre a sessão do SOL se algo precisar baixar
        if not ses:
            import sol_base
            ses.append(sol_base.Sessao())
        return ses[0]
    ok, motivo = pl.ia_local()
    _log("preparar reanálises: %d processo(s) · IA local: %s" % (len(codigos), "ligada" if ok else motivo))
    for c in codigos:
        try:
            linha = preparar(c, sessao)
        except Exception as e:  # noqa: BLE001 — um processo que falha não para os outros
            linha = "%s: erro %s" % (c, str(e)[:120])
        if linha:
            _log("  " + linha)
    # 01/12/2026 (Átila: "deixa os palpites da IA local lá, quero ver como ela foi"): 2º palpite da IA local, em 4
    # passos, gravado à parte (ia_local) — não muda cor nem o julgamento do Claude. Numa 2ª volta, para não atrasar a
    # preparação dos outros processos (~1 min por exigência de planta).
    if ok:
        try:
            import dossie_local
        except Exception as e:  # noqa: BLE001 — sem Pillow, fica sem o 2º palpite
            _log("  dossiê da IA local: %s" % str(e)[:80])
            return 0
        for c in codigos:
            p = os.path.join(PROCESSOS, c)
            if not (os.path.isdir(p) and pl.exigencias(p)):
                continue
            try:
                n = dossie_local.rodar(p, aviso=lambda t, c=c: _log("  %s %s" % (c, t)))
            except Exception as e:  # noqa: BLE001
                _log("  %s: dossiê falhou: %s" % (c, str(e)[:120]))
                continue
            if n:
                _log("  %s: dossiê da IA local em %d exigência(s)" % (c, n))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
