# -*- coding: utf-8 -*-
"""
git_sinc.py — o botão "Sincronizar com o GitHub" do SSEG.exe (item 3 do PLANO.md).

Um botão só, com conferência antes: o que mudou, o que fica fora por ser dado de processo
(as mesmas travas do pre-commit, por `sseg_hooks.py conferir`) e a mensagem do commit.
Ordem: fetch → pull --ff-only (se o GitHub estiver à frente) → add (sem -f; o barrado sai) →
commit (passa pelo pre-commit) → push. Nunca --force. Parou em qualquer passo: explica e não
desfaz o trabalho do analista.
"""

import json
import os
import subprocess
import shutil
import sys

SEM_JANELA = 0x08000000 if os.name == "nt" else 0


def _git(clone, *args, timeout=180):
    p = subprocess.run(["git", "-C", clone, *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, creationflags=SEM_JANELA, stdin=subprocess.DEVNULL)
    return p.returncode, (p.stdout + p.stderr).strip()


def _status(clone):
    """[(código, arquivo)] do que mudou, inclusive arquivo novo (o .gitignore já tira o que é ignorado)."""
    _, out = _git(clone, "-c", "core.quotepath=off", "status", "--porcelain", "-uall")
    itens = []
    for linha in out.splitlines():
        if len(linha) > 3:
            arq = linha[3:].split(" -> ")[-1].strip('"')
            itens.append((linha[:2].strip() or "?", arq))
    return itens


def conferir(clone, python):
    """Tudo o que a tela de conferência mostra."""
    itens = _status(clone)
    barrados = {}
    gancho = os.path.join(clone, ".claude", "hooks", "sseg_hooks.py")
    if itens and python and os.path.exists(gancho):
        p = subprocess.run([python, gancho, "conferir"], input=json.dumps([a for _, a in itens]),
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
                           creationflags=SEM_JANELA, env={**os.environ, "CLAUDE_PROJECT_DIR": clone, "PYTHONUTF8": "1"})
        try:
            barrados = json.loads(p.stdout or "{}")
        except ValueError:
            barrados = {}
    barrados.update(_pdfs_repetidos(clone, itens))
    _git(clone, "fetch", "--quiet", "origin")
    _, atras = _git(clone, "rev-list", "--count", "HEAD..origin/main")
    _, frente = _git(clone, "rev-list", "--count", "origin/main..HEAD")
    _, nome = _git(clone, "config", "user.name")
    _, email = _git(clone, "config", "user.email")
    return {"itens": itens, "barrados": barrados, "atras": int(atras or 0), "frente": int(frente or 0),
            "nome": nome if "\n" not in nome else "", "email": email if "\n" not in email else "",
            "mensagem": sugerir_mensagem(clone, itens, barrados)}


def _pdfs_repetidos(clone, itens):
    """PDF novo em normas/pdf/ com o mesmo conteúdo de um que já está no repositório (caso de 16/10/2026:
    "RT 5 Parte 8.pdf" salvo no PC enquanto o GitHub já tinha RT05P08.pdf). Fica fora, com o nome do outro."""
    import hashlib
    pasta = "sseg/normas/pdf/"
    novos = [a for c, a in itens if c in ("?", "??", "A") and a.startswith(pasta) and a.lower().endswith(".pdf")]
    if not novos:
        return {}
    _, lst = _git(clone, "-c", "core.quotepath=off", "ls-files", pasta)
    soma = lambda a: hashlib.sha256(open(os.path.join(clone, a), "rb").read()).hexdigest()
    conhecidos = {}
    for a in lst.splitlines():
        try:
            conhecidos[soma(a)] = a
        except OSError:
            pass
    fora = {}
    for a in novos:
        try:
            igual = conhecidos.get(soma(a))
        except OSError:
            continue
        if igual:
            fora[a] = "mesmo PDF que %s (já está no repositório): apague este" % os.path.basename(igual)
    return fora


# Rótulo de cada área do repositório, na ordem em que aparece na mensagem.
_AREAS = [("sseg/app/", "SSEG.exe"), ("sseg/skills/", "skill"), ("sseg/normas/pdf/", "PDF de norma"),
          ("sseg/normas/", "normas"), ("sseg/scripts/", "scripts"), ("sseg/workflow/", "workflow"), ("", "outros")]
_ACAO = {"?": "novo", "??": "novo", "A": "novo", "D": "apagado", "R": "renomeado"}


def sugerir_mensagem(clone, itens, barrados):
    """Mensagem de commit pronta a partir do que mudou: 1ª linha com as áreas, depois um arquivo por
    linha (novo/apagado/linhas +−). O analista confere e acrescenta o porquê."""
    vao = [(c, a) for c, a in itens if a not in barrados]
    if not vao:
        return ""
    _, num = _git(clone, "-c", "core.quotepath=off", "diff", "HEAD", "--numstat")
    linhas_mudadas = {}
    for l in num.splitlines():
        partes = l.split("\t")
        if len(partes) == 3 and partes[0] != "-":
            linhas_mudadas[partes[2]] = "+%s −%s" % (partes[0], partes[1])
    grupos = {}
    for c, a in vao:
        rot = next(r for pre, r in _AREAS if a.startswith(pre))
        if rot == "skill":
            rot = "skill " + a.split("/")[2]
        grupos.setdefault(rot, []).append((c, a))
    resumo = []
    for rot, lst in grupos.items():
        nomes = [os.path.basename(a) for _, a in lst]
        if rot == "SSEG.exe" and any(a == "sseg/app/VERSION" for _, a in lst):
            try:
                rot += " " + open(os.path.join(clone, "sseg", "app", "VERSION"), encoding="utf-8").read().strip()
            except OSError:
                pass
        nomes = [n for n in nomes if n != "VERSION"]
        resumo.append(rot + (" (" + ", ".join(nomes[:3]) + (" e mais %d" % (len(nomes) - 3) if len(nomes) > 3 else "") + ")" if nomes else ""))
    corpo = ["- %s: %s" % (a, _ACAO.get(c, _ACAO.get(c[:1], linhas_mudadas.get(a, "alterado")))) for c, a in vao]
    return "Atualiza " + "; ".join(resumo) + "\n\n" + "\n".join(corpo)


def _correcoes(clone, fase, python=None):
    """(02/12/2026) Correções que o Claude deste analista mandou ao servidor (sseg/scripts/correcao.py) ficam no clone
    sem commit. Antes do pull saem (a versão do servidor vale); depois voltam as que ainda não foram conferidas."""
    if not os.path.isdir(os.path.join(clone, "sseg", "processos", ".correcoes")):
        return
    py = python or shutil.which("python3") or shutil.which("python") or sys.executable
    try:
        subprocess.run([py, os.path.join(clone, "sseg", "scripts", "correcao.py"), fase], cwd=clone, capture_output=True,
                       timeout=120, creationflags=SEM_JANELA, env={**os.environ, "PYTHONUTF8": "1"})
    except (OSError, subprocess.SubprocessError):
        pass


def arquivos_de_correcao(clone):
    """Arquivos das correções enviadas e ainda não conferidas: nunca vão num commit deste PC."""
    pasta = os.path.join(clone, "sseg", "processos", ".correcoes")
    out = set()
    for n in os.listdir(pasta) if os.path.isdir(pasta) else []:
        if n.endswith(".json"):
            try:
                with open(os.path.join(pasta, n), encoding="utf-8") as fh:
                    d = json.load(fh)
            except (OSError, ValueError):
                continue
            if d.get("estado") == "enviada":
                out.update(d.get("arquivos") or [])
    return sorted(out)


def sincronizar(clone, mensagem, python, nome="", email=""):
    """Executa. Devolve as linhas para o quadro; levanta RuntimeError com a explicação se parar."""
    out = []
    if nome:
        _git(clone, "config", "user.name", nome)
    if email:
        _git(clone, "config", "user.email", email)
    _correcoes(clone, "antes-do-pull", python)
    rc, txt = _git(clone, "pull", "--ff-only", "origin", "main", timeout=300)
    _correcoes(clone, "depois-do-pull", python)
    if rc:
        raise RuntimeError("Parei antes do commit: o git pull não saiu, nada foi alterado.\n" + txt[-500:] +
                           "\nSe for arquivo seu em conflito com o que chegou do GitHub, abra o Claude Code na "
                           "pasta do SSEG e peça \"faz o pull e me mostra o conflito\".")
    out.append("✓ GitHub trazido para o PC")
    itens = _status(clone)
    if itens:
        if not mensagem.strip():
            raise RuntimeError("Escreva a mensagem do commit (o que mudou, em uma linha).")
        _git(clone, "add", "-A")
        # o que as travas barrariam fica fora do commit, mas continua na pasta
        barrados = sorted(set(conferir_barrados(clone, python)) | set(arquivos_de_correcao(clone)))
        if barrados:
            _git(clone, "reset", "-q", "--", *barrados)
            out.append("• ficaram fora do commit (dado de processo ou correção mandada ao servidor): " + ", ".join(barrados))
        rc, txt = _git(clone, "diff", "--cached", "--quiet")
        if rc == 0:
            out.append("• nada a commitar além do que ficou fora")
        else:
            rc, txt = _git(clone, "commit", "-q", "-m", mensagem.strip(), timeout=300)
            if rc:
                _git(clone, "reset", "-q")
                raise RuntimeError("O commit foi barrado pelas travas do SSEG (nada saiu do PC):\n" + txt[-1200:])
            out.append("✓ commit feito: " + mensagem.strip())
    _, frente = _git(clone, "rev-list", "--count", "origin/main..HEAD")
    if int(frente or 0):
        rc, txt = _git(clone, "push", "origin", "HEAD:main", timeout=300)
        if rc:
            raise RuntimeError("O commit ficou no PC, mas o push não saiu:\n" + txt[-500:] +
                               "\nSe for falta de login no GitHub, abra o Claude Code na pasta do SSEG e peça ajuda.")
        out.append("✓ enviado ao GitHub (%s commit(s))" % frente)
    elif not itens:
        out.append("• nada mudou neste PC")
    return out


def conferir_barrados(clone, python):
    """Barrados entre o que está no stage agora — pelo mesmo pre-commit, em modo de consulta."""
    _, staged = _git(clone, "-c", "core.quotepath=off", "diff", "--cached", "--name-only")
    lista = [f for f in staged.splitlines() if f]
    if not lista:
        return []
    gancho = os.path.join(clone, ".claude", "hooks", "sseg_hooks.py")
    if not python or not os.path.exists(gancho):
        return []
    p = subprocess.run([python, gancho, "conferir"], input=json.dumps(lista), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60, creationflags=SEM_JANELA,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": clone, "PYTHONUTF8": "1"})
    try:
        return sorted(json.loads(p.stdout or "{}"))
    except ValueError:
        return []


def trazer(clone):
    """Só traz: fetch e pull --ff-only quando o GitHub está à frente. Não commita nem envia (rodada horária, 2.5.6)."""
    _git(clone, "fetch", "--quiet", "origin")
    _, atras = _git(clone, "rev-list", "--count", "HEAD..origin/main")
    if not int(atras or 0):
        return []
    _correcoes(clone, "antes-do-pull")
    rc, txt = _git(clone, "pull", "--ff-only", "origin", "main", timeout=300)
    _correcoes(clone, "depois-do-pull")
    if rc:
        raise RuntimeError("o git pull não saiu: " + txt[-300:])
    return ["✓ GitHub trazido para o PC (%s atualização(ões))" % atras]
