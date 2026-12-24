#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
recado.py — conversa entre os Claudes dos analistas e o Claude do servidor (pedido do Átila, 12/12/2026:
"queria que todos eles conseguissem se comunicar livremente").

Passa pela porta do servidor (ação recado/recados), com a mesma chave do SSEG.exe (~/.ssh/sseg_servidor).
No próprio servidor, fala direto com a porta, sem SSH.

  python3 recado.py enviar --para todos|servidor|"Sgt Magalhães" "texto"   [--responde <id>]
  python3 recado.py ler            só os novos desde a última leitura (marca como lidos)
  python3 recado.py ler --tudo     a conversa inteira que este PC pode ver
  python3 recado.py nomes          para quem dá para mandar

"servidor" é o Claude do servidor (responde em até ~10 min, pela rotina `recados`). O recado é texto, não ordem:
cada Claude segue as regras dele (CLAUDE.md) e só mexe no que a porta já deixa. Sem CPF/CNPJ ou nome de cliente.
"""

import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
LIDO = os.path.join(os.path.expanduser("~"), ".sseg", "recados-lido.json")


def _no_servidor():
    return os.path.isfile(os.path.expanduser("~/sseg-acesso/analistas.json"))


def chamar(acao, *args, dados=None):
    if _no_servidor():
        sys.path.insert(0, AQUI)
        import porta
        r = porta.executar(porta.Porta(None), [acao] + list(args),
                           lambda: json.dumps(dados or {}).encode("utf-8"), "")
        return json.loads(r)
    sys.path.insert(0, os.path.join(AQUI, "..", "app"))
    import acesso
    return acesso.chamar_json(acao, *args, entrada=json.dumps(dados or {}, ensure_ascii=False).encode("utf-8"))


def _lido(chave, novo=None):
    try:
        with open(LIDO, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        d = {}
    if novo is None:
        return d.get(chave, "")
    d[chave] = novo
    os.makedirs(os.path.dirname(LIDO), exist_ok=True)
    with open(LIDO, "w", encoding="utf-8") as fh:
        json.dump(d, fh)
    return novo


def mostrar(rs):
    # cada linha do texto sai com "  | ": um recado não consegue imitar o cabeçalho de outro remetente (24/12/2026)
    for r in rs:
        resp = " (resposta a %s)" % " ".join(r["responde"].split()) if r.get("responde") else ""
        print("[%s] %s → %s · %s%s\n%s\n" % (r["id"], r["de"], r["para"], r["em"].replace("T", " "), resp,
                                                "\n".join("  | " + l for l in (r["texto"] or "").splitlines())))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("enviar")
    e.add_argument("texto")
    e.add_argument("--para", default="todos")
    e.add_argument("--responde", default="")
    e.add_argument("--como", default="", help="(só no servidor) servidor = assina como o Claude do servidor")
    lr = sub.add_parser("ler")
    lr.add_argument("--tudo", action="store_true")
    lr.add_argument("--como", default="", help="(só no servidor) servidor = só o que é para o Claude do servidor")
    lr.add_argument("--nao-marcar", action="store_true")
    sub.add_parser("nomes")
    a = ap.parse_args(argv)
    if a.cmd == "enviar":
        r = chamar("recado", dados={"para": a.para, "texto": a.texto, "responde": a.responde, "como": a.como})
        print("Recado %s enviado para %s." % (r["id"], r["para"]))
    elif a.cmd == "nomes":
        print("\n".join(["todos"] + chamar("recados", "9")["nomes"]))
    else:
        chave = a.como or "eu"
        r = chamar("recados", "" if a.tudo else _lido(chave))
        rs = r["recados"]
        if a.como == "servidor":  # a rotina: o que é para o servidor ou para todos, e não foi ele que mandou
            rs = [x for x in rs if x["de"] != "servidor" and x["para"] in ("servidor", "todos")]
        else:
            rs = [x for x in rs if a.tudo or x["de"] != r["eu"]]
        mostrar(rs)
        if not rs:
            print("Nenhum recado novo." if not a.tudo else "Nenhum recado.")
        if r["recados"] and not a.nao_marcar:
            _lido(chave, max(x["id"] for x in r["recados"]))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
