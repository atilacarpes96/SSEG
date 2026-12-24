#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""citacoes.py — aviso de citação ao salvar a exigência na CIA (24/12/2026, ok do Átila).

Só avisa, nunca bloqueia, e não gasta cota: é busca de texto. Dois avisos:
  - o item citado não aparece na norma (transcrição conferida de normas/base/ e, na falta, o PDF oficial);
  - a versão citada não vale para a data de protocolo (dados/indice_normas.json), ou o ano não é o da norma da base.
Achar o número NÃO prova que o item diz o que a exigência afirma: isso continua com o analista. Norma sem PDF na base
(NBR, por exemplo) não gera aviso. Tabela, figura e artigo não são conferidos aqui.

Uso: python3 citacoes.py "texto da exigência" [--protocolo AAAA-MM-DD]
"""
import json
import os
import re
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import palpite_local as pl  # noqa: E402  (Poppler do PC, sem janela preta)
import revisar_cia as rc  # noqa: E402  (identifica_norma, pasta dos PDFs)
import sseg  # noqa: E402

BASE_MD = os.path.normpath(os.path.join(AQUI, "..", "normas", "base"))
# onde começa o nome de uma norma, no texto sem acento e em minúsculas
NORMA = re.compile(r"\b(?:rt\s*cbmrs|rtcbmrs|resolucao tecnica|rt|in(?=\s*(?:cbmrs)?\s*(?:n[^\s\d]*\s*)?\d)|instrucao normativa|it(?=\s*(?:n[^\s\d]*\s*)?\d)|"
                   r"instrucao tecnica|decreto|nbr|portaria|lei|lc)\b", re.I)
ITEM = re.compile(r"\b(?:sub)?ite(?:m|ns)\s+((?:\d+\.)+\d+(?:\s*(?:,|e|a|ou)\s*(?:(?:sub)?item\s+)?(?:\d+\.)+\d+)*)", re.I)
# RT 17: facultada ao RT desde a publicação (Instruções, "Vigência por data de protocolo"); citá-la antes de 2027 é regular
FACULTATIVAS = {17}
_MD, _PDF = {}, {}


def _limpo(t):
    return re.sub(r"\s+", " ", sseg._norm(t or "").replace("–", "-").replace("—", "-"))


def _md(arquivo):
    """Texto da transcrição conferida (normas/base) do PDF, ou "" se não houver."""
    if arquivo not in _MD:
        nome = os.path.splitext(arquivo)[0].replace(" – ", "_").replace(" ", "_") + ".md"
        try:
            with open(os.path.join(BASE_MD, nome), encoding="utf-8") as fh:
                _MD[arquivo] = fh.read()
        except OSError:
            _MD[arquivo] = ""
    return _MD[arquivo]


def item_na_norma(numero, arquivo):
    """True/False; None quando não deu para ler nem a transcrição nem o PDF."""
    alvo = re.compile(r"(?<![\d.])%s(?!\d|\.\d)" % re.escape(numero))
    md = _md(arquivo)
    if md and alvo.search(md):
        return True
    if arquivo not in _PDF:
        try:
            _PDF[arquivo] = pl._rodar([pl._exe("pdftotext"), "-enc", "UTF-8", os.path.join(rc.NORMAS_PDF, arquivo), "-"]).stdout.decode("utf-8", "replace")
        except (OSError, subprocess.SubprocessError):
            _PDF[arquivo] = ""
    if _PDF[arquivo].strip():
        return alvo.search(_PDF[arquivo]) is not None
    return False if md else None   # sem Poppler neste PC: vale a transcrição conferida


def _versoes():
    """[(num, parte, ano, chave, dados)] das RTs do índice."""
    out = []
    for k, v in sseg._dados("indice_normas.json")["normas"].items():
        m = re.match(r"^RT 0*(\d+)(?: Parte 0*([\d.]+))?/(\d{4})$", k)
        if m:
            out.append((int(m.group(1)), m.group(2), m.group(3), k, v))
    return out


def _le_norma(t, pos):
    """(rotulo, arquivo, num, ano, parte) da norma que começa em `pos`."""
    trecho = t[pos:pos + 90]
    prox = NORMA.search(trecho, 3)   # não deixa a norma seguinte emprestar o ano
    if prox and prox.start() > 12:
        trecho = trecho[:prox.start()]
    if not re.match(r"rt|resolucao|in|it|decreto", trecho):
        return None
    rot, arq, num, ano = rc.identifica_norma(trecho)
    if not rot:
        return None
    if trecho.startswith("decreto") and not (rot or "").startswith("Decreto"):
        return None
    m = re.search(r"parte\s*0*(\d+(?:[.,]\d+)?)", trecho)
    return rot, arq, num, ano, m.group(1).replace(",", ".") if m else None


def citados(texto):
    """[(numero do item, norma)] com a norma que o texto liga a cada item: a colada antes ("RT 11/2016, item 5.4.2") ou a
    que vem depois na mesma frase ("item 5.4.2 da RT 11/2016")."""
    t, out = _limpo(texto), []
    normas = [m for m in NORMA.finditer(t)]
    for m in ITEM.finditer(t):
        antes = [n for n in normas if n.start() < m.start()]
        depois = [n for n in normas if m.end() <= n.start() <= m.end() + 140]
        norma = None
        if antes:
            meio = t[antes[-1].start():m.start()]
            if re.fullmatch(r"[^;:]{2,45}?\d{1,4}(?:/\d{4})?\s*[,(\-:]?\s*(?:no |em seu |nos |seus )?", meio) and len(meio) < 60:
                norma = _le_norma(t, antes[-1].start())
        if norma is None and depois:
            meio = t[m.end():depois[0].start()]
            if not re.search(r"[.;]\s", meio) and not ITEM.search(meio):
                norma = _le_norma(t, depois[0].start())
        if norma:
            out += [(n, norma) for n in re.findall(r"(?:\d+\.)+\d+", m.group(1))]
    return out


def conferir(texto, fundamento="", protocolo=None):
    """Lista de avisos (frases curtas). Vazia = nada a avisar."""
    vers, avisos, vistos = _versoes(), [], set()
    prot = sseg._data(str(protocolo or "")[:10]) if protocolo else None
    for numero, (rot, arq, num, ano, parte) in citados(texto) + citados(fundamento):
        if (numero, rot, ano, parte) in vistos:
            continue
        vistos.add((numero, rot, ano, parte))
        familia = [v for v in vers if v[0] == num and (num != 5 or v[1] == parte)] if num else []
        esta = next((v for v in familia if v[2] == ano), None)
        nome = rot + ("/" + ano if ano and "/" not in rot else "")
        if ano and familia and not esta:
            avisos.append("%s: a base tem a versão de %s. Confira o ano." % (nome, " e a de ".join(sorted({v[2] for v in familia}))))
            continue
        if esta and prot:
            desde, ate = sseg._data(esta[4].get("vigente_desde")), sseg._data(esta[4].get("vigente_ate"))
            if desde and prot < desde and num not in FACULTATIVAS:
                avisos.append("%s só vale desde %s; o protocolo é de %s." % (nome, desde.strftime("%d/%m/%Y"), prot.strftime("%d/%m/%Y")))
            elif ate and prot > ate:
                avisos.append("%s valeu até %s; o protocolo é de %s (vale a %s)." % (
                    nome, ate.strftime("%d/%m/%Y"), prot.strftime("%d/%m/%Y"), esta[4].get("substituida_por", "versão nova")))
        if not ano and prot and any(v[4].get("vigente_ate") for v in familia):
            continue   # sem o ano, e a norma tem mais de uma versão na base: não dá para dizer em qual procurar o item
        if not arq or (esta and esta[4].get("vigente_ate")):   # sem PDF, ou o PDF da base é o da versão seguinte
            continue
        if item_na_norma(numero, arq) is False:
            avisos.append("Item %s não aparece na %s. Confira o número no PDF." % (numero, nome))
    return list(dict.fromkeys(avisos))


def do_processo(pasta, exigencias):
    """{id: [avisos]} das exigências salvas (texto final), pela data de protocolo da pasta do processo."""
    def ler(nome):
        try:
            with open(os.path.join(pasta, nome), encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return {}
    prot = ler("marcos-resumo.json").get("protocolo") or ler("pre-analise.json").get("data_protocolo")
    out = {}
    for e in exigencias:
        if (e.get("final") or "").strip():
            a = conferir(e["final"], e.get("fundamento") or "", prot)
            if a:
                out[e["id"]] = a
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    p = a.pop(a.index("--protocolo") + 1) if "--protocolo" in a else None
    print("\n".join(conferir(a[0], protocolo=p)) or "Nada a avisar.")
