#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
configurar_pc.py — deixa o PC de um analista pronto para usar o SSEG com o Claude Code, sem o SSEG.exe
(pedido do Átila, 02/12/2026, para o Sd Patrick: "o usuário aperta um botão e configura tudo").

Quem chama é o `instalar-sseg.bat` da raiz do repositório, depois de instalar Git e Python e clonar.
Pode rodar de novo quantas vezes quiser: o que já está feito fica como está e aparece com ✓.

Passos (reaproveitam o código do SSEG.exe em sseg/app/):
  1. programas: Poppler, Node.js e Claude Code, PATH, python3.exe e PYTHONUTF8 (instalar.py);
  2. quem é você (nome de guerra da escala) e a pasta "print ppci" → sseg/processos/local.json;
  3. entrar no Claude Code (o analista entra pelo navegador);
  4. Chrome DevTools MCP registrado e depuração remota ligada (chrome_devtools.py);
  5. .zip das skills para subir no claude.ai;
  6. acesso ao servidor: chave, apelido e a mensagem para o Átila na área de transferência (acesso.py);
     com o acesso liberado, desce os processos do analista (sseg.py trazer);
  7. atalho "SSEG - Claude" na Área de Trabalho, que abre o Claude Code no clone.

O que fica sempre com o analista: entrar na conta do Claude, marcar a depuração no Chrome, subir as skills
no claude.ai, a senha do SOL (nunca passa por aqui). A liberação no servidor é do administrador.

USO
  python configurar_pc.py [--nome "Sd Patrick"] [--pasta "<print ppci>"] [--desktop <pasta>] [--sem-perguntar]
"""

import argparse
import json
import os
import re
import subprocess
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
APP = os.path.join(RAIZ, "sseg", "app")
PROC = os.path.join(RAIZ, "sseg", "processos")
LOCAL = os.path.join(PROC, "local.json")
SKILLS = os.path.join(RAIZ, "sseg", "skills")
ZIPS = os.path.join(RAIZ, ".skills-zip")
SKILLS_URL = "https://claude.ai/settings/capabilities"
NO_WINDOWS = os.name == "nt"
sys.path.insert(0, APP)

PERGUNTAR = True
resultado = []  # (passo, ok, detalhe)


def dizer(t=""):
    print(t, flush=True)


def marcar(passo, ok, detalhe=""):
    resultado.append((passo, ok, detalhe))
    dizer(("✓ " if ok else "✗ ") + passo + (" — " + detalhe if detalhe else ""))


def esperar(texto):
    if PERGUNTAR:
        try:
            input("\n   " + texto + " (Enter para seguir) ")
        except EOFError:
            pass


def perguntar(texto, padrao=""):
    if not PERGUNTAR:
        return padrao
    try:
        r = input("   %s%s: " % (texto, " [%s]" % padrao if padrao else "")).strip()
    except EOFError:
        r = ""
    return r or padrao


def abrir(alvo):
    try:
        if NO_WINDOWS:
            os.startfile(alvo)  # noqa — só existe no Windows
        else:
            subprocess.Popen(["xdg-open", alvo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        dizer("   Abra à mão: " + alvo)


def ler_local():
    try:
        return json.load(open(LOCAL, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def gravar_local(d):
    os.makedirs(PROC, exist_ok=True)
    with open(LOCAL, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)


def nome_ok(nome):
    """Posto/graduação + nome de guerra, como na escala: "Sd Patrick", "Sgt Magalhães"."""
    return bool(re.match(r"^(Sd|Cb|Sgt|\d?º? ?Sgt|Ten|\d?º? ?Ten|Cap|Maj|Ten Cel|Cel|Subten|ST)\s+\S", nome or "", re.I))


def pasta_padrao(nome, desktop):
    guerra = (nome or "Analista").split()[-1]
    return os.path.join(desktop, guerra, "print ppci")


def area_de_trabalho(dada=None):
    if dada and os.path.isdir(dada):
        return dada
    casa = os.path.expanduser("~")
    for c in (os.path.join(casa, "Desktop"), os.path.join(casa, "OneDrive", "Desktop"),
              os.path.join(casa, "OneDrive", "Área de Trabalho"), os.path.join(casa, "Área de Trabalho")):
        if os.path.isdir(c):
            return c
    return casa


def copiar(texto):
    """Área de transferência do Windows, com acento (o clip.exe sozinho estraga o UTF-8)."""
    if not NO_WINDOWS:
        return False
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", "$input | Out-String | Set-Clipboard"],
                           input=texto.encode("utf-8"), capture_output=True, timeout=30,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return p.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


# --------------------------------------------------------------------------- passos

def passo_programas():
    dizer("\n[1/7] Programas (Git, Python, Poppler, Node.js, Claude Code)")
    import instalar
    resto = instalar.instalar(lambda l: dizer("   " + l))
    marcar("Programas", not resto, "falta: " + ", ".join(resto) if resto else "")
    return instalar.localizar().get("claude")


def passo_quem(args, desktop):
    dizer("\n[2/7] Quem é você e a pasta dos processos")
    local = ler_local()
    nome = args.nome or local.get("analista") or ""
    while not nome_ok(nome):
        if not PERGUNTAR:
            marcar("Nome do analista", False, "passe --nome \"Sd Fulano\"")
            return None, None
        nome = perguntar("Seu posto e nome de guerra, como na escala (ex.: Sd Patrick)")
    pasta = args.pasta or local.get("print_ppci") or pasta_padrao(nome, desktop)
    if PERGUNTAR and not args.pasta and not local.get("print_ppci"):
        pasta = perguntar("Pasta onde ficam os seus processos", pasta)
    os.makedirs(pasta, exist_ok=True)
    local.update(analista=nome, print_ppci=pasta)
    gravar_local(local)
    marcar("Analista e pasta", True, "%s · %s" % (nome, pasta))
    return nome, pasta


def passo_login(claude):
    dizer("\n[3/7] Entrar no Claude Code com a sua conta")
    import instalar
    if not claude:
        marcar("Login no Claude Code", False, "o Claude Code não instalou (passo 1)")
        return
    if not instalar.claude_logado(claude):
        dizer("   Vai abrir uma janela do Claude Code: siga o link, entre com a SUA conta do Claude e volte aqui.")
        instalar.abrir_login(claude)
        esperar("Depois de entrar,")
    ok = instalar.claude_logado(claude)
    marcar("Login no Claude Code", ok, "" if ok else "rode de novo o instalador depois de entrar")


def passo_chrome(claude):
    dizer("\n[4/7] Chrome para o Claude ler o SOL")
    import chrome_devtools as cd
    try:
        if claude and not any(p["id"] == "registro" and p["ok"] for p in cd.conferir()):
            cd.registrar(claude)
            dizer("   Chrome DevTools MCP registrado no Claude Code.")
    except RuntimeError as e:
        dizer("   " + str(e))
    passos = cd.conferir()
    dep = next(p for p in passos if p["id"] == "depuracao")
    if not dep["ok"] and PERGUNTAR:
        dizer("   Vou abrir o Chrome em chrome://inspect/#remote-debugging.\n"
              "   Marque a opção de permitir a depuração remota e deixe o Chrome aberto.\n"
              "   (Se abrir só uma aba em branco, cole esse endereço na barra.)")
        try:
            cd.abrir_inspect()
        except RuntimeError as e:
            dizer("   " + str(e))
        esperar("Depois de marcar,")
        passos = cd.conferir()
    for p in passos:
        marcar("Chrome: " + p["titulo"], p["ok"], p["detalhe"].replace("\n", " "))


def passo_skills():
    dizer("\n[5/7] Skills do SSEG para o claude.ai")
    os.makedirs(ZIPS, exist_ok=True)
    feitos = []
    for nome in sorted(os.listdir(SKILLS)):
        md = os.path.join(SKILLS, nome, "SKILL.md")
        if os.path.isfile(md):
            with zipfile.ZipFile(os.path.join(ZIPS, nome + ".zip"), "w") as z:  # nunca Compress-Archive (barra \)
                z.write(md, nome + "/SKILL.md")
            feitos.append(nome)
    marcar("Skills empacotadas", bool(feitos), "%d .zip em %s" % (len(feitos), ZIPS))
    if feitos and PERGUNTAR:
        dizer("   Agora é com você: no claude.ai, Configurações → Capacidades → Skills → enviar cada .zip\n"
              "   (o que já existir: Substituir). Vou abrir a página e a pasta.")
        abrir(SKILLS_URL)
        abrir(ZIPS)
        esperar("Quando terminar de subir,")


def passo_servidor(nome, pasta, desktop):
    dizer("\n[6/7] Acesso ao servidor do SSEG (base do SOL e sincronização dos processos)")
    import acesso
    try:
        for f in acesso.preparar():
            dizer("   " + f)
    except RuntimeError as e:
        marcar("Chave do servidor", False, str(e))
        return
    try:
        quem = acesso.chamar_json("quem-sou")
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
        quem = {"erro": str(e)}
    if quem.get("analista"):
        marcar("Servidor", True, "reconhecido como %s" % quem["analista"])
        dizer("   Trazendo os seus processos do servidor (planta nunca vem)…")
        p = subprocess.run([sys.executable, os.path.join(AQUI, "sseg.py"), "trazer", "--pasta", pasta])
        marcar("Processos trazidos", p.returncode == 0, "" if p.returncode == 0 else "rode: python3 sseg/scripts/sseg.py trazer")
        return
    msg = acesso.mensagem_acesso(nome)
    arq = os.path.join(desktop, "SSEG - pedido de acesso.txt")
    with open(arq, "w", encoding="utf-8") as fh:
        fh.write(msg)
    copiado = copiar(msg)
    marcar("Servidor", False, "acesso ainda não liberado")
    dizer("   A mensagem de pedido de acesso %sestá em: %s\n"
          "   Mande ao Átila pelo WhatsApp. Quando ele avisar que liberou, rode o instalador de novo."
          % ("foi copiada (Ctrl+V no WhatsApp) e " if copiado else "", arq))


def passo_atalho(desktop):
    dizer("\n[7/7] Atalho na Área de Trabalho")
    if not NO_WINDOWS:
        marcar("Atalho", True, "fora do Windows: abrir o Claude Code em %s" % RAIZ)
        return
    arq = os.path.join(desktop, "SSEG - Claude.bat")
    with open(arq, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write('@echo off\r\ntitle SSEG - Claude Code\r\ncd /d "%s"\r\nclaude\r\n' % RAIZ)
    marcar("Atalho", True, arq)


def main(argv=None):
    global PERGUNTAR
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Configura o PC do analista para o SSEG com o Claude Code.")
    ap.add_argument("--nome")
    ap.add_argument("--pasta")
    ap.add_argument("--desktop")
    ap.add_argument("--sem-perguntar", action="store_true")
    args = ap.parse_args(argv)
    PERGUNTAR = not args.sem_perguntar
    desktop = area_de_trabalho(args.desktop)
    dizer("SSEG — configuração do PC (clone em %s)" % RAIZ)
    dizer("A senha do SOL não passa por aqui: quem entra no SOL é você, no Chrome.")

    claude = passo_programas()
    nome, pasta = passo_quem(args, desktop)
    passo_login(claude)
    passo_chrome(claude)
    passo_skills()
    if nome:
        passo_servidor(nome, pasta, desktop)
    passo_atalho(desktop)

    dizer("\n================ RESUMO ================")
    for passo, ok, det in resultado:
        dizer(("✓ " if ok else "✗ ") + passo + (" — " + det if det else ""))
    faltam = [r for r in resultado if not r[1]]
    dizer("\nTudo pronto. Abra \"SSEG - Claude\" na Área de Trabalho." if not faltam else
          "\nFalta %d item(ns) acima. Resolva e rode o instalador de novo: o que já está feito não muda." % len(faltam))
    return 1 if faltam else 0


if __name__ == "__main__":
    sys.exit(main())
