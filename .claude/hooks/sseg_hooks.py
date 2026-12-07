#!/usr/bin/env python3
"""Hooks do Claude Code para o SSEG: as regras do CLAUDE.md que acontecem sozinhas.

Uso (chamado pelo .claude/settings.json; recebe o JSON do evento na entrada padrão):
    python3 sseg_hooks.py inicio      SessionStart  — git pull e aviso do que mudou
    python3 sseg_hooks.py commit      PreToolUse    — barra commit com dado de processo; roda os testes
    python3 sseg_hooks.py banco       PreToolUse    — protege o texto dos modelos validados do banco
    python3 sseg_hooks.py skill       PostToolUse   — skill mudou: gera o .zip e lembra de instalar
    python3 sseg_hooks.py fim         Stop          — lembra de commit quando há mudança parada
    python3 sseg_hooks.py pre-commit  git pre-commit — as mesmas travas em QUALQUER commit (programa, PowerShell)
    python3 sseg_hooks.py instalar-git               — instala o pre-commit (o "inicio" e o programa SSEG chamam)
    python3 sseg_hooks.py conferir    < lista JSON   — prévia do que seria barrado (botão Sincronizar do programa)

Só biblioteca padrão. Roda no servidor (Linux) e no PC do quartel (Git Bash). Nunca quebra a
sessão: erro interno vira silêncio, nunca bloqueio — menos no pre-commit, que fecha o commit.
"""
import json, os, re, subprocess, sys, time, zipfile

RAIZ = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BANCO = "sseg/normas/banco-notificacoes-padrao.md"
CODIGO = re.compile(r"A000\d{5}[A-Z]{2}\d{3}")


def git(*args, timeout=20):
    try:
        p = subprocess.run(["git", "-C", RAIZ, *args], capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        return p.returncode, p.stdout.rstrip()
    except Exception:
        return 1, ""


def saida(obj):
    # em bytes UTF-8: no console cp1252 do Windows o "⚠️" da mensagem quebrava o print e a trava passava calada
    sys.stdout.buffer.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
    sys.stdout.flush()
    sys.exit(0)


def negar(motivo):
    saida({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                  "permissionDecisionReason": motivo}})


# ------------------------------------------------------------------ SessionStart

def espelhar_skills():
    """07/12/2026 (pedido do Átila): as skills de sseg/skills/ viram skills do projeto em .claude/skills/ (fora do Git),
    refeitas a cada sessão depois do pull. O Claude Code do PC e o do SSEG.exe usam a versão do GitHub sem instalar
    zip na conta. A skill da conta (anthropic-skills:...) continua valendo para o claude.ai e o Cowork."""
    fonte, destino, feitas = os.path.join(RAIZ, "sseg", "skills"), os.path.join(RAIZ, ".claude", "skills"), []
    if not os.path.isdir(fonte):
        return feitas
    nomes = {n for n in os.listdir(fonte) if os.path.isfile(os.path.join(fonte, n, "SKILL.md"))}
    for n in sorted(nomes):
        with open(os.path.join(fonte, n, "SKILL.md"), "rb") as f:
            novo = f.read()
        alvo = os.path.join(destino, n, "SKILL.md")
        try:
            with open(alvo, "rb") as f:
                if f.read() == novo:
                    continue
        except OSError:
            pass
        os.makedirs(os.path.dirname(alvo), exist_ok=True)
        with open(alvo, "wb") as f:
            f.write(novo)
        open(os.path.join(destino, n, ".espelho-sseg"), "w").close()
        feitas.append(n)
    # skill que saiu do repositório sai do espelho (só as que o espelho criou)
    for n in (os.listdir(destino) if os.path.isdir(destino) else []):
        d = os.path.join(destino, n)
        if n not in nomes and os.path.exists(os.path.join(d, ".espelho-sseg")):
            for f in os.listdir(d):
                os.remove(os.path.join(d, f))
            os.rmdir(d)
    return feitas


def inicio(_):
    antes = git("rev-parse", "HEAD")[1]
    # correções mandadas ao servidor (sseg/scripts/correcao.py, 02/12/2026): saem antes do pull e voltam as não conferidas
    corr = os.path.join(RAIZ, "sseg", "scripts", "correcao.py")
    tem_corr = os.path.isdir(os.path.join(RAIZ, "sseg", "processos", ".correcoes")) and os.path.exists(corr)
    if tem_corr:
        subprocess.run([sys.executable, corr, "antes-do-pull"], cwd=RAIZ, capture_output=True, timeout=60)
    git("pull", "--ff-only", "-q", timeout=30)
    linhas = []
    if tem_corr:
        p = subprocess.run([sys.executable, corr, "depois-do-pull"], cwd=RAIZ, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        linhas += [l for l in p.stdout.splitlines() if l.strip()]
    depois = git("rev-parse", "HEAD")[1]
    if antes and depois and antes != depois:
        log = git("log", "--format=%h %an: %s", f"{antes}..{depois}")[1].splitlines()
        linhas.append(f"git pull trouxe {len(log)} commit(s): " + "; ".join(log[:5]))
        mud = git("diff", "--name-only", antes, depois)[1].splitlines()
        skills = sorted({m.split("/")[2] for m in mud if m.startswith("sseg/skills/")})
        if skills:
            linhas.append("Skills alteradas no repositório: " + ", ".join(skills)
                          + ". No Claude Code já valem (skills do projeto, sem prefixo); na conta do claude.ai, instalar o .zip.")
        if "sseg/workflow/instrucoes-projeto-espelho.md" in mud:
            linhas.append("O espelho das Instruções mudou: o campo Instruções do projeto no claude.ai precisa receber o texto novo.")
    try:
        feitas = espelhar_skills()
        if feitas and antes == depois:
            linhas.append("Skills do projeto refeitas a partir de sseg/skills/: " + ", ".join(feitas))
    except Exception:
        pass
    try:
        mudou, msg = instalar_gancho()
        if mudou:
            linhas.append(msg)
    except Exception:
        pass
    pend = [l for l in git("status", "--porcelain")[1].splitlines() if l and not l.startswith("??")]
    if pend:
        linhas.append(f"{len(pend)} arquivo(s) alterado(s) sem commit: " + ", ".join(l[3:] for l in pend[:6]))
    if linhas:
        saida({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "SSEG — " + " | ".join(linhas)}})
    sys.exit(0)


# ------------------------------------------------------------------ PreToolUse: git commit

PROIBIDOS = [
    (re.compile(r"(^|/)sseg/processos/"), "registro de processo (sseg/processos/)"),
    (re.compile(r"print ppci", re.I), "pasta de prints de processo"),
    (re.compile(r"(^|/)CIA \d"), "CIA de processo"),
    (re.compile(r"textos\.json$"), "textos de CIA"),
    (CODIGO, "arquivo com código de processo no nome"),
]


def so_comandos(cmd):
    """Tira heredocs e textos entre aspas: só o que o shell executa como comando conta."""
    cmd = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", " ", cmd, flags=re.S)
    cmd = re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", " ", cmd)
    return cmd


def commit(evento):
    cmd = so_comandos((evento.get("tool_input") or {}).get("command", ""))
    git_cmd = r"(?:^|[;&|(]\s*|\bthen\s+|\bdo\s+)git\s+(?:-C\s+\S+\s+)?"
    if not re.search(git_cmd + r"commit\b", cmd):
        sys.exit(0)
    if re.search(git_cmd + r"add\b[^|;&]*(\s-f\b|--force)", cmd):
        negar("CLAUDE.md: nunca `git add -f` — é assim que dado de processo escapa do .gitignore.")
    if re.search(git_cmd + r"commit\b[^|;&]*(\s-n\b|--no-verify)", cmd):
        negar("Commit com --no-verify pula as travas do CLAUDE.md (pre-commit do SSEG). Commitar sem ele.")
    candidatos = set(git("diff", "--cached", "--name-only")[1].splitlines())
    if re.search(r"\bcommit\b[^|;&]*\s-(a|am|-all)\b", cmd) or re.search(r"\bgit\s+add\b", cmd):
        candidatos |= {l[3:] for l in git("status", "--porcelain")[1].splitlines() if l}
    ruins = [(f, nome) for f in candidatos for rx, nome in PROIBIDOS if rx.search(f)]
    if ruins:
        lista = "; ".join(f"{f} ({n})" for f, n in ruins[:8])
        negar("Commit barrado: dado de processo não vai para o GitHub (CLAUDE.md). Tire do stage: " + lista)
    if gancho_instalado():
        sys.exit(0)  # o pre-commit do git roda os testes; aqui seria a segunda vez
    falha = rodar_testes()
    if falha:
        negar("Commit barrado: os testes do repositório falharam (python3 sseg/scripts/testar.py). "
              "Corrija antes de commitar:\n" + falha)
    sys.exit(0)


def rodar_testes():
    """Saída do testar.py se falhou; '' se passou ou se não há testes neste clone."""
    teste = os.path.join(RAIZ, "sseg", "scripts", "testar.py")
    if not os.path.exists(teste):
        return ""
    p = subprocess.run([sys.executable, teste, "--rapido"], capture_output=True, text=True, timeout=180,
                       cwd=RAIZ, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    return "" if p.returncode == 0 else (p.stdout + p.stderr)[-1500:]


# ------------------------------------------------------------------ git pre-commit: vale para todo commit
# O hook do Claude Code só dispara quando o Claude commita. O pre-commit do git pega também o
# botão Sincronizar do programa SSEG e o commit à mão no PowerShell.

MARCA = "# SSEG: travas do CLAUDE.md (sseg_hooks.py pre-commit)"
GANCHO = MARCA.join(["#!/bin/sh\n", """
# Instalado pelo programa SSEG ou ao abrir o Claude Code no clone. Vale para todo commit.
# python3 do WindowsApps é o atalho da Microsoft Store, não Python: pula e testa se roda.
PY=
for c in python3 python py; do
  p=$(command -v "$c") || continue
  case "$p" in *WindowsApps*) continue ;; esac
  "$p" -c "" >/dev/null 2>&1 && { PY=$p; break; }
done
[ -z "$PY" ] && { echo "SSEG: Python não encontrado; commit barrado porque as travas não rodariam." >&2; exit 1; }
CLAUDE_PROJECT_DIR=$(git rev-parse --show-toplevel)
PYTHONUTF8=1
export CLAUDE_PROJECT_DIR PYTHONUTF8
exec "$PY" "$CLAUDE_PROJECT_DIR/.claude/hooks/sseg_hooks.py" pre-commit
"""])


def caminho_gancho():
    rc, d = git("rev-parse", "--git-path", "hooks")  # respeita core.hooksPath
    if rc or not d:
        return None
    return os.path.join(d if os.path.isabs(d) else os.path.join(RAIZ, d), "pre-commit")


def gancho_instalado():
    alvo = caminho_gancho()
    try:
        return bool(alvo) and MARCA in open(alvo, encoding="utf-8", errors="replace").read()
    except OSError:
        return False


def instalar_gancho():
    """Instala ou atualiza o pre-commit. Devolve (mudou, mensagem)."""
    alvo = caminho_gancho()
    if not alvo:
        return False, "não é um clone do git"
    if os.path.exists(alvo):
        atual = open(alvo, encoding="utf-8", errors="replace").read()
        if MARCA not in atual:
            return False, "já existe um pre-commit de outro programa em %s; não mexi (juntar à mão)" % alvo
        if atual == GANCHO:
            return False, "travas do commit já instaladas"
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    with open(alvo, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(GANCHO)
    os.chmod(alvo, 0o755)
    return True, "travas do commit instaladas no git (pre-commit)"


def problemas_do_stage():
    """{arquivo: motivo} do que está no stage e não pode ir para o GitHub."""
    staged = [f for f in git("diff", "--cached", "--name-only", "--diff-filter=ACMR")[1].splitlines() if f]
    return problemas(staged, lambda f: git("show", ":" + f)[1])


def conferir(_):
    """Prévia do Sincronizar do programa: lista de arquivos na entrada (JSON), {arquivo: motivo} na saída,
    olhando o arquivo como está na pasta (ainda não foi para o stage)."""
    def ler_pasta(f):
        try:
            return open(os.path.join(RAIZ, f), encoding="utf-8", errors="replace").read()
        except OSError:
            return ""
    print(json.dumps(problemas(_ARQUIVOS, ler_pasta), ensure_ascii=False))
    sys.exit(0)


_ARQUIVOS = []


def problemas(staged, ler_novo):
    ruins = {}
    if staged:
        for f in git("check-ignore", "--no-index", "--", *staged)[1].splitlines():
            if f:
                ruins[f] = "está no .gitignore — só entra com git add -f"
    for f in staged:
        for rx, nome in PROIBIDOS:
            if rx.search(f):
                ruins[f] = nome
    if BANCO in staged and os.environ.get("SSEG_BANCO_LIBERADO") != "1":
        novo = ler_novo(BANCO)
        sumidas = [l for l in linhas_protegidas(git("show", "HEAD:" + BANCO)[1]) if l not in novo]
        if sumidas:
            ruins[BANCO] = 'texto de modelo validado alterado ("%s"); ressalva vai em linha própria' % sumidas[0][:100]
    return ruins


def pre_commit(_):
    ruins = problemas_do_stage()
    if ruins:
        print("SSEG — commit barrado. Dado de processo e texto validado do banco não vão para o GitHub "
              "(CLAUDE.md):", file=sys.stderr)
        for f, motivo in list(ruins.items())[:12]:
            print("  %s  (%s)" % (f, motivo), file=sys.stderr)
        print("Tirar do commit: git restore --staged \"<arquivo>\". Nada foi apagado.", file=sys.stderr)
        sys.exit(1)
    falha = rodar_testes()
    if falha:
        print("SSEG — commit barrado: os testes falharam (python3 sseg/scripts/testar.py):\n" + falha, file=sys.stderr)
        sys.exit(1)
    sys.exit(0)


def instalar_git(_):
    print(instalar_gancho()[1])
    sys.exit(0)


# ------------------------------------------------------------------ PreToolUse: banco de notificações

def linhas_protegidas(texto):
    """Linhas de modelo ("- ...") antes do Histórico: o texto que a chefia validou."""
    corte = texto.find("## Histórico de correções")
    corpo = texto if corte < 0 else texto[:corte]
    return [l.strip() for l in corpo.splitlines() if re.match(r"^- \S", l.strip())]


def banco(evento):
    ti = evento.get("tool_input") or {}
    caminho = ti.get("file_path") or ti.get("notebook_path") or ""
    if not caminho.replace("\\", "/").endswith(BANCO) or os.environ.get("SSEG_BANCO_LIBERADO") == "1":
        sys.exit(0)
    try:
        atual = open(os.path.join(RAIZ, BANCO), encoding="utf-8").read()
    except Exception:
        sys.exit(0)
    novo = None
    nome = evento.get("tool_name")
    if nome == "Write":
        novo = ti.get("content", "")
    else:
        edits = ti.get("edits") or [{"old_string": ti.get("old_string", ""), "new_string": ti.get("new_string", ""),
                                     "replace_all": ti.get("replace_all", False)}]
        novo = atual
        for e in edits:
            a, b = e.get("old_string", ""), e.get("new_string", "")
            if a and a in novo:
                novo = novo.replace(a, b) if e.get("replace_all") else novo.replace(a, b, 1)
    sumidas = [l for l in linhas_protegidas(atual) if l not in novo]
    if sumidas:
        negar("Banco de notificações: o texto dos modelos validados pela chefia não se altera (regra do próprio "
              "banco). Anote a ressalva em linha própria (\"  > ⚠️ ...\") logo abaixo do modelo. Linha que seria "
              f"alterada: \"{sumidas[0][:160]}\". Se a chefia validou texto novo, o analista libera com "
              "SSEG_BANCO_LIBERADO=1 ou edita à mão.")
    sys.exit(0)


# ------------------------------------------------------------------ PostToolUse: SKILL.md

def skill(evento):
    ti = evento.get("tool_input") or {}
    caminho = (ti.get("file_path") or "").replace("\\", "/")
    m = re.search(r"sseg/skills/([^/]+)/SKILL\.md$", caminho)
    if not m:
        sys.exit(0)
    nome = m.group(1)
    destino = os.path.join(RAIZ, ".skills-zip")
    os.makedirs(destino, exist_ok=True)
    z = os.path.join(destino, nome + ".zip")
    try:
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
            f.write(os.path.join(RAIZ, "sseg", "skills", nome, "SKILL.md"), f"{nome}/SKILL.md")
    except Exception:
        sys.exit(0)
    msg = (f"Skill {nome} mudou no repositório. .zip pronto em .skills-zip/{nome}.zip: instalar na conta "
           "(Configurações > Capacidades > Skills > Substituir) e fazer commit/push do SKILL.md.")
    saida({"systemMessage": msg, "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}})


# ------------------------------------------------------------------ Stop

def fim(_):
    pend = [l[3:] for l in git("status", "--porcelain")[1].splitlines() if l and not l.startswith("??")]
    if not pend:
        sys.exit(0)
    try:
        idade = time.time() - max(os.path.getmtime(os.path.join(RAIZ, p.strip('"'))) for p in pend
                                  if os.path.exists(os.path.join(RAIZ, p.strip('"'))))
    except ValueError:
        sys.exit(0)
    if idade < 20 * 60:
        sys.exit(0)
    saida({"systemMessage": f"SSEG: {len(pend)} arquivo(s) alterado(s) há mais de 20 min sem commit "
                            f"({', '.join(pend[:4])}). O CLAUDE.md pede add, commit e push no fim do trabalho."})


if __name__ == "__main__":
    try:
        evento = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except Exception:
        evento = {}
    if isinstance(evento, list):  # "conferir": a entrada é a lista de arquivos
        _ARQUIVOS[:] = evento
        evento = {}
    acao = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        {"inicio": inicio, "commit": commit, "banco": banco, "skill": skill, "fim": fim,
         "pre-commit": pre_commit, "instalar-git": instalar_git, "conferir": conferir}.get(acao, lambda e: sys.exit(0))(evento)
    except SystemExit:
        raise
    except Exception as e:
        if acao == "pre-commit":  # trava que falha fecha: melhor um commit parado que dado vazado
            print("SSEG — erro interno nas travas do commit (%s). Commit barrado; avise no Claude." % e, file=sys.stderr)
            sys.exit(1)
        sys.exit(0)
