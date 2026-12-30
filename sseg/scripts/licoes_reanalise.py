#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_reanalise.py — conferências da reanálise que saíram do aprendizado com as análises dos colegas (reanálises do
Sd Patrick, CA da Sd Faleiro no A00050906AA001 e treino às cegas com CIAs do Sd Carpes concluídas por outros
analistas). As 17 lições foram aprovadas pelo Átila em 20/12/2026, com três ressalvas:
  - a 13 é só aviso: a reanálise confere os itens da CIA (Portaria 010/2018, Art. 3º, § 2º; RT 05 P1.1, 6.4.4.2);
    achado novo vai ao analista, que decide se notifica por autotutela (Art. 2º, § 2º);
  - a 10 só com a parte que tem norma: população por compartimento na planta (RT de Implantação, 6.3.6.1.2.4,
    Nota 02); distribuir a população limitada por laudo entre os compartimentos é aviso, não regra;
  - a 4 cita o item 5.8.4.1 da RT 11; a 12 só entra com as medidas exigidas para a ocupação, cada uma com a norma dela.
Lições 105 a 138 (rodadas às cegas de 24 a 27/12 e o que o Sgt Brito apontou no A00045860AA001) aprovadas pelo Átila em 29/12/2026:
licoes_105_138.py, com o que foi conferido no PDF; daqui mudaram a separação dos itens de desenho (126) e o aviso da compartimentação (136).
Lições 103 e 104 (comparação do A00004190AC001 com a decisão) aprovadas pelo Átila em 23/12/2026: licoes_69_100.py; daqui mudou a linha da
central de GLP (40), que não sai mais para área de armazenamento de revenda.
Lições 69 a 100 (rodadas às cegas de 22 e 23/12) aprovadas pelo Átila em 23/12/2026: estão no licoes_69_100.py, com o que foi conferido
no PDF e as três que não entraram; daqui mudaram a leitura da população (70 e 86), os recortes (74, 84 e 98) e a linha de viaturas (95).
Lições 46 a 67 (rodadas às cegas de 22/12) aprovadas pelo Átila em 23/12/2026: estão no licoes_46_67.py, com o que foi conferido
no PDF; a 57 (contagem "População máxima NN pessoas"), a 61 (campo 3 maior que a planta é só aviso) e a 67 (múltiplo exato do campo
3) mudaram linhas daqui.
Lições 42 a 45 (reanálise do A00048630AA001 pela Sd Faleiro) aprovadas pelo Átila em 22/12/2026, com duas correções dele:
detecção não se cobra em planta (RT 05 P1.1, Anexo L, Tabela L.2: na análise, só o memorial) e a aba de 0,90 m pode estar
em outra fachada. Conferidas no PDF: Tabelas L.1 e L.2; RT 05 P07, 5.5; RT 04, 5.3.7, 5.3.8 e 5.3.8.1.
Lições 37 a 41 (treino às cegas do A00010683AA002) aprovadas pelo Átila em 21/12/2026: conta da população com a área da
planta nova, circulação somada à sala, um item só para a diferença com o campo 3, capacidade do GLP desenhada em linhas
e retirada parcial de símbolo ou legenda. Conferidas no PDF: RT 11, 5.3 e Notas (B), (H) e (P) da Tabela 1; RT de
Implantação, 6.3.6.1.2.4, Nota 02. A norma diz "mínimos aceitáveis" e não fala em arredondar: por isso é "??".
Lições 24 a 36 (treino às cegas de 21/12: A00036904AA002 e A00017004AA001) aprovadas pelo Átila em 21/12/2026;
RT 14 (5.4.1.1, 5.4.3.2, Tabela 2) e RT 10/2024 (5.1.2, a) conferidas no PDF antes de aplicar.
Lições 20 a 23 (treino às cegas do A00045247AB001) aprovadas pelo Átila em 21/12/2026: item de desenho sem mudança de
texto vira "não dá para ver" com recorte; recorte em volta de cada ambiente citado na CIA; porta "mantida aberta"
(Anexo D) só no 5.5.4.9; F-8 com assentos fixos pela Nota N do Anexo A (as duas últimas conferidas no PDF da RT 11).
Lições 18 e 19 (treino às cegas do A00009804AB001) aprovadas pelo Átila em 20/12/2026: ressalva de dispensa na CIA e
o JSON do SOL não prova o que o RT consegue editar.

A pré-análise (pre_analise.py) chama secao() quando é reanálise. O que dá para conferir sem IA vira linha marcada
("!!" achado, "??" conferir); o resto vai como roteiro para o Claude da reanálise, que lê a pré-análise primeiro.
"""

import datetime
import glob
import html
import os
import re
import subprocess

# 23/12/2026 (lições 70 e 86): também "Pop.: 2 pessoas", "P: 2 pessoas", "Po. Total: 3", "População conforme (...): 1.212"
POP = re.compile(r"(?:\bPOPULA[ÇC][ÃA]O|\bPOP\b\.?|\bPO\.)\s*(TOTAL)?(?:[^=:\n]{0,20}|\s*conforme[^=:\n]{0,90})[=:]\s*(\d{1,3}\.\d{3}|\d{1,5})(?![\d,])|"
                 r"(?<![\w.])P()\s*[:=]\s*(\d{1,3}\.\d{3}|\d{1,5})(?=\s*PESSOA)", re.I)
PLACA = re.compile(r"placa|lota[çc][ãa]o|sinaliza[çc]", re.I)
MEDIDA = re.compile(r"\b(\d{2,3}(?:[.,]\d)?)\s*[xX]\s*(\d{2,3}(?:[.,]\d)?)\b")
DESATIVADA = re.compile(r"desativad[ao]s?", re.I)
DESENHO = re.compile(r"linha de chamada|\bcor\b|na cor|em vermelho|fachada|sentido de abertura|hachur|\bescala\b|representa[çc]",
                     re.I)
ABERTA = re.compile(r"perman\w+\s+(totalmente\s+)?abert|mantid\w+\s+(totalmente\s+)?abert|anexo\s+[\"“]?d\b", re.I)
AMBIENTES = ("copa", "cozinha", "refeitório", "tesouraria", "cofre", "SAO", "depósito", "almoxarifado", "estoque",
             "escritório", "recepção", "auditório", "vestiário", "lavanderia", "câmara fria", "casa de máquinas",
             "central de GLP", "subestação", "gerador", "CPD", "arquivo", "dormitório", "alojamento", "garagem",
             "salão de festas", "brinquedoteca", "academia", "sala de reunião", "sala de aula", "laboratório",
             "oficina", "despensa", "palco", "mezanino", "subsolo", "guarita")
CAPACIDADE = re.compile(r"\b(?:(\d{1,2})\s*-?\s*A\s*:\s*)?(\d{1,3})\s*-?\s*B\s*(?::\s*C)?\b")
AREA_QUADRO = re.compile(r"[ÁA]REA\s+(?:CONSTRU[ÍI]DA\s+)?TOTAL[^:=\n]{0,45}[:=]\s*(\d{1,3}(?:\.\d{3})*,\d{1,2}|\d+,\d{1,2})\s*m",
                         re.I)
TERMOS_ITEM = ("extintor", "hidrante", "mangotinho", "botoeira", "acionador", "alarme", "detector", "sprinkler",
               "chuveiro", "isolamento", "parede corta-fogo", "mezanino", "escada", "rampa", "corrimão", "guarda-corpo",
               "porta", "saída", "iluminação", "sinalização", "central de GLP", "GLP", "tanque", "IBC", "vaso de pressão",
               "recalque", "reservatório", "RTI", "viatura", "escala", "legenda", "quadro de áreas", "população")  # "escala" não vira recorte: caía no carimbo (lição 218)
PESSOAS = re.compile(r"(?<![\d.,/])(\d{1,2}\.\d{3}|\d{1,5})\s*PESSOAS?\b(?!\s*(?:/|POR\b))", re.I)
AREA_M2 = re.compile(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+[.,]\d{1,2})\s*m(?:²|2\b)", re.I)
CIRC = re.compile(r"\bcirc(?:\.|ula[çc][ãa]o\b|ula[çc][õo]es\b)", re.I)
CAP_GLP = re.compile(r"\b\d[\d.,]*\s*kg\b|\bP\s*-?\s*(?:13|20|45|90|190)\b", re.I)
GRAFICO = re.compile(r"(?:retirar|remover|excluir|suprimir)[^.]{0,80}?(?:s[íi]mbolo|legenda|hachura|acabamento)", re.I)
# RT 11, Anexo A, Tabela 1 — só as divisões com densidade por m² sem condição (pessoas por m²)
DENSIDADE = {"B": 1 / 15, "C": 1 / 5, "D": 1 / 7, "F-1": 1 / 3, "F-2": 1, "F-5": 1, "F-8": 1, "F-3": 2, "F-6": 2, "F-7": 2, "F-9": 2,
             "F-10": 2, "F-11": 2, "F-12": 2, "F-4": 1 / 3, "G-4": 1 / 20, "G-5": 1 / 20, "H-1": 1 / 7, "H-6": 1 / 7,
             "H-4": 1 / 7, "H-5": 1 / 7, "I": 1 / 10, "J": 1 / 30, "L-1": 1 / 3, "L-2": 1 / 10, "L-3": 1 / 10,
             "M-2": 1 / 10, "M-3": 1 / 10, "M-5": 1 / 10}
# Lição 42: o que o laudo costuma prometer → nome da medida no campo 4 e onde se confere na análise (RT 05 P1.1, Anexo L:
# Tabela L.1, coluna "A" = memorial e planta; Tabela L.2 = só os dados do memorial, existência na vistoria).
PROMESSAS = (("detecção", r"detec[çc][ãa]o|detector", "detec", False), ("alarme", r"alarme", "alarme", True),
             ("chuveiros automáticos", r"chuveiros? autom|sprinkler", "chuveiro", False),
             ("controle de fumaça", r"controle de fuma[çc]a|exaust[ãa]o de fuma", "fuma", False),
             ("iluminação de emergência", r"ilumina[çc][ãa]o de (?:emerg|aclar)", "ilumina", False),
             ("brigada", r"brigad", "brigada", False), ("plano de emergência", r"plano de emerg", "plano", False),
             ("rede seca", r"rede seca", "rede seca", True), ("extintores", r"extintor", "extintor", True), ("hidrantes", r"hidrante|mangotinho", "hidrante", True))
COMPENSA = re.compile(r"medidas? compensat[óo]rias? (?:propost|adotad|sugerid|a serem|que ser[ãa]o)|como (?:forma de )?medidas? compensat[óo]ria|medidas? compensat[óo]rias?\s*:|(?-i:MEDIDAS?(?:\(S\))? COMPENSAT[ÓO]RIAS?(?:\(S\))?)", re.I)
NORMA_ANTIGA = re.compile(r"37\.?380")
RESSALVA = re.compile(r"desconsiderar\s+(est[ae]|a presente)\s+(notifica|exig|item|inconformidade)|"
                      r"caso o sistema n[ãa]o permit|se o sistema n[ãa]o permit", re.I)

ROTEIRO = [
    "Item que sumiu da planta ou do cadastro: antes de dar como cumprido, ver se a população mudou ou se houve laudo "
    "ou recurso deferido no meio (lição 1). Sumir por isso não é corrigir na planta: registrar o porquê.",
    "REITERO só quando o RT manteve a mesma solução. Solução diferente que também não atende vira exigência nova, "
    "com texto próprio (lição 2).",
    "Recorte que não mostra o assunto não prova nada: procurar o texto (rótulo, número, cota) na prancha inteira "
    "antes de concluir (lição 3).",
    "Saída de emergência: conferir a largura em cada rota de fuga até a porta que cada setor usa de fato, não só na "
    "saída que o RT alterou (lição 5; RT 11, 5.4.1.2 e 5.4.1.2.1).",
    "Escada que passou de 2,20 m de largura: corrimão intermediário com segmentos de 1,20 m a 1,80 m e lanços de no "
    "mínimo 1,10 m (lição 4; RT 11, 5.8.4.1, alíneas a e b). Correção de uma exigência pode criar outra.",
    "Cadastro (campo 3, 4 e 5) se confere pelo JSON, sem planta (lição 7). No campo 4, ler se a medida está marcada "
    "Sim ou Não (inclusive compartimentação), não só se ela aparece na lista (lição 15). O subcampo \"compartimentacao\" falso na ficha não prova o \"Não\" (lição 136).",
    "Na legenda, vale o rótulo junto ao desenho, não o quadro padrão de simbologia (lição 15).",
    "Notificação diz onde está o problema: prancha, pavimento, ambiente ou número do equipamento (lição 9).",
    "Achado novo que toca um item já dado como cumprido reabre o item e ele é decidido de novo (lição 11).",
    "Compartimento novo ou redefinido: conferir nele as medidas exigidas para a ocupação (extintor, saídas e, se "
    "exigidas, iluminação e sinalização), cada exigência com o item da norma da medida (lição 12).",
    "Exigência de posição (extintor, porta, parede): olhar em volta do elemento citado mesmo sem mudança de texto na "
    "prancha; mudança só de desenho não aparece na comparação de texto (lição 14).",
    "Escopo: a reanálise confere os itens da CIA (Portaria 010/2018, Art. 3º, § 2º). Pode-se conferir o resto, mas "
    "achado novo é AVISO ao analista em \"Observações\"; se ele decidir notificar, é por autotutela (Art. 2º, § 2º) "
    "(lição 13).",
    "Exigência da CIA com ressalva de dispensa (\"caso o sistema não permita, desconsiderar\"): se o dado não mudou, "
    "o item conta como dispensado pela própria CIA e não vira REITERO; desconfiança de que o sistema permitia vai "
    "como aviso em \"Observações\" (lição 18, A00009804AB001).",
    "O JSON do SOL mostra o dado, não o que o RT consegue editar na tela: ter o campo (ex.: subsolo por ocupação "
    "subsidiária) não prova que o RT podia corrigi-lo. Não concluir pelo JSON o que o sistema permite (lição 19).",
    "Item de desenho (linha de chamada, cor, fachada, sentido de abertura) sem mudança no texto da planta: a "
    "comparação de texto não enxerga desenho. Marcar \"não dá para ver\" e olhar o recorte da região, nunca "
    "reiterar só porque o texto não mudou (lição 20).",
    "Ambiente citado na CIA (copa, tesouraria, SAO...): procurar o nome na planta nova e olhar o recorte em volta, "
    "mesmo sem mudança de texto (lição 21).",
    "Nota de porta \"permanece aberta\" / Anexo D: o 5.5.4.9 da RT 11 só vale para porta de saída em comunicação "
    "direta com o espaço livre exterior térreo (e, pela nota, acesso de ocupação autônoma em edificação mista), fora "
    "das divisões F-5, F-6, F-11, F-12, grupo L e M-2. Porta interna não cabe nele: exigência com esse fundamento "
    "(lição 22).",
    "Copa ou refeitório reclassificado como F-8: \"será admitido o layout dos assentos fixos (permanente) apresentado "
    "em planta baixa\" para a população (RT 11, Anexo A, Nota N); cozinha e apoio pela Nota H (1 pessoa/7 m²) "
    "(lição 23).",
    "Legenda: antes de escrever \"a legenda não indica\", buscar o termo no texto da prancha INTEIRA e mostrar ao "
    "analista o que achou; achando, perguntar se o símbolo usado é o da legenda (lição 25).",
    "Exigência com vários pedidos (tanques, IBCs, vasos...): decidir cada pedido separado, nunca um Ok para todos; o "
    "que seguir com o mesmo rótulo da planta anterior vem destacado (\"rótulo igual ao de antes, aceita?\") "
    "(lição 27).",
    "ART e procuração: julgar só pela mais recente de cada papel e dizer qual arquivo foi lido; a substituída não "
    "gera REITERO (lição 29).",
    "Antes de fechar a análise: listar as perguntas ligadas a itens da CIA anterior que ficaram sem resposta clara e "
    "pedir a decisão do analista em cada uma (lição 30).",
    "Item da CIA que ficou em \"não dá para ver\" não autoriza CA: com qualquer um deles a conclusão é "
    "\"indefinida\", com a lista do que falta conferir (lição 34).",
    "Exigência nova por autotutela: parágrafo inteiro, em linha própria, no fim do item (Portaria 010/2018, Art. 2º, "
    "§ 2º); a revisão da CIA acusa o parágrafo quebrado (lição 28).",
    "População de compartimento que mudou: refazer área × densidade com a área escrita na planta NOVA, não a antiga (ler "
    "no recorte quando a área não sai no texto). Valor abaixo do cálculo ou cortado para menos é achado: a Tabela 1 traz "
    "os \"mínimos aceitáveis\" (RT 11, 5.3 e Anexo A, Nota B); a norma não fala em arredondar, a decisão é do analista. "
    "Cozinha e apoio pela Nota H; depósito de acesso esporádico pode usar a Nota P (lição 37).",
    "Rótulos \"Circ.\" que sumiram com a sala vizinha crescendo em área parecida: a circulação foi somada à sala. Cumpre o "
    "pedido, não vira exigência nova (lição 38).",
    "Campo 3 menor que a soma da planta: um item só, com a soma total. Campo 3 maior: só aviso (lição 61). Soma que é múltiplo exato do "
    "campo 3: rótulo repetido nas pranchas, não é diferença (lição 67). Item separado só quando a ocupação de um "
    "compartimento estiver errada ou faltar o dado exigido nele (RT de Implantação, 6.3.6.1.2.4, Nota 02) (lição 39).",
    "Central de GLP sem \"kg\" ou \"P-45\" no texto: a capacidade pode estar desenhada em linhas. Olhar o recorte da "
    "central; sem ele o item fica \"não dá para ver\", nunca REITERO (lição 40).",
    "Item gráfico sem efeito na segurança (símbolo ou legenda a retirar): se o RT tirou a maior parte e sobrou resto, não "
    "reiterar sozinho; dizer o que sobrou e onde, e perguntar ao analista se aceita (lição 41).",
    "Laudo deferido: conferir cada medida que ele promete só onde ela se analisa. Campo 4 e memorial para todas; planta só "
    "para o que a coluna \"A\" da Tabela L.1 manda representar (RT 05 Parte 1.1, Anexo L). Detecção não se cobra em planta: "
    "é da Tabela L.2, só memorial na análise (lição 42).",
    "Isolamento de riscos por norma antiga (Decreto 37.380/97): ver antes se a edificação é regularizada. A dispensa da "
    "norma atual é só das existentes regularizadas entre 28/04/1997 e 26/12/2013, fora F-6 (RT 05 Parte 07, 5.5, c, e "
    "5.5.1); a não regularizada segue a RT 04/2022 (lição 43).",
    "Áreas isoladas uma sobre a outra com menos de 3,00 m entre as aberturas (RT 04, 5.3.7): com 1,20 m ou mais, procurar aba "
    "ou marquise corta-fogo, recuo ou projeção de 0,90 m (podem somar) em TODAS as fachadas, no corte e na planta baixa "
    "(5.3.8 e 5.3.8.1). Faltando fachada: \"não dá para ver\" e pedir as que faltam, sem dizer que a distância está errada "
    "(lição 44).",
    "Isolamento de riscos contestado: avisar o analista de quais medidas voltam se ele cair (a edificação inteira, com as "
    "ocupações e as áreas das partes, nas tabelas do Decreto). É aviso, não exigência (lição 45).",
    "Exigência de documento: conferir na lista de documentos do processo (seção \"Documentos dos envolvidos\") "
    "antes de reiterar (lição 17). Cadastro da análise anterior: \"O que mudou no cadastro\" (lição 16).",
]


def _ms(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1000)
    except (TypeError, ValueError, OSError):
        return None


def entre_analises(marcos_lista):
    """Laudo de inviabilidade ou recurso concluído depois da última CIA de análise técnica (lição 1)."""
    ms = sorted((m for m in marcos_lista or [] if isinstance(m, dict)), key=lambda m: m.get("dthMarco") or 0)
    ult = max((m.get("dthMarco") or 0 for m in ms if (m.get("descricao") or "").startswith("Conclusão de análise técnica - CIA")),
              default=None)
    if ult is None:
        return []
    out = []
    for m in ms:
        d = (m.get("descricao") or "")
        if (m.get("dthMarco") or 0) > ult and re.search(r"inviabilidade|recurso", d, re.I) and re.search(r"Conclus|Finaliza|Deferi|Indeferi|Decis", d, re.I):
            q = _ms(m.get("dthMarco"))
            out.append("%s %s" % (q.strftime("%d/%m/%Y") if q else "?", d))
    return out


def _id_da_cia(pasta):
    """Número do arquivo da última CIA na pasta (cia-<id>.txt), ou None."""
    ids = [int(m.group(1)) for f in glob.glob(os.path.join(pasta, "cia-*.txt")) for m in [re.search(r"cia-(\d+)\.txt$", f)] if m]
    return max(ids) if ids else None


def _data_da_cia(marcos_lista):
    """Data (AAAA-MM-DD) da última CIA nos Marcos, ou None."""
    ds = [_ms(m.get("dthMarco")) for m in marcos_lista or [] if re.match(r"Conclus[ãa]o de an[áa]lise t[ée]cnica - CIA", m.get("descricao") or "")]
    ds = [d for d in ds if d]
    return max(ds).strftime("%Y-%m-%d") if ds else None


def texto_pdf(arq):
    try:
        r = subprocess.run(["pdftotext", "-layout", arq, "-"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def populacao_planta(txt):
    """(soma dos rótulos de compartimento, total declarado na planta ou None, nº de rótulos)."""
    soma, total, n = 0, None, 0
    for m in POP.finditer(txt or ""):
        v = int((m.group(2) or m.group(4)).replace(".", ""))
        if m.group(1):
            total = v
        elif not PLACA.search(m.group(0)):  # placa de lotação e nota de sinalização não são compartimento (lição 70)
            soma += v
            n += 1
    if not n:  # 23/12/2026 (lição 57): "População máxima 54 pessoas", sem "=" nem ":", era contado como zero rótulo
        v = pessoas_planta(txt)
        m = re.search(r"POPULA[ÇC][ÃA]O\s*TOTAL\D{0,10}(\d{1,5})", txt or "", re.I)
        soma, n, total = sum(v), len(v), int(m.group(1)) if m and total is None else total
    return soma, total, n


def medidas_lxa(txt):
    return {"%sx%s" % (a.replace(",", "."), b.replace(",", ".")) for a, b in MEDIDA.findall(txt or "")}


def _plantas(pasta):
    pl = os.path.join(pasta, "plantas")
    todos = sorted(glob.glob(os.path.join(pl, "*.pdf")))
    antes = [f for f in todos if os.path.basename(f).lower().startswith("anterior")]
    return [f for f in todos if f not in antes], antes


def _id_prancha(f):
    m = re.search(r"\((\d{4,})\)\.pdf$|^depois-(\d+)-", os.path.basename(f), re.I)
    return (m.group(1) or m.group(2)) if m else None


def _nova(f, api, marcos_lista):
    """A prancha entrou depois da última CIA? Sem data ou sem marcos, conta como trocada."""
    cias = [m.get("dthMarco") or 0 for m in marcos_lista or [] if isinstance(m, dict) and
            (m.get("descricao") or "").startswith("Conclusão de análise técnica - CIA")]
    inc = [e.get("dthInclusao") for e in (api or {}).get("elemGraficos") or [] if str((e.get("arquivo") or {}).get("id")) == _id_prancha(f)]
    return not cias or not inc or not inc[0] or inc[0] > max(cias)


def ressalvas(cia_txt):
    """Trechos da CIA anterior com ressalva de dispensa (lição 18, aprovada em 20/12/2026)."""
    out = []
    for par in re.split(r"\n\s*-\s+", cia_txt or ""):
        if RESSALVA.search(par):
            out.append(" ".join(par.split())[:140])
    return out


def ambientes_citados(cia_txt):
    """Ambientes da lista que a CIA cita (lição 21), na ordem da lista."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))  # noqa: E731
    txt = sa(cia_txt or "")
    return [a for a in AMBIENTES if re.search(r"\b%s\b" % re.escape(sa(a)), txt)]


def itens_desenho(cia_txt):
    """Trechos da CIA que pedem algo de desenho (lição 20)."""
    import licoes_69_100 as l69
    # 29/12/2026 (lição 126, A00004394AE001): sem o cabeçalho da CIA, e "1. Outros - A planta..." também abre item
    ps = re.split(r"\n\s*(?:\d+\.\s*(?:Outros\s*)?)?-\s+", "\n" + l69.exigencias(cia_txt))[1:]
    ps = [re.split(r"\n\s*\n|\n\s*\d+\.\s*Outros\b|\n\s*CBMRS \d", p)[0] for p in ps]
    return [" ".join(p.split())[:120] for p in ps if DESENHO.search(p)]


def recortes_ambientes(pdfs, nomes, destino, maximo=8):
    """Recorta a planta em volta de cada ambiente citado (lição 21). Devolve [(nome, arquivo)] e [nomes sem rótulo].
    23/12/2026 (lições 74, 84 e 98): fora a legenda e o carimbo, primeiro a nota do desenho, com a caixa de texto inteira."""
    import licoes_69_100 as l69
    import palpite_local as pl
    feitos, sem = [], []
    for nome in nomes:
        pontos, legenda = [], False
        for i, pdf in enumerate(pdfs):
            try:
                ws, tam = pl.palavras(pdf)
            except Exception:  # noqa: BLE001
                continue
            bl = l69.blocos(pdf)
            for pg in sorted(ws):
                oc = [(0, x, y) for x, y in pl.ocorrencias(ws[pg], nome)]
                if nome == "porta":
                    oc += [(1, x, y) for x, y in l69.pontos_da_porta(ws[pg])]
                for extra, x, y in oc:
                    if l69.na_legenda(ws[pg], tam[pg], x, y):
                        legenda = True
                        continue
                    nota = any(b[0] == pg and b[1] - 2 <= x <= b[3] + 2 and b[2] - 2 <= y <= b[4] + 2 and len(b[5].split()) >= 3 for b in bl)
                    pontos.append((extra, 0 if nota else 1, i, pdf, pg, x, y, tam[pg]))
        n, onde = 0, []
        for _e, _n, _i, pdf, pg, x, y, t in sorted(pontos, key=lambda p: p[:3]):
            if n >= 2:
                break
            if len(feitos) >= maximo:
                return feitos, sem
            if any(o[0] == pdf and o[1] == pg and abs(o[2] - x) < 120 and abs(o[3] - y) < 120 for o in onde):
                continue
            os.makedirs(destino, exist_ok=True)
            arq = os.path.join(destino, "amb%02d_%s.jpg" % (len(feitos) + 1, re.sub(r"\W+", "_", nome)[:20]))
            cx = pl._caixa(x, y, t)
            if nome in l69.TERMOS_FOTO:  # a ponta da linha de chamada fica longe do rótulo
                cx = [cx[0] - 120, cx[1] - 120, cx[2] + 120, cx[3] + 120]
            try:
                dados = pl.recorte(pdf, pg, l69.caixa_do_texto(pdf, pg, x, y, cx), 0, dpi=110, jpeg=True)
            except Exception:  # noqa: BLE001
                continue
            with open(arq, "wb") as fh:
                fh.write(dados)
            feitos.append((nome, arq))
            onde.append((pdf, pg, x, y))
            n += 1
        if not n:
            sem.append(nome + (" (só na legenda)" if legenda else ""))
    return feitos, sem


def extintores_fracos(txt):
    """Capacidades de extintor na planta com parte B abaixo de 10-B (lição 24): RT 14, 5.4.1.1 (unidade extintora) e
    5.4.3.2 (abaixo do risco baixo da Tabela 2, 10-B, não conta para a Tabela 2). Aviso: o agente e a classe de risco
    são do analista (CO2 2-B:C ainda é unidade extintora pelo 5.4.1.1, c)."""
    out = set()
    for m in CAPACIDADE.finditer(txt or ""):
        b = int(m.group(2))
        if 0 < b < 10:
            out.add(re.sub(r"\s+", "", m.group(0)).upper())
    return sorted(out)


def area_quadro(txt):
    """Maior 'ÁREA (CONSTRUÍDA) TOTAL ...: n m²' do texto da planta (lição 26), em m²; None sem rótulo."""
    v = [float(x.replace(".", "").replace(",", ".")) for x in AREA_QUADRO.findall(txt or "")]
    return max(v) if v else None


def termos_dos_itens(cia_txt):
    """Termos de equipamento/ambiente citados nos itens da CIA (lições 32 e 35)."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))  # noqa: E731
    import licoes_69_100 as l69
    cia_txt = l69.exigencias(cia_txt)  # 23/12/2026 (lição 84): sem o cabeçalho, onde o nome da ocupação trazia "GLP"
    txt = sa(cia_txt or "")
    out = [x for x in TERMOS_ITEM if x != "escala" and re.search(r"\b%s" % re.escape(sa(x)), txt)] + ambientes_citados(cia_txt)
    if l69.FOTO.search(cia_txt):
        out = list(l69.TERMOS_FOTO) + out
    if re.search(r"reserva tecnica|reservatorio|\brti\b|total hidrante", txt):  # 29/12/2026 (lição 190): o mesmo elemento com quatro nomes
        out += ["reserva técnica", "reservatório", "RTI", "total hidrante"]
    return list(dict.fromkeys(out))


def busca_termos(termos, txt_antes, txt_depois):
    """Ocorrências de cada termo no texto inteiro das pranchas antes e depois (lição 32: não depender da lista de
    mudanças, que pode vir cortada)."""
    import unicodedata
    sa = lambda s: "".join(c for c in unicodedata.normalize("NFKD", (s or "").lower()) if not unicodedata.combining(c))  # noqa: E731
    a, d = sa(txt_antes), sa(txt_depois)
    return [(x, len(re.findall(r"\b%s" % re.escape(sa(x)), a)), len(re.findall(r"\b%s" % re.escape(sa(x)), d)))
            for x in termos]


def razao_escala(ws_a, ws_d):
    """Razão (depois/antes) das distâncias entre os mesmos rótulos que aparecem uma única vez nas duas páginas
    (lição 33). Perto de 0,5 sugere 1:50 → 1:100. Indício, não prova. None sem pares suficientes."""
    import itertools
    import statistics
    def unicos(ws):
        c = {}
        for w in ws:
            if len(w[0]) >= 3 and not w[0].isdigit():
                c.setdefault(w[0], []).append(((w[1] + w[3]) / 2, (w[2] + w[4]) / 2))
        return {k: v[0] for k, v in c.items() if len(v) == 1}
    ua, ud = unicos(ws_a), unicos(ws_d)
    comuns = sorted(set(ua) & set(ud))[:40]
    r = []
    for p, q in itertools.combinations(comuns, 2):
        da = ((ua[p][0] - ua[q][0]) ** 2 + (ua[p][1] - ua[q][1]) ** 2) ** 0.5
        dd = ((ud[p][0] - ud[q][0]) ** 2 + (ud[p][1] - ud[q][1]) ** 2) ** 0.5
        if da > 50:
            r.append(dd / da)
    return round(statistics.median(r), 2) if len(r) >= 10 else None


def pessoas_planta(txt):
    """Números dos rótulos \"n PESSOAS\" da planta, fora os de total (lição 37)."""
    out = []
    for m in PESSOAS.finditer(txt or ""):
        if not re.search(r"total[^\n]{0,25}\Z", txt[max(0, m.start() - 40):m.start()], re.I):
            out.append(int(m.group(1).replace(".", "")))
    return out


def conta_populacao(area, declarado, divisoes):
    """Texto do achado quando a população declarada fica abaixo de área × densidade (lição 37; RT 11, Anexo A, Tabela 1
    e Notas B, H e P); None se atende. Entre as densidades possíveis vale a mais próxima do declarado: a escolha da
    densidade certa é do analista. Só pega o corte para menos: abaixo da metade do cálculo pode ser outra densidade."""
    divisoes = [re.sub(r"^([A-M])\s*(\d{1,2})$", r"\1-\2", (d or "").strip().upper()) for d in divisoes]  # 30/12/2026 (lição 200): F8 = F-8
    ds = {DENSIDADE.get(d) or DENSIDADE.get(d.split("-")[0]) for d in divisoes if d and not re.match(r"G-[1236]", d)}
    if not ds or None in ds:  # A, E, H-2, H-3, M-1: a conta não é só área do compartimento × densidade; não acusar
        return None
    ds.add(1 / 7)
    if any(d.startswith("J") for d in divisoes):
        ds.add(1 / 10)
    if not area or not declarado:
        return None
    calc = min((area * d for d in ds), key=lambda c: abs(c - declarado))
    if declarado >= calc - 0.005 or declarado < calc * 0.5:
        return None
    return "%.2f m² dá %.2f, a planta diz %d" % (area, calc, declarado)


def pares_area_populacao(txt):
    """[(área, pessoas)] dos rótulos em que as duas estão na mesma linha do texto, no mesmo rótulo (lição 37)."""
    out = []
    for linha in (txt or "").splitlines():
        for parte in re.split(r"\s{3,}", linha):
            a, p = AREA_M2.findall(parte), PESSOAS.findall(parte)
            if len(a) == 1 and len(p) == 1:
                v = a[0].replace(".", "").replace(",", ".") if "," in a[0] else a[0]
                out.append((float(v), int(p[0].replace(".", ""))))
    return out


def centrais_glp(pdf):
    """[(página, x, y)] do hexágono de seis raios, símbolo usual da central de GLP, achado no desenho vetorial (lição 40).
    Pode trazer também o da legenda. Lista vazia sem PyMuPDF ou sem o símbolo: não prova que a central falta."""
    import math
    try:
        import cotas_desenho
        doc = cotas_desenho._fitz().open(pdf)
    except Exception:  # noqa: BLE001
        return []
    out = []
    for n, p in enumerate(doc, 1):
        m, raios = p.rotation_matrix, {}

        def raio(c, q):
            L = math.hypot(q[0] - c[0], q[1] - c[1])
            if 4 <= L <= 40:
                raios.setdefault((round(c[0]), round(c[1])), []).append((L, math.degrees(math.atan2(q[1] - c[1], q[0] - c[0])) % 360))
        for d in p.get_drawings():
            for i in d["items"]:
                if i[0] != "l":
                    continue
                a, b = i[1] * m, i[2] * m
                a, b = (a.x, a.y), (b.x, b.y)
                raio(a, b)
                raio(b, a)
                meio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                raio(meio, a)
                raio(meio, b)
        achados = []
        for c, v in raios.items():
            for L, ang in v[:12] if len(v) >= 6 else []:
                iguais = [x for l2, x in v if abs(l2 - L) <= 0.12 * L]
                if all(any(abs((x - ang - k * 60 + 180) % 360 - 180) < 6 for x in iguais) for k in range(6)):
                    if not any(abs(c[0] - o[0]) < 15 and abs(c[1] - o[1]) < 15 for o in achados):
                        achados.append(c)
                    break
        out += [(n, x, y) for x, y in achados]
    return out


def recortes_licoes_37_40(pdfs, cia_txt, destino):
    """Recortes dos rótulos \"n PESSOAS\" (se a CIA fala de população) e da central de GLP (se a CIA fala dela)."""
    import licoes_69_100 as l69
    import palpite_local as pl
    import time
    cia_txt = l69.exigencias(cia_txt)  # lição 84: sem o cabeçalho da CIA
    alvos, fim = [], time.time() + 60  # planta pesada leva ~20 s; a pré-análise não pode ficar minutos nisso
    for pdf in pdfs:
        if re.search(r"popula[çc]", cia_txt or "", re.I):
            try:
                ws, tam = pl.palavras(pdf)
            except Exception:  # noqa: BLE001
                ws, tam = {}, {}
            for pg in sorted(ws):
                alvos += [("populacao", pdf, pg, x, y) for termo in ("pessoas", "pessoa")
                          for x, y in [o for o in pl.ocorrencias(ws[pg], termo) if not l69.na_legenda(ws[pg], tam[pg], *o)][:6]]
        if re.search(r"\bGLP\b", cia_txt or "") and time.time() < fim:
            alvos += [("central_glp", pdf, pg, x, y) for pg, x, y in centrais_glp(pdf)[:3]]
    feitos, conta = [], {}
    for nome, pdf, pg, x, y in alvos:
        if conta.get(nome, 0) >= 6:
            continue
        conta[nome] = conta.get(nome, 0) + 1
        arq = os.path.join(destino, "%s_%02d.jpg" % (nome, conta[nome]))
        try:
            os.makedirs(destino, exist_ok=True)
            dados = pl.recorte(pdf, pg, l69.caixa_do_texto(pdf, pg, x, y, [x - 170, y - 110, x + 170, y + 110]), 0, dpi=130, jpeg=True)
            with open(arq, "wb") as fh:
                fh.write(dados)
            feitos.append((nome, arq))
        except Exception:  # noqa: BLE001
            pass
    return feitos


def linhas_37_41(cia_txt, txt_antes, txt_depois, api, recortes=()):
    """Linhas das lições 37 a 41 para a pré-análise e para o treino às cegas. `recortes`: [(nome, caminho mostrado)]."""
    import licoes_69_100 as l69
    import licoes_46_67 as l46
    L, car = [], ((api or {}).get("caracteristica") or {})
    cia = cia_txt or ""
    divs = [((o.get("cnae") or {}).get("divisao") or "") for o in car.get("ocupacoes") or []]
    contas = list(dict.fromkeys(c for a, n in pares_area_populacao(txt_depois) for c in [conta_populacao(a, n, divs)] if c))
    if contas:
        L.append("?? População abaixo de área × densidade na planta nova: %s. A Tabela 1 traz os \"mínimos aceitáveis\" (RT 11, "
                 "5.3 e Anexo A, Nota B). Conferir a densidade usada (lição 37)." % "; ".join(contas[:8]))
    if re.search(r"popula[çc]", cia, re.I):
        n, sol = pessoas_planta(txt_depois), car.get("populacaoTotal")
        pop = [r for k, r in recortes if k == "populacao"]
        if n:
            L.append("   Rótulos \"n PESSOAS\" na planta nova: %s; campo 3 do SOL: %s. Inclui totais, placa de lotação e quadro de saída: a soma "
                     "dos compartimentos está na linha da lição 196." % (", ".join(map(str, n[:15])), sol))
        if pop:
            L.append("   Recortes dos rótulos de população (lição 37): %s. Se o recorte mostrar placa de lotação, a área do "
                     "compartimento não está nele: ler o rótulo da sala na prancha antes de refazer a conta." % "; ".join(pop))
    a, d = len(CIRC.findall(txt_antes or "")), len(CIRC.findall(txt_depois or ""))
    if a and not d and len((txt_depois or "").split()) >= 0.5 * len((txt_antes or "").split()):  # texto não virou desenho
        L.append("?? Os rótulos \"Circ.\" sumiram da planta (%d → 0): se as salas vizinhas cresceram em área parecida, a "
                 "circulação foi somada a elas e o pedido está cumprido (lição 38)." % a)
    # 23/12/2026 (lição 104): área de armazenamento de revenda não é central; a linha da central só sai se a CIA falar de central
    if re.search(r"\bGLP\b", cia) and (re.search(r"\bcentra(?:l|is)\b", cia, re.I) or not l69.area_glp(api)):
        glp = [r for k, r in recortes if k == "central_glp"]
        cap = sorted({" ".join(x.split()) for x in CAP_GLP.findall(txt_depois or "")})
        L.append("?? Central de GLP: %s; %s (lição 40)." % (
            "no texto da planta nova há " + ", ".join(cap[:6]) + " (pode ser de extintor ou de outro item)" if cap
            else "sem capacidade no texto da planta nova, o que não prova que falta (pode estar desenhada em linhas)",
            "olhar os recortes " + "; ".join(glp) if glp
            else "o símbolo não foi achado no desenho: sem ver a central, \"não dá para ver\", nunca REITERO"))
    if GRAFICO.search(" ".join(cia.split())):
        L.append("?? A CIA mandou retirar símbolo ou legenda: se sobrou só parte, não reiterar sozinho; dizer o que sobrou e "
                 "perguntar ao analista se aceita (lição 41).")
    return L + linhas_42_45(cia, txt_depois, api)


def trecho_compensatorias(api):
    """Texto do laudo a partir do título das compensatórias até a conclusão; None se não houver o título (lição 202)."""
    laudo = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (((api or {}).get("especSeguranca") or {}).get("laudo") or {}).get("txtClob") or "")).split())
    m = COMPENSA.search(laudo)
    fim = re.search(r"(?-i:CONCLUS[ÃA]O)|\bconclus[ãa]o\s*:", laudo[m.end():], re.I) if m else None
    return laudo[m.start():m.end() + fim.start() if fim else None].strip() if m else None


def compensatorias(api):
    """(no campo 4, fora do campo 4): medidas que o laudo cita na parte das compensatórias e onde conferir cada uma (lições 42 e 108)."""
    esp = (api or {}).get("especSeguranca") or {}
    nomes = [((m.get("tipo") or {}).get("nome") or "").lower() for m in esp.get("medidas") or []]
    tr, no4, fora = trecho_compensatorias(api), [], []
    for nome, padrao, chave, planta in PROMESSAS if tr else ():
        # 30/12/2026 (lição 203): "rede seca de hidrantes" é compensatória própria, não é a medida hidrantes
        if re.search(padrao, tr if chave == "rede seca" else re.sub(r"rede seca(?:\s+(?:de|para|do sistema de)\s+(?:hidrantes?|mangotinhos?))?", " ", tr, flags=re.I), re.I):
            (no4 if any(chave in t for t in nomes) else fora).append(nome + (" (campo 4 e planta)" if planta else " (só campo 4 e memorial)"))
    return no4, fora


def linhas_42_45(cia_txt, txt_depois, api):
    """Laudo com promessa, isolamento por norma antiga, distância vertical e isolamento contestado (lições 42 a 45).
    Entra pela linhas_37_41, que a pré-análise e o treino às cegas já chamam."""
    L, api = [], api or {}
    esp = api.get("especSeguranca") or {}
    medidas = [(((m.get("tipo") or {}).get("nome") or ""), ((m.get("norma") or {}).get("nome") or "")) for m in esp.get("medidas") or []]
    no4, fora = compensatorias(api)
    if no4 or fora:
        L.append("?? O laudo cita, na parte das medidas compensatórias: %s. Onde conferir está entre parênteses; detecção não se "
                 "cobra em planta, nem quando é compensatória de laudo deferido (RT 05 Parte 1.1, Anexo L; decisão do Átila, 29/12/2026). "
                 "Ver se o laudo foi deferido (lição 42)." % "; ".join(
                     (["no campo 4: " + ", ".join(no4)] if no4 else []) + (["NÃO achei no campo 4: " + ", ".join(fora)] if fora else [])))
    iso = [n for t, n in medidas if "isolamento" in t.lower()]
    if not iso:
        return L
    if any(NORMA_ANTIGA.search(n) for n in iso) or NORMA_ANTIGA.search(txt_depois or ""):
        reg = (api.get("caracteristica") or {}).get("regularizada")
        L.append("?? Isolamento de riscos com o Decreto 37.380/97 no campo 4 ou na planta; no SOL a edificação está como %s. %s (RT 05 "
                 "Parte 07, 5.5, c) (lição 43)." % (
                     "existente regularizada" if reg else "não regularizada" if reg is False else "\"sem informação de regularização\"",
                     "A norma antiga só vale se foi regularizada entre 28/04/1997 e 26/12/2013: conferir a data no comprovante" if reg
                     else "A dispensa da norma atual é só das regularizadas entre 28/04/1997 e 26/12/2013: confirmar a situação; "
                          "não regularizada segue a RT 04/2022"))
    corpo = (cia_txt or "").split("seguintes inconformidades")[-1]
    if re.search(r"isolamento|\bisolad[ao]s?\b", corpo, re.I):
        fach = sorted({" ".join(x.split()).upper() for x in re.findall(r"\bfachada[ \t]+(?:[A-H]\b|principal|frontal|fundos|lateral\w*"
                                                                      r"(?:[ \t]+(?:direita|esquerda))?)", txt_depois or "", re.I)})
        L.append("?? A CIA trata do isolamento de riscos. Fachadas com título no texto da planta nova: %s. Áreas isoladas uma sobre a "
                 "outra: antes de apontar distância vertical menor que 3,00 m, procurar aba, recuo ou projeção de 0,90 m em todas "
                 "as fachadas; faltando fachada, \"não dá para ver\" (RT 04, 5.3.7 e 5.3.8) (lição 44)." % (", ".join(fach) or "nenhuma"))
        L.append("?? Se o isolamento cair, as medidas passam a ser as da edificação inteira: avisar o analista de quais voltam "
                 "(lição 45).")
    return L


def docs_resumo(api):
    """ARTs e documentos/procurações dos envolvidos, sem nome de pessoa (lições 29 e 36). O mais recente de cada papel
    é o de maior id de arquivo (o SOL numera em ordem de inclusão)."""
    import documentos
    import licoes_139_193 as l139
    out, maior = [], {}
    quem = {i: rot for rot, i, _e, _t in l139.envolvidos(api)}  # 29/12/2026 (lição 182): dois proprietários, dois "mais recentes"
    for d in documentos.lista(api):
        papel = quem.get(d["id"], d["papel"])
        out.append({"papel": papel, "arquivo": d["nome"], "id": d["id"]})
        maior[papel] = max(maior.get(papel, 0), d["id"])
    for a in ((api or {}).get("especSeguranca") or {}).get("arts") or []:
        arq = a.get("arquivo") if isinstance(a, dict) else None
        if isinstance(arq, dict) and arq.get("id"):
            out.append({"papel": "ART", "arquivo": arq.get("nomeArquivo") or "", "id": int(arq["id"])})
            maior["ART"] = max(maior.get("ART", 0), int(arq["id"]))
    for d in out:
        d["mais_recente"] = d["id"] == maior.get(d["papel"])
    return out


def secao(pasta, api, marcos_lista=None, cia_txt="", tem_anterior=False, anterior=None):
    """tem_anterior: a pasta tem o cadastro da análise anterior ("O que mudou no cadastro" já sai na pré-análise)."""
    import licoes_46_67 as l46
    import licoes_69_100 as l69
    import licoes_105_138 as l105
    import licoes_139_193 as l139
    import licoes_194_272 as l194
    L = ["== Conferências da reanálise (lições aprovadas de 20 a 30/12/2026: licoes_reanalise.py e licoes_46_67.py a licoes_194_272.py) =="]
    meio = entre_analises(marcos_lista)
    if meio:
        L.append("!! Entre a última CIA e esta análise: %s. Item que sumiu pode ter saído por isso, e não por correção "
                 "na planta (lição 1)." % "; ".join(meio))
    atuais, antes = _plantas(pasta)
    if atuais:
        txt = "\n".join(texto_pdf(f) for f in atuais)
        des = sorted({m.group(0).lower() for m in DESATIVADA.finditer(txt)})
        if des:
            L.append("!! A planta tem área marcada \"%s\": área desativada continua sendo da edificação; conferir as "
                     "medidas dela (lição 8)." % ", ".join(des))
        soma, total, n = populacao_planta(l69.texto_da_populacao(atuais))
        pop_sol = ((api or {}).get("caracteristica") or {}).get("populacaoTotal")
        import populacao_rotulos  # 30/12/2026 (lição 196): soma só os compartimentos
        pr = populacao_rotulos.conta([f for f in atuais if "corte" not in os.path.basename(f).lower()], pop_sol)
        if pr["n"]:
            soma, total, n = pr["soma"], pr["total"], pr["n"]
        if n:
            linha = "Rótulos de população na planta: %d, somando %d%s; campo 3 do SOL: %s." % (
                n, soma, (" (a planta declara total %d)" % total) if total is not None else "", pop_sol)
            import licoes_46_67 as l46
            marca, frase = ("  ", " Fecha com o campo 3: %s (lição 196)." % pr["bate"]) if pr["bate"] else l46.compara_populacao(soma, pop_sol, l46.limites_do_laudo(api)[0]) if total is None or total != pop_sol else ("  ", "")
            frase += " Leitura: %s." % pr["frase"] if pr["n"] and not pr["bate"] else ""
            L.append(marca + " " + linha + frase)
            if meio and any("inviabilidade" in x.lower() for x in meio):
                L.append("?? Há laudo no meio: se ele limitou a população, a planta deve mostrar a população de cada "
                         "compartimento (RT de Implantação, 6.3.6.1.2.4, Nota 02). Distribuir o total limitado entre os "
                         "compartimentos é critério do analista, não regra (aviso).")
        elif not pessoas_planta(txt):
            L.append("?? Não achei rótulos \"POPULAÇÃO = n\" na planta: a população de cada compartimento é exigida na "
                     "camada de saída de emergência (RT de Implantação, 6.3.6.1.2.4, Nota 02). Conferir na planta.")
        if antes:
            a, d = medidas_lxa("\n".join(texto_pdf(f) for f in antes)), medidas_lxa(txt)
            sai, entra = sorted(a - d), sorted(d - a)
            if sai or entra:
                L.append("   Medidas LxA (portas, vãos) que mudaram no texto da planta: saíram %s; entraram %s. Medida nova "
                         "no lugar da notificada confirma a correção (lição 6)." % (", ".join(sai[:12]) or "—",
                                                                                 ", ".join(entra[:12]) or "—"))
    else:
        L.append("   Plantas desta análise não estão na pasta: as conferências de texto da planta (população, "
                 "\"desativada\", medidas de porta) ficam para quando elas chegarem.")
    if atuais:
        if ABERTA.search(txt):
            L.append("?? A planta tem porta \"mantida aberta\" / Anexo D: só vale se for saída em comunicação direta com o "
                     "exterior térreo (ou acesso de ocupação autônoma em mista) e fora de F-5, F-6, F-11, F-12, L e M-2 "
                     "(RT 11, 5.5.4.9 e nota). Porta interna: exigência (lição 22).")
        divs = {((o.get("cnae") or {}).get("divisao") or "") for o in ((api or {}).get("caracteristica") or {}).get("ocupacoes") or []}
        if ("F-8" in divs or re.search(r"\bF-8\b", txt)) and re.search(r"copa|refeit", (cia_txt or "") + txt, re.I):
            L.append("?? Copa/refeitório em F-8: a população pode sair dos assentos fixos desenhados (RT 11, Anexo A, "
                     "Nota N: \"será admitido o layout dos assentos fixos\"); contar os assentos na planta (lição 23).")
        ex = l69.exigencias(cia_txt)
        amb = ambientes_citados(ex) + (list(l69.TERMOS_FOTO) if l69.FOTO.search(ex) else [])
        if amb:
            feitos, sem = recortes_ambientes(atuais, amb, os.path.join(pasta, "recortes-licoes"))
            if feitos:
                L.append("   Recortes dos ambientes citados na CIA (lição 21): %s." % "; ".join(
                    "%s → %s" % (n, os.path.relpath(a, pasta)) for n, a in feitos))
            if sem:
                L.append("?? Ambiente citado na CIA sem rótulo no texto da planta nova: %s. Procurar no desenho (lição 21)."
                         % ", ".join(sem))
    car = (api or {}).get("caracteristica") or {}
    if atuais:
        if re.search(r"extint", cia_txt or "", re.I):
            fr = extintores_fracos(txt)
            if fr:
                L.append("?? Extintores na planta com capacidade abaixo de 10-B: %s. Abaixo do risco baixo da Tabela 2 não "
                         "contam para ela (RT 14, 5.4.3.2); unidade extintora pelo 5.4.1.1. Aviso: conferir agente e classe "
                         "de risco (lição 24)." % ", ".join(fr))
        aq = area_quadro(txt)
        ac, ap = car.get("areaConstruida"), car.get("areaProtegida")
        if aq and ac and abs(aq - float(ac)) > 0.5:
            L.append("?? Quadro de áreas da planta nova: %.2f m²; SOL: construída %.2f m², protegida %s m² (diferença %.2f m²). "
                     "Decidir: aceito, notifico ou outro motivo (lição 26)." % (aq, float(ac), ap, aq - float(ac)))
        med = [((m.get("tipo") or {}).get("nome") or "") for m in ((api or {}).get("especSeguranca") or {}).get("medidas") or []]
        if any("viatura" in m.lower() for m in med):
            impl = [f for f in atuais if re.search(r"implanta|situa", os.path.basename(f), re.I)] or atuais
            feitos, _ = recortes_ambientes(impl, ["viaturas", "viatura", "acesso"], os.path.join(pasta, "recortes-licoes"), maximo=3)
            L.append("?? Campo 4 tem Acesso de Viaturas: o quadro não prova a via. Conferir a largura livre do arruamento "
                     "interno, mínimo 6 m (RT 10/2024, 5.1.2, a), e o portão ou pórtico, se houver, mínimo 4 m por 4,5 m de altura "
                     "(5.1.3); sem cota legível, \"largura do arruamento interno não conferida\". Fora da CIA anterior é aviso (lição 31)%s." % (
                         (": " + ", ".join(os.path.relpath(a, pasta) for _, a in feitos)) if feitos else ""))
        if antes:
            ta = "\n".join(texto_pdf(f) for f in antes)
            b = [x for x in busca_termos(termos_dos_itens(cia_txt), ta, txt) if x[1] or x[2]]
            if b:
                L.append("   Termos dos itens da CIA no texto inteiro das pranchas (antes → depois): %s (lição 32)."
                         % "; ".join("%s %d→%d" % x for x in b))
            if re.search(r"\bescala\b", cia_txt or "", re.I):
                try:
                    import palpite_local as pl
                    wa, wd = pl.palavras(antes[0])[0], pl.palavras(atuais[0])[0]
                    r = razao_escala(wa.get(min(wa)) or [], wd.get(min(wd)) or []) if wa and wd else None
                except Exception:  # noqa: BLE001
                    r = None
                if r:
                    L.append("?? Item de escala: distância entre os mesmos rótulos mudou na razão %.2f (depois/antes); perto "
                             "de 0,5 indica 1:50 → 1:100. Indício, não prova: confirmar por cota (lição 33)." % r)
    if atuais:
        try:
            rec = recortes_licoes_37_40(atuais, cia_txt, os.path.join(pasta, "recortes-licoes"))
            L += linhas_37_41(cia_txt, "\n".join(texto_pdf(f) for f in antes), txt, api,
                              [(n, os.path.relpath(a, pasta)) for n, a in rec])
        except Exception as e:  # noqa: BLE001
            L.append("?? As conferências das lições 37 a 45 falharam (%s): seguir o roteiro." % e)
    try:
        L += l46.linhas_texto(cia_txt, txt if atuais else "", api, tem_anterior, (pr["soma"] or None) if atuais else None) + l46.linhas_arquivos(api)
    except Exception as e:  # noqa: BLE001
        L.append("?? As conferências de texto das lições 46 a 67 falharam (%s): seguir o roteiro." % e)
    if atuais:
        try:
            velhos = {_id_prancha(f) for f in antes} - {None}
            L += l46.linhas_pranchas(cia_txt, atuais, os.path.join(pasta, "recortes-licoes"),
                                     [f for f in atuais if _id_prancha(f) not in velhos and _nova(f, api, marcos_lista)],
                                     lambda a: os.path.relpath(a, pasta), l46.imagens_novas(pasta))
        except Exception as e:  # noqa: BLE001
            L.append("?? As conferências de prancha das lições 46 a 67 falharam (%s): seguir o roteiro." % e)
    try:  # 23/12/2026: lições 69 a 100
        import despachos
        # prancha que o RT não trocou não vem repetida como "anterior": é a mesma nos dois lados
        mantidas = [f for f in atuais if not _nova(f, api, marcos_lista)]
        L += l69.linhas(cia_txt, antes + mantidas, atuais, api, anterior, os.path.join(pasta, "recortes-licoes"), lambda a: os.path.relpath(a, pasta),
                        meio, despachos.eventos(pasta), _data_da_cia(marcos_lista), _id_da_cia(pasta), pasta)
    except Exception as e:  # noqa: BLE001
        L.append("?? As conferências das lições 69 a 100 falharam (%s): seguir o roteiro." % e)
    docs = []
    try:
        docs = docs_resumo(api)
    except Exception:  # noqa: BLE001
        pass
    if docs:
        L.append("   ARTs e documentos dos envolvidos (o mais recente de cada papel vale; lição 29): %s." % "; ".join(
            "%s %s%s" % (d["papel"], d["arquivo"] or d["id"], " (mais recente)" if d["mais_recente"] else " (anterior)")
            for d in docs))
    for d in itens_desenho(cia_txt):
        L.append("?? Item de desenho: \"%s...\". Sem mudança de texto não prova nada: \"não dá para ver\" + recorte "
                 "(lição 20)." % d)
    if re.search(r"escada", cia_txt or "", re.I):
        L.append("?? A CIA anterior trata de escada: se a largura passou de 2,20 m, conferir o corrimão intermediário "
                 "(RT 11, 5.8.4.1, a e b) (lição 4).")
    for r in ressalvas(cia_txt):
        L.append("?? Item da CIA anterior com ressalva de dispensa: \"%s...\". Dado sem mudança = dispensado pela própria "
                 "CIA, não REITERO; o resto é aviso (lição 18)." % r)
    L += ["", "Roteiro da reanálise:"] + ["  - " + r for r in ROTEIRO + l46.ROTEIRO + l69.ROTEIRO + l105.ROTEIRO + l139.ROTEIRO + l194.ROTEIRO]
    return "\n".join(L) + "\n\n"
