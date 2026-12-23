#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
correcoes.py — lado do servidor das correções que o Claude de cada analista manda (correcao.py → porta.py
`correcao` → ~/sseg-correcoes/<analista>/<id>.json). Pedido do Átila, 02/12/2026: "uma build pra cada um, e depois
de conferido pelo servidor vai pra build geral".

  ramo      (cron, de 5 em 5 min) correção pendente que mexe no programa (sseg/app/) e ainda sem build: ramo novo
            analista/<nome>/<n> a partir do main, com a correção e a versão "<versão do main>-<nome>.<n>"; o push
            dispara o build do GitHub, que publica um SSEG.exe só dele (pré-release). O programa do analista
            procura a build dele e se atualiza. Correção só de scripts não precisa: já vale no PC dele.
            Nunca push --force: cada build é um ramo novo.
  fila      o que espera conferência.
  aplicar   <analista> <id>: aplica a correção no clone do servidor (~/SSEG), sem commit, para conferir e testar.
  marcar    <analista> <id> aceita|recusada|espera [--nota "..."]: o estado que o PC do analista lê (correcao.py
            status). "espera" = precisa do Átila (doutrina, banco, normas, skills); a rotina não revisa de novo.
  obra      <analista> <id>: pedido sem patch (correcao.py pedir) → worktree do main em /tmp para o Claude do
            servidor implementar ali (nunca no ~/SSEG).
  entregar  <analista> <id> --novidade "...": o diff da obra vira o patch e segue o integrar.
  integrar  <analista> <id> --novidade "..." (08/12/2026): a correção aprovada entra no main (worktree do origin/main,
            versão nova se mexe em sseg/app/, NOVIDADES, testar.py, commit e push sem --force) e fica "aceita".
            Quem chama é a rotina conferir-correcoes (~/rotinas/conferir-correcoes/prompt.md), depois da revisão.

A conferência (o que entra no main, com que versão) é do Claude do servidor; mudança de regra ou de
comportamento, o Átila decide.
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

AQUI = os.path.dirname(os.path.abspath(__file__))
CLONE = os.path.dirname(os.path.dirname(AQUI))
RAIZ = os.path.expanduser("~/sseg-correcoes")
sys.path.insert(0, AQUI)


def git(*args, cwd=CLONE, ok=(0,)):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode not in ok:
        raise RuntimeError("git %s: %s" % (" ".join(args[:3]), (p.stderr or p.stdout).strip()[-400:]))
    return p


def ler(arq):
    with open(arq, encoding="utf-8") as fh:
        return json.load(fh)


def gravar(arq, d):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(arq), suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, arq)


def todas(raiz=RAIZ):
    """[(arquivo, dados)] de todas as correções, mais velha primeiro."""
    out = []
    for slug in sorted(os.listdir(raiz)) if os.path.isdir(raiz) else []:
        p = os.path.join(raiz, slug)
        for n in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            if n.endswith(".json"):
                try:
                    out.append((os.path.join(p, n), ler(os.path.join(p, n))))
                except (OSError, ValueError):
                    pass
    return out


def slug(analista):
    import unicodedata
    s = unicodedata.normalize("NFKD", analista).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s.split()[-1] if s.split() else s).strip("-") or "analista"


def versao_ramo(versao_main, nome, n):
    return "%s-%s.%d" % (versao_main, nome, n)


def trocar_versao(pasta, versao):
    with open(os.path.join(pasta, "sseg", "app", "VERSION"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(versao + "\n")
    arq = os.path.join(pasta, "sseg", "app", "sseg_app.py")
    s = open(arq, encoding="utf-8").read()
    s2 = re.sub(r'^VERSAO = "[^"]*"', 'VERSAO = "%s"' % versao, s, count=1, flags=re.M)
    if s2 == s:
        raise RuntimeError("não achei VERSAO no sseg_app.py")
    with open(arq, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s2)


def notas(pasta, versao, d):
    arq = os.path.join(pasta, "sseg", "app", "NOVIDADES.md")
    s = open(arq, encoding="utf-8").read()
    sec = ("## %s\n\n- **Build só de %s, com a correção que o Claude dele fez:** %s. Ainda não conferida pelo servidor;"
           " quando for, entra na versão de todos.\n\n" % (versao, d["analista"], d["titulo"]))
    i = s.index("\n## ") + 1
    with open(arq, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s[:i] + sec + s[i:])


def fazer_ramo(arq, d, push=True):
    """Ramo analista/<nome>/<n> do origin/main + a correção. Devolve o dict da build."""
    nome = slug(d["analista"])
    git("fetch", "-q", "origin", "main")
    existentes = git("ls-remote", "--heads", "origin", "analista/%s/*" % nome).stdout
    n = 1 + max([int(x) for x in re.findall(r"refs/heads/analista/%s/(\d+)" % re.escape(nome), existentes)] or [0])
    ramo = "analista/%s/%d" % (nome, n)
    base = open(os.path.join(CLONE, "sseg", "app", "VERSION"), encoding="utf-8").read().strip()
    base = git("show", "origin/main:sseg/app/VERSION").stdout.strip() or base
    versao = versao_ramo(base, nome, n)
    pasta = tempfile.mkdtemp(prefix="sseg-ramo-")
    shutil.rmtree(pasta)
    git("worktree", "add", "-q", "-b", ramo, pasta, "origin/main")
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False, encoding="utf-8", newline="\n") as fh:
            fh.write(d["patch"])
        r = git("apply", "--3way", "--whitespace=nowarn", fh.name, cwd=pasta, ok=(0, 1))
        os.remove(fh.name)
        if r.returncode:
            raise RuntimeError("a correção não encaixa no main de agora: " + (r.stderr or r.stdout).strip()[-300:])
        trocar_versao(pasta, versao)
        notas(pasta, versao, d)
        t = subprocess.run([sys.executable, os.path.join(pasta, "sseg", "scripts", "testar.py")], cwd=pasta,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        placar = (t.stdout.strip().splitlines() or ["(sem saída)"])[-1]
        if t.returncode:
            raise RuntimeError("testes falharam no servidor: " + placar)
        git("add", "-A", cwd=pasta)
        git("commit", "-q", "-m", "Build de %s: %s\n\nCorreção %s mandada pelo Claude do analista (correcao.py), ainda "
            "não conferida. Só o SSEG.exe dele; o main não muda." % (d["analista"], d["titulo"], d["id"]), cwd=pasta)
        if push:
            git("push", "-q", "origin", ramo, cwd=pasta)
        return {"ramo": ramo, "versao": versao, "testes": placar, "quando": datetime.datetime.now().isoformat(timespec="seconds")}
    finally:
        git("worktree", "remove", "--force", pasta, ok=(0, 1, 128))
        if not push:
            git("branch", "-D", ramo, ok=(0, 1))


def proxima_versao(v):
    """2.20.10 → 2.20.11; versão de ramo de analista (2.20.10-patrick.1) volta para a base."""
    base = v.split("-")[0]
    p = base.split(".")
    p[-1] = str(int(p[-1]) + 1)
    return ".".join(p)


def guerra(nome):
    try:
        import sol_base
        return sol_base._guerra()(nome) or nome
    except Exception:  # noqa: BLE001 — sem a escala, fica o nome que veio
        return nome


def integrar(arq, d, novidade, push=True):
    """Põe a correção aprovada no main. Devolve o hash do commit."""
    quem = guerra(d["analista"])
    git("fetch", "-q", "origin", "main")
    pasta = tempfile.mkdtemp(prefix="sseg-integrar-")
    shutil.rmtree(pasta)
    git("worktree", "add", "-q", "--detach", pasta, "origin/main")
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False, encoding="utf-8", newline="\n") as fh:
            fh.write(d["patch"])
        r = git("apply", "--3way", "--whitespace=nowarn", fh.name, cwd=pasta, ok=(0, 1))
        os.remove(fh.name)
        if r.returncode:
            raise RuntimeError("não encaixa no main de agora: " + (r.stderr or r.stdout).strip()[-300:])
        app = any(f.startswith("sseg/app/") for f in d.get("arquivos") or [])
        versao = ""
        if app:
            versao = proxima_versao(open(os.path.join(pasta, "sseg", "app", "VERSION"), encoding="utf-8").read().strip())
            trocar_versao(pasta, versao)
            arqn = os.path.join(pasta, "sseg", "app", "NOVIDADES.md")
            s = open(arqn, encoding="utf-8").read()
            i = s.index("\n## ") + 1
            with open(arqn, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(s[:i] + "## %s\n\n- %s (%s do %s, conferida no servidor)\n\n" % (
                    versao, novidade.strip(), "mudança" if d.get("tipo") == "mudanca" else "correção", quem) + s[i:])
        t = subprocess.run([sys.executable, os.path.join(pasta, "sseg", "scripts", "testar.py")], cwd=pasta,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        placar = (t.stdout.strip().splitlines() or ["(sem saída)"])[-1]
        if t.returncode:
            raise RuntimeError("testes falharam: " + placar)
        git("add", "-A", cwd=pasta)
        sujo = [l[3:] for l in git("status", "--porcelain", cwd=pasta).stdout.splitlines()]
        import correcao as cr
        ruins = [f for f in sujo if cr.PROIBIDO.search(f) or cr.CODIGO.search(os.path.basename(f))]
        if ruins:
            raise RuntimeError("arquivo que não pode ir ao Git: " + ", ".join(ruins))
        git("commit", "-q", "-m", "%s%s (%s do %s, conferida pela rotina do servidor)\n\n%s\n\nCorreção %s (correcao.py).\n\n"
            "Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>" % (
                "SSEG.exe %s: " % versao if versao else "", d["titulo"], "mudança" if d.get("tipo") == "mudanca" else "correção",
                quem, d.get("porque", "")[:1500], d["id"]), cwd=pasta)
        h = git("rev-parse", "--short", "HEAD", cwd=pasta).stdout.strip()
        if push:
            git("push", "-q", "origin", "HEAD:main", cwd=pasta)  # nunca --force: se o main andou, falha e tenta depois
        return h, versao, placar
    finally:
        git("worktree", "remove", "--force", pasta, ok=(0, 1, 128))


def abrir_obra(analista, ident):
    """Worktree do origin/main para o Claude do servidor implementar um pedido. Devolve o caminho."""
    git("fetch", "-q", "origin", "main")
    pasta = os.path.join(tempfile.gettempdir(), "sseg-pedido-%s" % ident)
    if os.path.isdir(pasta):
        return pasta
    git("worktree", "add", "-q", "--detach", pasta, "origin/main")
    return pasta


def entregar(arq, d, pasta, novidade):
    """Diff da obra vira o patch do pedido, e o pedido segue o caminho de uma correção: integrar."""
    git("add", "-A", cwd=pasta)
    diff = git("diff", "--cached", "--binary", "HEAD", cwd=pasta).stdout
    git("reset", "-q", cwd=pasta)
    if not diff.strip():
        raise RuntimeError("a obra não mudou nada")
    import correcao as cr
    motivos = cr.conferir_pacote(diff)
    if motivos:
        raise RuntimeError("; ".join(motivos))
    d["patch"], d["arquivos"] = diff, cr.arquivos_do_diff(diff)
    r = integrar(arq, d, novidade)
    git("worktree", "remove", "--force", pasta, ok=(0, 1, 128))
    return r


def cmd_ramo(raiz=RAIZ, push=True):
    for arq, d in todas(raiz):
        if d.get("estado") != "enviada" or d.get("build") or d.get("build_erro") or d.get("tipo") == "pedido":
            continue
        if not any(f.startswith("sseg/app/") for f in d.get("arquivos") or []):
            continue
        try:
            d["build"] = fazer_ramo(arq, d, push)
            print("✓ %s %s → %s (%s)" % (d["analista"], d["id"], d["build"]["ramo"], d["build"]["versao"]))
        except (RuntimeError, OSError, ValueError) as e:
            d["build_erro"] = str(e)[:500]
            print("✗ %s %s: %s" % (d["analista"], d["id"], e))
        gravar(arq, d)


def achar(analista, ident, raiz=RAIZ):
    for arq, d in todas(raiz):
        if d.get("id") == ident and slug(d.get("analista", "")) == slug(analista):
            return arq, d
    raise SystemExit("correção não encontrada: %s %s" % (analista, ident))


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ramo")
    f = sub.add_parser("fila")
    f.add_argument("--json", action="store_true", help="com o patch, para a rotina de conferência")
    a = sub.add_parser("aplicar")
    a.add_argument("analista")
    a.add_argument("id")
    m = sub.add_parser("marcar")
    m.add_argument("analista")
    m.add_argument("id")
    m.add_argument("estado", choices=["aceita", "recusada", "espera"])
    m.add_argument("--nota", default="")
    o = sub.add_parser("obra", help="pedido: abre um worktree do main para implementar")
    o.add_argument("analista")
    o.add_argument("id")
    e = sub.add_parser("entregar", help="pedido implementado na obra: integra no main")
    e.add_argument("analista")
    e.add_argument("id")
    e.add_argument("--novidade", required=True)
    g = sub.add_parser("integrar")
    g.add_argument("analista")
    g.add_argument("id")
    g.add_argument("--novidade", required=True, help="uma linha para o NOVIDADES.md, escrita para o analista")
    args = ap.parse_args(argv)
    if args.cmd == "ramo":
        cmd_ramo()
    elif args.cmd == "fila":
        pend = [d for _a, d in todas() if d.get("estado") == "enviada"]
        if args.json:
            print(json.dumps(pend, ensure_ascii=False, indent=1))
            return
        for d in pend:
            b = d.get("build") or {}
            print("%s  %-14s %s\n    arquivos: %s\n    porquê: %s\n    build: %s" % (
                d["id"], d["analista"], "[%s] %s" % (d.get("tipo") or "correcao", d["titulo"] + (" — " + d["detalhe"][:200] if d.get("detalhe") else "")), ", ".join(d.get("arquivos") or []), d.get("porque", "")[:300],
                b.get("versao") or d.get("build_erro") or "só scripts (sem build)"))
        print("%d correção(ões) esperando conferência." % len(pend))
    elif args.cmd == "aplicar":
        _arq, d = achar(args.analista, args.id)
        with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False, encoding="utf-8", newline="\n") as fh:
            fh.write(d["patch"])
        r = git("apply", "--3way", "--whitespace=nowarn", fh.name, ok=(0, 1))
        os.remove(fh.name)
        print(r.stdout + r.stderr or "✓ aplicada no clone do servidor, sem commit: conferir, testar e commitar.")
    elif args.cmd == "obra":
        _arq, d = achar(args.analista, args.id)
        print(abrir_obra(args.analista, d["id"]))
    elif args.cmd == "entregar":
        arq, d = achar(args.analista, args.id)
        try:
            h, versao, placar = entregar(arq, d, abrir_obra(args.analista, d["id"]), args.novidade)
        except RuntimeError as e:
            raise SystemExit("✗ não entreguei: %s" % e)
        d.update(estado="aceita", commit=h, versao_main=versao, nota="feito no servidor, no main em %s%s" % (h, (", SSEG.exe " + versao) if versao else ""),
                 conferida=datetime.datetime.now().isoformat(timespec="seconds"))
        gravar(arq, d)
        print("✓ pedido %s no main: %s%s (%s)" % (d["id"], h, " · " + versao if versao else "", placar))
    elif args.cmd == "integrar":
        arq, d = achar(args.analista, args.id)
        if d.get("estado") != "enviada":
            raise SystemExit("correção %s está '%s', não 'enviada'" % (d["id"], d.get("estado")))
        try:
            h, versao, placar = integrar(arq, d, args.novidade)
        except RuntimeError as e:
            raise SystemExit("✗ não integrei: %s" % e)
        d.update(estado="aceita", commit=h, versao_main=versao, nota="no main em %s%s" % (h, (", SSEG.exe " + versao) if versao else ""),
                 conferida=datetime.datetime.now().isoformat(timespec="seconds"))
        gravar(arq, d)
        print("✓ %s %s no main: %s%s (%s)" % (d["analista"], d["id"], h, " · " + versao if versao else "", placar))
    else:
        arq, d = achar(args.analista, args.id)
        d.update(estado=args.estado, nota=args.nota, conferida=datetime.datetime.now().isoformat(timespec="seconds"))
        gravar(arq, d)
        print("✓ %s %s: %s" % (d["analista"], d["id"], args.estado))


if __name__ == "__main__":
    main()
