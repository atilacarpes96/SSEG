#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
correcao.py — o Claude do analista corrige um erro do SSEG no próprio PC e manda a correção ao servidor
(pedido do Átila, 02/12/2026).

Caminho de uma correção:
  1. O Claude do analista acha o erro e corrige no clone do PC (scripts, programa ou doc), sem commit.
     Correção em sseg/scripts/ já vale na hora: o SSEG.exe e o Claude rodam os scripts do clone.
  2. `correcao.py enviar` roda os testes, guarda o pacote (diff contra o GitHub) em
     sseg/processos/.correcoes/ (fora do Git) e manda pela porta do servidor (ação `correcao`).
  3. No servidor, correção que mexe no programa (sseg/app/) ganha em minutos um SSEG.exe só deste analista
     (ramo analista/<nome>/<n> → release "app-v<versão>-<nome>.<n>"); o programa dele se atualiza para ele.
  4. A rotina do servidor (conferir-correcoes, de hora em hora) confere (testes + revisão) e, aceita, põe no main
     com versão nova (correcoes.py integrar): vale para todos e não se perde na atualização. `--tipo mudanca` é
     comportamento novo: entra se a revisão aprovar; doutrina, banco, normas e skills esperam o Átila.
  5. Antes de cada `git pull` (hook da sessão, SSEG.exe), `antes-do-pull` tira do clone as correções enviadas;
     `depois-do-pull` repõe só as que o servidor ainda não aceitou nem recusou. A versão do servidor sempre vale.

Nunca entra no pacote: sseg/processos/, arquivo com código de processo (A000...) no nome, PDF, imagem,
planilha. Dado de processo não sai do PC por aqui.

USO
  python3 correcao.py pedir --titulo "..." --porque "o que acontece e por quê" [--detalhe "erro, passos"]
                                                   (o mais simples: o servidor implementa)
  python3 correcao.py enviar --titulo "Lançar no SOL sem id da análise" --porque "o que acontecia e por quê"
  python3 correcao.py enviar --tipo mudanca --titulo "..." --porque "o que muda e por que é melhor"
  python3 correcao.py status
  python3 correcao.py antes-do-pull | depois-do-pull
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
PASTA = os.path.join(RAIZ, "sseg", "processos", ".correcoes")
sys.path.insert(0, os.path.join(RAIZ, "sseg", "app"))

CODIGO = re.compile(r"A\d{8}[A-Z]{2}\d{3}")
PROIBIDO = re.compile(r"(^|/)sseg/processos/|\.(pdf|png|jpe?g|dwg|xlsx?|docx?|zip)$", re.I)
LIMITE = 400_000  # bytes do diff


def git(*args, entrada=None, ok=(0,)):
    p = subprocess.run(["git", "-C", RAIZ, *args], input=entrada, capture_output=True)
    if p.returncode not in ok:
        raise RuntimeError("git %s: %s" % (" ".join(args[:3]), p.stderr.decode("utf-8", "replace").strip()[-300:]))
    return p


def arquivos_do_diff(diff):
    return sorted(set(re.findall(r"^diff --git a/\S+ b/(\S+)$", diff, re.M)))


def conferir_pacote(diff):
    """Lista de motivos para NÃO mandar (vazia = pode)."""
    motivos = []
    if not diff.strip():
        motivos.append("nada mudou no clone em relação ao GitHub")
    if len(diff.encode("utf-8")) > LIMITE:
        motivos.append("diff grande demais (%d KB); mande só a correção" % (len(diff.encode("utf-8")) // 1000))
    for f in arquivos_do_diff(diff):
        if PROIBIDO.search(f) or CODIGO.search(os.path.basename(f)):
            motivos.append("arquivo que não pode sair do PC: " + f)
    return motivos


def montar_diff():
    """Diff do clone contra origin/main, com os arquivos novos (sem os ignorados pelo .gitignore)."""
    git("fetch", "-q", "origin", "main", ok=(0, 1, 128))
    novos = [f for f in git("ls-files", "--others", "--exclude-standard").stdout.decode("utf-8").splitlines() if f]
    if novos:
        git("add", "-N", "--", *novos)  # intent-to-add: entram no diff sem ir ao índice de verdade
    try:
        return git("diff", "--binary", "origin/main", "--", ".").stdout.decode("utf-8", "replace")
    finally:
        if novos:
            git("reset", "-q", "--", *novos, ok=(0, 1))


def rodar_testes():
    p = subprocess.run([sys.executable, os.path.join(AQUI, "testar.py")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=RAIZ)
    ultima = (p.stdout.strip().splitlines() or ["(sem saída)"])[-1]
    return p.returncode == 0, ultima


def locais():
    out = []
    if os.path.isdir(PASTA):
        for n in sorted(os.listdir(PASTA)):
            if n.endswith(".json"):
                try:
                    out.append(json.load(open(os.path.join(PASTA, n), encoding="utf-8")))
                except (OSError, ValueError):
                    pass
    return out


def gravar_local(meta, diff=None):
    os.makedirs(PASTA, exist_ok=True)
    with open(os.path.join(PASTA, meta["id"] + ".json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    if diff is not None:
        with open(os.path.join(PASTA, meta["id"] + ".patch"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(diff)


def enviar(titulo, porque, tipo="correcao"):
    diff = montar_diff()  # inclui as correções enviadas antes e ainda pendentes: o servidor fica com a última
    motivos = conferir_pacote(diff)
    if motivos:
        raise SystemExit("Não enviei:\n- " + "\n- ".join(motivos))
    ok, placar = rodar_testes()
    if not ok:
        raise SystemExit("Os testes falharam (%s). Corrija até o testar.py passar e envie de novo." % placar)
    meta = {"id": datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), "titulo": titulo.strip(), "porque": porque.strip(),
            "arquivos": arquivos_do_diff(diff), "testes": placar,
            "base": git("rev-parse", "origin/main").stdout.decode().strip(), "estado": "enviada", "tipo": tipo}
    import acesso
    r = acesso.chamar_json("correcao", entrada=json.dumps(dict(meta, patch=diff), ensure_ascii=False).encode("utf-8"),
                           timeout=120)
    if not r.get("ok"):
        raise SystemExit("O servidor recusou: %s" % (r.get("erro") or r))
    # as anteriores ainda pendentes viram parte desta (o diff contra o GitHub já as contém)
    for m in locais():
        if m["estado"] == "enviada" and m.get("tipo") != "pedido":
            m["estado"] = "substituida"
            gravar_local(m)
    gravar_local(meta, diff)
    app = any(f.startswith("sseg/app/") for f in meta["arquivos"])
    print("✓ Correção %s enviada ao servidor (%d arquivo(s), testes: %s)." % (meta["id"], len(meta["arquivos"]), placar))
    print("  Já vale neste PC para o que roda do clone (scripts)." if not app else
          "  Mexe no programa (sseg/app): em alguns minutos sai um SSEG.exe só seu com ela; aceite a atualização quando ele oferecer.")
    print("  Depois de conferida no servidor, entra na versão de todos.")


def pedir(titulo, porque, detalhe=""):
    """Pedido sem patch (08/12/2026, Átila: "ele pede pro Claude dele, o Claude dele manda pro servidor e tu faz as
    alterações"): o Claude do analista descreve o erro ou a mudança, com o que viu; o Claude do servidor implementa,
    testa e integra (rotina conferir-correcoes). Nada do clone vai junto."""
    texto = "\n".join([titulo, porque, detalhe])
    if re.search(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b", texto):
        raise SystemExit("O pedido tem CPF/CNPJ: tire o dado de pessoa e mande de novo (o código do processo pode).")
    meta = {"id": datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), "titulo": titulo.strip(), "porque": porque.strip(),
            "detalhe": detalhe.strip()[:6000], "arquivos": [], "testes": "", "estado": "enviada", "tipo": "pedido",
            "base": git("rev-parse", "origin/main", ok=(0, 128)).stdout.decode().strip()}
    import acesso
    r = acesso.chamar_json("correcao", entrada=json.dumps(dict(meta, patch=""), ensure_ascii=False).encode("utf-8"), timeout=120)
    if not r.get("ok"):
        raise SystemExit("O servidor recusou: %s" % (r.get("erro") or r))
    gravar_local(meta)
    print("✓ Pedido %s enviado ao servidor. O Claude do servidor implementa, testa e põe na versão de todos (em até ~1 h);"
          " `correcao.py status` mostra o andamento. Chega a este PC pelo git pull / atualização do SSEG.exe." % meta["id"])


def status():
    import acesso
    try:
        srv = {c["id"]: c for c in acesso.chamar_json("correcoes").get("correcoes", [])}
    except (RuntimeError, ValueError, OSError) as e:
        srv = {}
        print("(servidor fora: %s)" % e)
    for m in locais():
        s = srv.get(m["id"], {})
        if s.get("estado") and s["estado"] != m["estado"]:
            m["estado"] = s["estado"]
            m["nota"] = s.get("nota", "")
            gravar_local(m)
        print("%s  %-11s %s%s" % (m["id"], m["estado"], m["titulo"], ("  — " + m["nota"]) if m.get("nota") else ""))
    if not locais():
        print("Nenhuma correção enviada deste PC.")


def antes_do_pull():
    """Tira do clone as correções enviadas (git apply -R), para o pull trazer a versão do servidor sem conflito."""
    try:
        status_silencioso()
    except Exception:  # servidor fora: segue com o estado que tem
        pass
    # só a última enviada: o diff dela já contém as anteriores ("substituida")
    vivas = [m for m in locais() if m["estado"] in ("enviada", "aceita", "recusada") and m.get("retirada") not in (True, "fim")
             and m.get("tipo") != "pedido"]
    for m in vivas[-1:]:
        p = os.path.join(PASTA, m["id"] + ".patch")
        if os.path.exists(p) and git("apply", "-R", "--whitespace=nowarn", p, ok=(0, 1)).returncode == 0:
            m["retirada"] = True
            gravar_local(m)


def depois_do_pull():
    """Repõe as correções que o servidor ainda não aceitou nem recusou. Se não encaixar mais, avisa."""
    for m in locais():
        if m.get("retirada") is not True:
            continue
        if m["estado"] != "enviada":  # aceita (já veio no pull) ou recusada: não volta
            m["retirada"] = "fim"
            gravar_local(m)
            continue
        r = git("apply", "--3way", "--whitespace=nowarn", os.path.join(PASTA, m["id"] + ".patch"), ok=(0, 1))
        if m.get("arquivos"):  # o --3way põe no índice: sem isso, o próximo pull não sai
            git("reset", "-q", "--", *m["arquivos"], ok=(0, 1))
        m["retirada"] = r.returncode != 0
        gravar_local(m)
        if r.returncode:
            print("! a correção %s (%s) não encaixa mais na versão nova; o servidor ainda vai conferir." % (m["id"], m["titulo"]))


def status_silencioso():
    import acesso
    srv = {c["id"]: c for c in acesso.chamar_json("correcoes", timeout=15).get("correcoes", [])}
    for m in locais():
        s = srv.get(m["id"], {})
        if s.get("estado") and s["estado"] != m["estado"]:
            m.update(estado=s["estado"], nota=s.get("nota", ""))
            gravar_local(m)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Correção do SSEG feita no PC do analista → servidor.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("enviar")
    e.add_argument("--titulo", required=True)
    e.add_argument("--porque", required=True)
    e.add_argument("--tipo", choices=["correcao", "mudanca"], default="correcao",
                   help="correcao = erro do SSEG; mudanca = comportamento novo (revisado antes de entrar)")
    p = sub.add_parser("pedir", help="descreve o erro ou a mudança; o servidor implementa")
    p.add_argument("--titulo", required=True)
    p.add_argument("--porque", required=True, help="o que acontece (ou o que deve mudar) e por quê")
    p.add_argument("--detalhe", default="", help="mensagem de erro, passos, tela, arquivo/linha suspeitos")
    sub.add_parser("status")
    sub.add_parser("antes-do-pull")
    sub.add_parser("depois-do-pull")
    a = ap.parse_args(argv)
    if a.cmd == "enviar":
        enviar(a.titulo, a.porque, a.tipo)
    elif a.cmd == "pedir":
        pedir(a.titulo, a.porque, a.detalhe)
    elif a.cmd == "status":
        status()
    elif a.cmd == "antes-do-pull":
        antes_do_pull()
    else:
        depois_do_pull()


if __name__ == "__main__":
    main()
