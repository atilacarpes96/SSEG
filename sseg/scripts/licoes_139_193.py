#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_139_193.py — lições 139 a 193, aprovadas pelo Átila em 29/12/2026 (54 das rodadas às cegas de 29/12 e 2 do que o Sgt Brito apontou no
A00045860AA001; duas eram a mesma e viraram a 155). Entram pela licoes_69_100.linhas, que a pré-análise e o treino às cegas já chamam.

Pedido do Átila ao aprovar: muitas são específicas do caso e não se enquadram igual em todo projeto. Por isso cada uma traz em LICOES quando
vale, o caso de origem e quando NÃO vale, e o contexto só sai na análise em que a situação dela aparece (contextos). Dois tipos:
  - "modo": como conferir (ler, recortar, comparar). Vale em qualquer processo com aquela situação; não decide nada.
  - "caso": veio do mérito de um processo. É só aviso ou pergunta, nunca regra geral nem exigência automática.

Conferido no PDF antes de entrar, com o que mudou em relação ao texto da lição:
  - 161: RT 05 Parte 07, 6.2.1 e 6.2.1.2.1: área e atividade só se comprovam na existente REGULARIZADA (6.2.2: na não regularizada, só a existência).
  - 167: RT 11, 5.5.4.9: exige o termo de responsabilidade do Anexo "D"; NÃO diz que "Anexo D" tem de estar escrito junto da porta. Só pergunta.
  - 168: RT 05 Parte 1.1, Tabelas L.1 e L.2: extintores, alarme, hidrantes, saídas e sinalização de orientação e salvamento se analisam em planta;
    detecção, iluminação de emergência, brigada e a sinalização restante, só pelos dados do memorial.
  - 174: RT 11, 5.5.2.1 e Tabela 3 do Anexo B: o limite depende das notas; o robô mostra a tabela e não calcula.
  - 175: RT 02, 4.30, define "área do maior pavimento, excluindo o da descarga". Não fala em pavimento de maior população: aviso.
  - 177: RT 11, 5.4.3.1, 5.5.1.1, b, e 5.5.1.2. 178: RT 12, 5.4.2.3.1: trata da instalação da placa, não do desenho em planta.
  - 179: RT 01/2024, 5.1.2: com empate no grau de risco, quem fecha a determinante é o analista.
  - 180: RT 02, 4.134, é definição (residencial unifamiliar); não fundamenta retirar rótulo sozinha.
  - 192: RT 11, 5.7.1.3, 5.7.1.3.1 e 5.7.8.1 (a EP segue 5.7.1 a 5.7.4); a escada comum (NE) é dispensada pelo 5.7.7.1.
  - 193: RT 11, Tabela 3, Nota F: 140 m só em área técnica de equipamento, sem permanência humana e de acesso restrito.
"""
import functools
import html
import os
import re
import subprocess

import licoes_105_138 as l105

NORMA_PDF = "RT 11, Anexo B, Tabela 3"
# número: (tipo, gatilho na CIA ou None, o que fazer, vale quando, caso de origem, não vale quando)
LICOES = {
    139: ("modo", None, "ler citação com vários itens (\"itens 6.1 e 6.2\") e dizer qual ficou sem texto", "a CIA cita mais de um item da mesma norma",
          "A00050259AA001: os itens da central de alarme não vieram", "item sem texto na base não é item inexistente: conferir no PDF"),
    140: ("modo", None, "só juntar pedidos que tratem da mesma medida ou do mesmo elemento", "dois itens da CIA têm palavras parecidas",
          "A00050259AA001: extintor nº 06 e detecção só tinham em comum o laudo", "os dois falam da mesma medida: aí a decisão é uma só (lição 46)"),
    141: ("modo", None, "pôr a área da ART/RRT ao lado das áreas do SOL", "a CIA questiona a área da ART ou RRT", "A00013811AA002: a área da RRT nova não foi lida",
          "a ART é só de uma parte da obra: área menor pode estar certa"),
    142: ("caso", None, "comparar a cota nova com o desenho e perguntar qual vale", "isolamento por afastamento e a cota mudou com o desenho igual",
          "A00013811AA002: 6,20 virou 5,20 m; houve CA sem motivo registrado", "o desenho também mudou, ou não há escala confiável; não é precedente nem REITERO"),
    143: ("caso", r"5\.3\.6|\brecu(?:o|ad)", "perguntar \"aceita a porta recuada como paramento externo da fachada?\" e registrar o motivo",
          "a CIA recusou o recuo da alínea \"b\" (RT 04, 5.3.6) e o RT recuou só a porta", "A00049543AA001: CA com a porta a 1,00 m, parede e laje mantidas",
          "o recuo pedido é outro (terreno, calçada, pérgola); esse CA não serve de precedente"),
    144: ("modo", None, "trazer a assinatura de cada documento antes de decidir", "a CIA pede assinatura digital válida", "A00005945AA001: só pedia assinatura, e a planta não decide",
          "o robô só lê se há certificado e se o arquivo está íntegro; a validação oficial (validar.iti.gov.br) é do analista"),
    145: ("modo", None, "dizer se o documento é o mesmo arquivo ou um novo", "a CIA pede troca de documento", "A00005945AA001: documento sem data na lista",
          "arquivo novo prova o reenvio, não que o defeito foi corrigido"),
    146: ("modo", None, "olhar o caminho inteiro da distância, não só a cota", "entrou cota de distância a percorrer", "A00008048AA003: o recorte cortou a origem do caminho",
          "a cota já existia e o pedido era outro"),
    147: ("modo", None, "recortar primeiro os ambientes e rótulos citados na CIA", "a CIA cita ambiente pelo nome ou entre aspas", "A00008048AA003: quatro recortes caíram na legenda",
          "o ambiente não tem rótulo no texto: procurar no desenho"),
    148: ("modo", None, "dizer se o equipamento está no mesmo lugar, mudou ou é novo", "a CIA trata de extintor, acionador ou hidrante com rótulo próprio",
          "A00008048AA003: só entrou a cota; o acionador não saiu do lugar", "o rótulo foi renumerado: a posição não compara; mesma posição não prova descumprimento"),
    149: ("modo", None, "abrir cada documento e dizer tipo, páginas e se tem texto", "a CIA fala em arquivo corrompido, ilegível ou desconfigurado",
          "A00045467AA001: o defeito seguinte era a formatação, só visível no arquivo aberto", "abrir não prova que está legível: a página é conferida pelo analista"),
    150: ("modo", None, "perguntar primeiro a situação do STE", "a CIA condiciona a análise ao STE", "A00045467AA001: a ficha não traz o STE",
          "a CIA não cita STE; nada entre as análises não prova que ele foi concluído"),
    151: ("modo", None, "ver se o caminho parte do ponto mais distante do compartimento", "item de distância até o extintor", "A00004406AC001: o recorte só mostrava o fim do caminho",
          "a distância vem de outra medida (alarme, hidrante, saída), com regra própria"),
    152: ("modo", None, "ler também o item de norma que o RT trocou na nota", "nota da planta passou a citar outro item", "A00004406AC001: B.5.4.1.14 virou B.5.4.1.2",
          "só o número da norma foi corrigido, sem mudar a solução"),
    153: ("modo", None, "comparar permissões, assinatura e tipo de desenho do PDF, antes e depois", "a CIA reclama que o PDF não deixa medir",
          "A00004406AC001: os selos de assinatura sumiram na planta nova", "não prova que a medição funciona: testar no leitor; nunca vira exigência"),
    154: ("modo", None, "dizer em que camada cada cota está escrita, inclusive na BASE", "a CIA pede largura ou cota em camada", "A00011094AA002: cotas vistas, sem saber a camada",
          "a cota é desenho, sem texto"),
    155: ("modo", None, "comparar as camadas de antes e de depois, com o texto que entrou e saiu", "a CIA fala em camada",
          "A00011094AA002 (camadas criadas ou já existiam?) e A00047872AA002 (reserva técnica na camada de hidrantes)", "a prancha é nova, sem anterior"),
    156: ("modo", None, "ver só a camada da medida em cada pavimento antes de propor REITERO", "a CIA pede distância na camada", "A00011094AA002: a falta foi concluída só pelo texto",
          "o PDF não tem camadas"),
    157: ("modo", None, "conferir pelo texto se corte e fachadas estão no mesmo arquivo", "a CIA pede corte e fachadas juntos", "A00051712AA001: os títulos estavam no arquivo novo",
          "título que virou desenho não aparece; \"corte de energia\" é placa"),
    158: ("modo", None, "olhar a escada também nos cortes e fachadas", "a CIA trata de escada, guarda ou corrimão", "A00051712AA001: a guarda só aparecia no corte e na fachada",
          "o pedido é só de largura em planta"),
    159: ("modo", None, "listar extintor, cota e ambiente; sem cota é pergunta", "a CIA pede a distância de cada extintor", "A00051712AA001: o nº 04 e o J-2 ficaram sem cota",
          "extintor de risco específico, com regra própria; cota pode estar só desenhada: nunca REITERO automático"),
    160: ("modo", None, "avisar quando o selo diverge entre pranchas ou do SOL", "grau de risco ou área do selo não bate", "A00051712AA001: o corte dizia Médio; a planta e o SOL, Alto",
          "a prancha é de um bloco só, com área própria; é aviso, não exigência"),
    161: ("modo", None, "ler área, páginas e tipo do comprovante", "existente REGULARIZADA (RT 05 Parte 07, 6.2.1.2.1)", "A00024749AA002: o comprovante foi o único motivo da CIA",
          "existente NÃO regularizada: basta provar a existência (6.2.2), sem área nem atividade"),
    162: ("modo", None, "avisar se o comprovante foi trocado", "há ficha da análise anterior", "A00024749AA002: a troca só foi vista pelo analista",
          "sem ficha anterior não há base; número menor que o da CIA sugere envio antigo, não prova"),
    163: ("modo", None, "procurar a compensatória no texto inteiro das pranchas", "o laudo ou a CIA pede fita refletiva, extintor adicional ou semelhante",
          "A00024749AA002: \"fitas reflexíveis 95 cm\" estava na planta e não chegou à análise", "compensatória que se confere só na vistoria"),
    164: ("modo", None, "recortar cada nota do Anexo D com o portão vizinho", "a planta tem nota do Anexo D", "A00024749AA002: os recortes caíram na legenda", "a nota é só da legenda ou das notas gerais"),
    165: ("caso", None, "listar antes todos os extintores do mesmo risco", "um extintor de risco específico foi reduzido ou retirado",
          "A00025781AA003: o nº 21 caiu para 20-B:C, mas gerador e trafo tinham outros de 40-B:C", "é o único extintor daquele risco"),
    166: ("modo", None, "avisar item \"Outros\" sem texto", "o PDF da CIA traz \"Outros\" em branco", "A00025781AA003: não dava para saber se era vazio ou texto perdido",
          "o texto está na página seguinte da CIA"),
    167: ("caso", None, "comparar as notas das portas de correr e perguntar", "uma porta cita só o 5.5.4.9 (ou nada) e outra da mesma planta traz o Anexo D",
          "A00025781AA003: a sem Anexo D foi notificada", "porta interna, ou ocupação F-5, F-6, F-11, F-12, L e M-2; a norma exige o termo, não a palavra na planta"),
    168: ("caso", None, "propor exigência, não só aviso, se o analista confirmar", "a medida tinha item na CIA e sumiu da planta nova", "A00029936AA003: a sinalização sumiu do térreo",
          "a medida saiu do campo 4, é das que só se conferem no memorial (Tabela L.2), ou o símbolo está em outra camada"),
    169: ("caso", None, "propor uma linha curta por medida e um texto geral na prancha", "duas ou mais medidas somem da mesma prancha",
          "A00029936AA003: camadas perdidas, análise prejudicada", "some uma medida só, ou o pavimento foi suprimido"),
    170: ("modo", None, "avisar o pavimento sem a camada que os outros têm", "pranchas baixas com camadas diferentes", "A00029936AA003: Térreo 2 só tinha hidrante e saída",
          "o pavimento não tem aquela medida, ou o símbolo está em outra camada: confirmar no recorte"),
    171: ("modo", None, "recortar onde o desenho mudou", "arquivo trocado com o mesmo texto", "A00029936AA003: Térreo 1 ficou sem recorte", "só mudou o carimbo"),
    172: ("modo", None, "listar cada \"Anexo D\" com a porta e a placa vizinhas; sem recorte, \"não dá para ver\"", "a CIA trata do Anexo D",
          "A00018362AA002: dado como cumprido, e a nota seguia em porta interna com S14", "a porta sai direto ao exterior térreo: aí a nota pode estar certa (RT 11, 5.5.4.9)"),
    173: ("modo", None, "mostrar todos os compartimentos com a conta", "a CIA questiona a população dos compartimentos", "A00018362AA002: 17 rótulos anunciados e 15 mostrados",
          "população por leito, dormitório, vaga ou assento: a conta por área não se aplica"),
    174: ("modo", None, "mostrar antes, depois e a Tabela 3 da RT 11", "a distância de saída mudou", "A00018362AA002: de 36,97 para 45,33 m sem a tabela na pasta",
          "o limite depende das notas (chuveiros, detecção, saída única): quem aplica é o analista"),
    175: ("caso", None, "comparar a área informada com o quadro de áreas da implantação", "edificação com mais de um pavimento",
          "A00029732AC001: informaram a soma dos dormitórios", "o maior pavimento é o de descarga (a RT 02, 4.30, o exclui); quadro por bloco, não por pavimento"),
    176: ("modo", None, "avisar antes da análise o item citado sem texto na base", "item da CIA não achado na conversão", "A00029732AC001: o 4.30 da RT 02 não veio",
          "o item existe no PDF: a falta é da conversão"),
    177: ("caso", None, "listar as larguras menores que não estão no laudo", "laudo deferido de saída estreita", "A00029732AC001: o laudo não citava todas as larguras (RT 11, 5.4.3.1)",
          "a medida é de porta ou vão fora da rota de saída; o laudo cobre a rota inteira"),
    178: ("caso", None, "ver se a lotação máxima está indicada em cada ambiente limitado", "o laudo reduz a população como compensatória", "A00029732AC001: a planta não mostrava o limite",
          "F-8 sem laudo que limite; a RT 12, 5.4.2.3.1, trata da instalação da placa: em planta, só aviso"),
    179: ("caso", None, "conferir a tabela escrita na implantação com a da ocupação determinante", "a ocupação determinante mudou", "A00029732AC001: a implantação seguia com a tabela antiga",
          "empate no grau de risco: a determinante é decisão do analista (RT 01/2024, 5.1.2)"),
    180: ("caso", None, "procurar em todas as pranchas o rótulo que a CIA mandou retirar", "a CIA mandou retirar ou trocar um texto", "A00029732AC001: saiu da planta e ficou no corte",
          "o termo só está na legenda, ou é de outro ambiente; em outra prancha é item novo, não REITERO"),
    181: ("modo", None, "ler a procuração e responder só sim ou não", "a CIA pede procuração, contrato social ou de locação", "A00050937AA001: a reanálise só tinha o número do arquivo",
          "arquivo em imagem: \"não lido\"; os poderes são conferidos pelo analista"),
    182: ("modo", None, "separar os documentos por envolvido", "há mais de um proprietário ou responsável", "A00050937AA001: duas procurações, uma de cada proprietário",
          "um envolvido só: vale o mais recente"),
    183: ("modo", None, "recortar também a legenda", "a resposta é por hachura e a legenda é nova", "A00048026AA002: a legenda resolvia a dúvida", "a legenda não mudou"),
    184: ("modo", None, "recortar cada escada e dizer se a cota é nova ou já existia", "a CIA pede larguras", "A00050347AA001: a cota da escada já estava nas duas plantas",
          "a largura pedida é de porta com medida própria"),
    185: ("modo", None, "não gastar recorte com legenda nem carimbo", "a mudança caiu no carimbo ou na legenda", "A00050347AA001: um recorte só com o carimbo", "a CIA pede correção do próprio carimbo ou da legenda"),
    186: ("modo", None, "não somar texto da legenda como população", "a legenda tem modelo de placa de lotação", "A00050347AA001: 197 em vez de 196", "o rótulo está dentro do desenho"),
    187: ("modo", None, "mostrar a área de resgate de cada pavimento, antes e depois", "a CIA cita área de resgate (RT 11, 5.7.1.3.1)", "A00050079AA001: o subsolo ficou sem recorte",
          "escada comum (NE), dispensada pelo 5.7.7.1"),
    188: ("modo", None, "ampliar o elemento e ler a cor no PDF", "a CIA pede cor em um elemento", "A00049251AA001: cumprida e ainda assim em dúvida", "a prancha é imagem: a cor não sai do PDF"),
    189: ("modo", None, "ligar o item à norma escrita antes ou depois dele", "a CIA cita IT ou a RT de Implantação", "A00047872AA002: sete itens sem norma identificada", "norma fora da base: dizer isso e pedir o PDF"),
    190: ("modo", None, "tratar \"reserva técnica\", \"reservatório\", \"RTI\" e \"total hidrante\" como o mesmo termo", "a CIA cita a reserva de incêndio",
          "A00047872AA002: o reservatório ficou sem recorte", "reservatório só de consumo"),
    191: ("modo", None, "recortar antes e depois o texto de risco que sumiu", "sumiu texto de combustível, gás ou óleo", "A00047872AA002: o rótulo do gerador mudou sem recorte",
          "o texto só mudou de lugar ou de redação"),
    192: ("caso", None, "perguntar se a escada do subsolo tem área de resgate", "subsolo com escada de emergência", "A00045860AA001 (Sgt Brito)", "escada comum (NE, 5.7.7.1), ou subsolo sem escada de emergência"),
    193: ("caso", None, "perguntar se a nota de 140 m ainda cabe", "a planta usa 140 m por área técnica e o pavimento tem população", "A00045860AA001 (Sgt Brito): 2º pavimento com 51 pessoas",
          "sala só de equipamento, sem permanência humana e de acesso restrito (Tabela 3, Nota F)"),
}
ROTEIRO = [
    "Lições 139 a 193: na lista \"Contexto das lições\" cada uma diz quando vale e quando não vale. Se a situação do processo não for a dela, desconsiderar. \"Aviso de caso\" nunca vira regra "
    "nem exigência automática: mostrar o fato e perguntar ao analista.",
]
NUM = re.compile(r"liç(?:ão|ões)\s+((?:\d{3}(?:,\s*|\s+e\s+)?)+)")
RISCO = re.compile(r"\bgerador(?:es)?\b|\btrafos?\b|\btransformador|subesta[çc]|caldeira|\bGLP\b|casa de m[áa]quinas", re.I)
COMBUST = re.compile(r"combust[íi]ve|inflam[áa]ve|\bdiesel\b|[óo]leo|g[áa]s natural|\bG\.?N\.?\b|\bGLP\b", re.I)
PORTA_DESLIZA = re.compile(r"\bde correr\b|\bde enrolar\b|\bgradil\b|pantogr[áa]fic|\bport[ãa]o\b", re.I)
RESERVA = re.compile(r"reserva t[ée]cnica|reservat[óo]rio|\bRTI\b|total hidrante", re.I)
COMPENSA = (("fita", r"\bfitas?\b"), ("reflexiv/refletiv", r"refle[xt]\w*v"), ("extintor adicional", r"extintor\w*\s+(?:adiciona|suplementa|extra)"),
            ("sinalização complementar", r"sinaliza\w+\s+(?:adiciona|complementa|extra)"))


def _l69():
    import licoes_69_100
    return licoes_69_100


def contextos(cia_txt, L):
    """As lições que apareceram nesta análise, com quando valem, o caso de origem e quando não valem."""
    ex = _l69().exigencias(cia_txt)
    saiu = {int(n) for x in L for m in NUM.finditer(x) for n in re.findall(r"\d{3}", m.group(1))}
    ns = [n for n, v in LICOES.items() if n in saiu or (v[1] and re.search(v[1], ex, re.I))]
    if not ns:
        return []
    return ["   Contexto das lições 139 a 193 que apareceram aqui (se a situação não for a do processo, desconsiderar):"] + [
        "%s lição %d, %s: %s. Vale quando: %s. Origem: %s. Não vale quando: %s." % (
            "??" if LICOES[n][1] and n not in saiu else "  ", n, "aviso de caso" if LICOES[n][0] == "caso" else "modo de conferir", *LICOES[n][2:]) for n in ns]


# ------------------------------------------------------------------ apoio

DESCRICAO = re.compile(r"placa (?:de|indicativa)|indicativa d|s[íi]mbolo:|pictograma|proibi[çc][ãa]o|central de alarme de inc|acionador manual do sistema|sinalizador sonoro", re.I)


def fora_do_desenho(pdf, pg, x, y):
    """O ponto está na legenda ou no carimbo? (lição 185)"""
    import palpite_local as pl
    ws, tam = pl.palavras(pdf)
    if _l69().na_legenda(ws.get(pg) or [], tam.get(pg) or (0, 0), x, y):
        return True
    # tabela de placas sem o título "legenda": quatro ou mais descrições de placa em volta do ponto
    if sum(1 for b in _l69().blocos(pdf) if b[0] == pg and abs((b[1] + b[3]) / 2 - x) < 260 and abs((b[2] + b[4]) / 2 - y) < 200 and DESCRICAO.search(b[5])) >= 4:
        return True
    s = l105._selo(pdf, pg)
    return bool(s and x >= s[1][0] and y >= s[1][1])


def _desenho(pdf, padrao, maximo=40):
    """Caixas de texto que casam, fora da legenda, do carimbo e das notas compridas."""
    return [b for b in _l69().blocos(pdf) if len(b[5].split()) <= maximo and padrao.search(b[5].replace(" | ", " ")) and
            not fora_do_desenho(pdf, b[0], (b[1] + b[3]) / 2, (b[2] + b[4]) / 2)]


def _dist(a, b):
    return max(0, a[1] - b[3], b[1] - a[3]) + max(0, a[2] - b[4], b[2] - a[4])


def _perto(b, outros, limite):
    r = sorted((_dist(b, o), o) for o in outros if o[0] == b[0] and o is not b)
    return r[0][1] if r and r[0][0] <= limite else None


def _acha(padrao, b):
    """O trecho do bloco que casa, com ou sem a quebra de linha no meio; "?" se não casar (lição 194: não derruba a conferência)."""
    m = padrao.search(b[5]) or padrao.search(b[5].replace(" | ", " "))
    return m.group(0) if m else "?"


def _t(b, n=60):
    return _l69()._curto(" ".join(b[5].replace("|", " ").split()), n)


def _laudo(api):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (((api or {}).get("especSeguranca") or {}).get("laudo") or {}).get("txtClob") or "")).split())


@functools.lru_cache(maxsize=32)
def mudou(a, d, pg=1):
    """(palavras que entraram, que saíram, deslocamento) da página; None se a anterior não encaixa na nova."""
    import palpite_local as pl
    wa, wd = pl.palavras(a)[0].get(pg) or [], pl.palavras(d)[0].get(pg) or []
    ent, sai, off = pl.mudancas(wa, wd)
    return (ent, sai, off) if pl.alinhou(ent, wd) else None


def _antes_depois(a, d, pg, caixa, destino, nome, dpi=130):
    m = mudou(a, d, pg) if a else None
    off = m[2] if m else None
    arqs = [l105._rec(a, pg, [caixa[0] - off[0], caixa[1] - off[1], caixa[2] - off[0], caixa[3] - off[1]], destino, nome + "_antes", dpi)] if off else []
    return arqs + [l105._rec(d, pg, caixa, destino, nome + "_depois", dpi)]


def _br(v):
    return ("%.2f" % v).replace(".", ",")


@functools.lru_cache(maxsize=64)
def pessoas_da_legenda(pdf):
    """Rótulos "n PESSOAS" que estão na legenda ou no carimbo (lição 186)."""
    import licoes_reanalise as lr
    try:
        return tuple(m.group(0) for b in _l69().blocos(pdf) for m in lr.PESSOAS.finditer(b[5].replace(" | ", " "))
                     if fora_do_desenho(pdf, b[0], (b[1] + b[3]) / 2, (b[2] + b[4]) / 2))
    except Exception:  # noqa: BLE001 — sem posição, conta tudo como antes
        return ()


# ------------------------------------------------------------------ norma citada (139, 152, 174, 176 e 189)

def itens_novos_nas_notas(antes, depois):
    """[(item, texto da nota)] dos itens de norma que só aparecem nas notas da planta nova (lição 152)."""
    l69 = _l69()
    velhos = {i for f in antes for b in l69.blocos(f) for i in l69.ITEM.findall(b[5])}
    out = {}
    for f in depois if antes else []:
        for b in l69.blocos(f):
            for i in l69.ITEM.findall(b[5]):
                if i not in velhos:
                    out.setdefault(i, b[5].replace(" | ", " "))
    return list(out.items())[:8]


def distancias_de_saida(antes, depois):
    a, d = _l69().percurso(antes)[1], _l69().percurso(depois)[1]
    return (a, d) if a and d and a != d else None


def citacoes_extras(cia_txt, antes, depois):
    """Itens a acrescentar ao normas-citadas.txt, no formato que a licoes_69_100.citacoes lê."""
    out = ""
    for i, t in itens_novos_nas_notas(antes, depois):
        n = _l69()._norma(t)
        if n and n[0]:
            m = re.search(r"(?:RT|IT|Resolu[çc][ãa]o)[^;|]{0,60}", t, re.I)
            out += "\n- Nota nova na planta, item %s da %s." % (i, m.group(0) if m else t[:80])
    if distancias_de_saida(antes, depois):
        out += "\n- Distância de saída que mudou, item 5.5.2.1 e Tabela 3 da RT CBMRS nº 11."
    return out


def linhas_norma(cia_txt, antes, depois):
    l69, L = _l69(), []
    if "seguintes inconformidades" not in " ".join((cia_txt or "").split()):
        return []
    sem, fora = [], []
    for md, _pdf, tipo, n in l69.citacoes(cia_txt):
        if tipo == "item" and not md:
            sem.append("%s (norma não identificada)" % n)
        elif tipo == "item" and not os.path.exists(os.path.join(l69.PASTA_NORMAS, "base", md + ".md")):
            fora.append("%s da %s" % (n, md))
        elif tipo == "item" and not l69.texto_do_item(md, n):
            sem.append("%s da %s" % (n, md))
    if sem:
        L.append("!! Item citado na CIA sem texto na base: %s. Conferir no PDF antes de decidir (lições 139 e 176)." % "; ".join(sem[:10]))
    if fora:
        L.append("!! Norma citada na CIA que não está na base: %s. Pedir o PDF (lição 189)." % "; ".join(fora[:10]))
    nv = itens_novos_nas_notas(antes, depois)
    if nv:
        L.append("   Item de norma que só aparece nas notas da planta nova: %s (lição 152)." % "; ".join("%s em \"%s\"" % (i, l69._curto(t, 70)) for i, t in nv[:5]))
    ds = distancias_de_saida(antes, depois)
    if ds:
        L.append("?? Distância de saída mudou: %s m → %s m. O limite está na Tabela 3 da RT 11 e depende das notas dela: quem aplica é o analista (lição 174)." % tuple(
            "/".join(_br(x) for x in sorted(s)) for s in ds))
    return L


# ------------------------------------------------------------------ documentos (141, 144, 145, 149, 150, 153, 161, 162, 166, 181 e 182)

PEDE_DOC = re.compile(r"assinatura|corrompid|ileg[íi]ve|desconfigurad|procura[çc][ãa]o|contrato (?:social|de loca)", re.I)


def baixar(pasta, api, buscar, cia_txt, maximo=8):
    """Documentos dos envolvidos, só quando a CIA pede. buscar(id) -> bytes."""
    import documentos
    n = 0
    if PEDE_DOC.search(_l69().exigencias(cia_txt)):
        for d in sorted(documentos.lista(api), key=lambda d: -d["id"])[:maximo]:
            if not _l69()._doc_local(pasta, d["id"]):
                os.makedirs(os.path.join(pasta, "documentos"), exist_ok=True)
                dados = buscar(d["id"])
                with open(os.path.join(pasta, "documentos", "%d-envolvido.pdf" % d["id"]), "wb") as fh:
                    fh.write(dados)
                n += 1
    return n


def envolvidos(api):
    """[(rótulo sem nome, {"id"}, dados do envolvido, chave)]: "Proprietário 1", "RT 2"… (lição 182)."""
    out, vistos = [], set()
    for chave, papel in (("rts", "RT"), ("rus", "Responsável pelo uso"), ("proprietarios", "Proprietário")):
        es = ((api or {}).get("envolvidos") or {}).get(chave) or []
        for i, e in enumerate(es):
            p = e.get("procurador") or {}
            for onde, tipo in ((e, "documento"), (p, "procuração")):
                for a in [onde.get("arquivo")] + list(onde.get("arquivos") or []):
                    if isinstance(a, dict) and a.get("id") and a["id"] not in vistos:
                        vistos.add(a["id"])
                        out.append(("%s%s, %s" % (papel, " %d" % (i + 1) if len(es) > 1 else "", tipo), int(a["id"]), e, tipo))
    return out


def _tipo_arquivo(arq):
    with open(arq, "rb") as fh:
        c = fh.read(1024)
    return "PDF" if c.lstrip().startswith(b"%PDF") else "Word" if c[:2] == b"PK" or c[:4] == b"\xd0\xcf\x11\xe0" else "imagem" if c[:3] == b"\xff\xd8\xff" or c[:4] == b"\x89PNG" else "outro"


def procuracao(txt, env):
    """Respostas sim/não da procuração, sem nenhum nome na saída (lição 181)."""
    sa = lambda s: " ".join(_l69()._sa(s or "").split())  # noqa: E731
    t = sa(txt)
    tem = lambda nome: "sim" if sa(nome) and sa(nome) in t else "não" if sa(nome) else "sem nome no cadastro"  # noqa: E731
    sim = lambda p: "sim" if re.search(p, t) else "não"  # noqa: E731
    return {"é procuração": sim(r"procuracao|outorgante|outorgad"), "cita o proprietário ou responsável do cadastro": tem(env.get("nome") or env.get("razaoSocial")),
            "cita o procurador do cadastro": tem((env.get("procurador") or {}).get("nome")), "outorgante com CNPJ": sim(r"\d{2}\.\d{3}\.\d{3}/\d{4}"),
            "fala em poderes": sim(r"poderes"), "contrato de locação": sim(r"locador|locatari")}


def linhas_documentos(cia_txt, api, anterior, pasta, eventos=()):
    import documentos
    import licoes_reanalise as lr
    l69, L = _l69(), []
    ex = l69.exigencias(cia_txt)
    if re.search(r"\bSTE\b", ex):
        ste = [e for e in eventos or [] if re.search(r"\bSTE\b", str(e.get("tipo", "")) + str(e.get("texto", "")))]
        L.append("!! A CIA cita STE. %s. Primeira pergunta ao analista: o STE já foi concluído? (lição 150)." % (
            "; ".join("%s %s" % ((e.get("data") or "?")[:10], e.get("resultado") or "sem resultado") for e in ste) or "Situação do STE não encontrada"))
    brancos = outros_em_branco(cia_txt)
    if brancos:
        L.append("?? Item \"Outros\" sem texto no PDF da CIA: %s. Conferir no SOL se está em branco lá também e perguntar ao analista o que era pedido; vazio confirmado não é pendência e não impede a conclusão (lições 166 e 201)." % "; ".join(brancos))
    if re.search(r"\b(?:ART|RRT)\b[^\n]{0,250}(?:[áa]rea|m²)|(?:[áa]rea|m²)[^\n]{0,250}\b(?:ART|RRT)\b", " ".join(ex.split())):
        i = next((i for n, i, _d in l69.documentos_citados(cia_txt, api) if n == "ART/RRT"), None)
        arq = l69._doc_local(pasta, i) if i else None
        areas = areas_da_art(lr.texto_pdf(arq)) if arq else []
        car = (api or {}).get("caracteristica") or {}
        L.append("?? Área da ART/RRT %s; SOL: construída %s m², protegida %s m² (lição 141)." % (
            "%d: %s" % (i, ", ".join(areas)) if areas else "não lida no texto%s: conferir no arquivo, ou na leitura por OCR se houver (lição 221)" % (" (arquivo %d)" % i if i else ""), car.get("areaConstruida"), car.get("areaProtegida")))
    if PEDE_DOC.search(ex):
        velhos = {x[1] for x in envolvidos(anterior)} if anterior else None
        for rot, i, env, tipo in envolvidos(api)[:10]:
            arq, p = l69._doc_local(pasta, i), []
            p.append("sem ficha anterior para comparar" if velhos is None else "mesmo arquivo da análise anterior" if i in velhos else "arquivo novo")
            if arq:
                tp = _tipo_arquivo(arq)
                if tp != "PDF":
                    p.append("tipo: %s" % tp)
                else:
                    a, txt = documentos.assinaturas(arq), lr.texto_pdf(arq)
                    p.append("PDF, %s" % ("%d pág." % a["paginas"] if a["paginas"] else "NÃO ABRE"))
                    p.append("com texto" if a["texto"] else "imagem ou texto ilegível: não lido")
                    if re.search(r"assinatura", ex, re.I):
                        p.append("certificado: %s" % (a.get("erro") or ("%d, %s" % (len(a["certificados"]), "íntegro" if all(c["integra"] for c in a["certificados"]) else "NÃO confere") if a["certificados"]
                                                                       else "nenhum%s" % (", só o carimbo impresso" if a["carimbo"] else ""))))
                    if tipo == "procuração" and a["texto"] and re.search(r"procura[çc]|contrato", ex, re.I):
                        p.append("; ".join("%s: %s" % kv for kv in procuracao(txt, env).items()))
            else:
                p.append("não baixado")
            L.append("   %s (arquivo %d): %s (lições 144, 145, 149, 181 e 182)." % (rot, i, "; ".join(p)))
        if re.search(r"assinatura", ex, re.I):
            L.append("?? Assinatura: o robô só vê se há certificado e se o arquivo está íntegro. A validação no validar.iti.gov.br é do analista; sem ela, o item é \"não dá para ver\" (lição 144).")
    return L


def areas_da_art(txt):
    t = " ".join((txt or "").split())
    v = re.findall(r"(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+,\d{1,2}|\d+\.\d{2})\s*(?:m²|m2\b|metros? quadrados?)", t, re.I)
    v += re.findall(r"(?:quantidade|[áa]rea)\W{0,4}(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+,\d{1,2}|\d+\.\d{2})", t, re.I)
    return [x + " m²" for x in dict.fromkeys(v)][:5]


def outros_em_branco(cia_txt):
    """Títulos dos itens \"1. Outros\" sem nenhum texto até o próximo título ou item (lição 166)."""
    out, ls = [], [x.strip() for x in (cia_txt or "").splitlines()]
    ls = [" ".join(x.split()) for x in ls if x and not re.match(r"CBMRS\s+\d{2}/\d{2}/\d{4}", x)]  # 30/12 (lição 201): "O   PPCI deverá" fecha a CIA
    for i, x in enumerate(ls):
        if re.fullmatch(r"\d+\.\s*Outros\W*", x):
            prox = ls[i + 1] if i + 1 < len(ls) else ""
            tit = next((y for y in reversed(ls[:i]) if len(y.split()) <= 7 and not re.match(r"[-\d]", y) and not y.endswith((".", ";", ","))), "?")
            if not prox.startswith("-") and (not prox or re.match(r"O PPCI dever", prox) or len(prox.split()) <= 7 or re.match(r"\d+\.\s|O PPCI dever", prox)) and not prox.endswith((".", ";", ",")):
                out.append(_l69()._curto(tit, 50))
    return out


def linhas_comprovante(api, anterior, pasta):
    import documentos
    import licoes_reanalise as lr
    car, L = (api or {}).get("caracteristica") or {}, []
    ids = l105.comprovantes(api)
    if not car.get("regularizada") or not ids:
        return []
    velhos = l105.comprovantes(anterior) if anterior else None
    L.append("%s Comprovante da edificação: %s (lição 162)." % ("  " if velhos and ids[0] in velhos else "??",
             "sem ficha anterior para comparar" if velhos is None else "o mesmo da análise anterior" if ids[0] in velhos else "TROCADO desde a análise anterior: reler"))
    arq = _l69()._doc_local(pasta, ids[0])
    if arq:
        txt, a = lr.texto_pdf(arq), documentos.assinaturas(arq)
        ns = [l105._num(x) for x in _l69().AREA.findall(txt)]
        num = str(((((api or {}).get("localizacao") or {}).get("enderecoLicenciamento") or {}).get("numero")) or "")
        m = re.search(r"(?:p[áa]g(?:ina)?\.?|folha|fl\.?)\s*\d+\s*(?:de|/)\s*(\d{1,2})\b", txt, re.I)
        prot = car.get("areaConstruida")
        L.append("?? Comprovante: %s pág.%s; número do endereço do SOL %s; maior área declarada: %s; construída no SOL: %s m². Área igual ou maior e atividade equivalente são condições da "
                 "regularizada (RT 05 Parte 07, 6.2.1.2.1); decidir é do analista (lição 161)." % (
                     a["paginas"] or "?", " de %s anunciadas" % m.group(1) if m else "", "aparece no texto" if num and re.search(r"\b%s\b" % re.escape(num), txt) else "não achado no texto",
                     _br(max(ns)) + " m²" if ns else "não lida", prot))
    return L


def ficha_pdf(f):
    """Permissões, assinatura e tipo de desenho de uma prancha (lição 153)."""
    import documentos
    import palpite_local as pl
    out = subprocess.run([pl._exe("pdfinfo"), f], capture_output=True, text=True, errors="replace", timeout=60).stdout
    m = re.search(r"Encrypted:\s*(.*)", out)
    try:
        import camadas as cm
        tr = sum(v["tracos"] for v in cm.ler_pdf(f)["por_camada"].values())
    except Exception:  # noqa: BLE001
        tr = None
    return "restrição: %s; certificados: %d; desenho: %s" % (m.group(1).strip() if m else "?", len(documentos.assinaturas(f)["certificados"]),
                                                             "não lido" if tr is None else "vetorial (%d traços)" % tr if tr > 200 else "imagem ou quase sem traço (%d)" % tr)


def linhas_medicao(cia_txt, prs):
    ex = " ".join(_l69().exigencias(cia_txt).split())
    if not re.search(r"(?:ferramenta|permit\w*|imposs[íi]v\w*|n[ãa]o (?:permite|possibilita)|habilit\w*|desbloque\w*)[^.;]{0,60}\b(?:medi[çr]\w*|medidas? (?:do|no|em) (?:pdf|arquivo))", ex, re.I):
        return []
    return ["?? A CIA reclama da medição no PDF. %s: antes, %s; agora, %s. Testar a medição no leitor; é só aviso (lição 153)." % (_l69()._base(d), ficha_pdf(a) if a else "sem par", ficha_pdf(d)) for d, a in prs[:4]]


# ------------------------------------------------------------------ distância, equipamento e cota (142, 146, 148, 151, 159, 165 e 184)

CAMINHO = re.compile(r"\bD\.?\s?M\.?\s?P\b|\bdist\b|dist[âa]ncia|percorr|caminh", re.I)
EXTINTOR = re.compile(r"\bextint|\bEXT[\s.-]*\d|\bPQS\b|\bCO2\b|\d-?A\s*:\s*\d+-?B|\bAP\b\s*\d", re.I)


def linhas_caminho(cia_txt, prs, destino, rel):
    l69, arqs, n = _l69(), [], 0
    if not re.search(r"dist[âa]ncia|percorr", l69.exigencias(cia_txt), re.I):
        return []
    for d, a in prs:
        if l105._tipo(d) != "planta" or not a:
            continue
        velhas = {l69._chave(b[5]) for b in l69.blocos(a)}
        for b in _desenho(d, CAMINHO, 14):
            if l105.METROS.search(b[5]) and l69._chave(b[5]) not in velhas:
                n += 1
                if len(arqs) < 5:
                    arqs.append(l105._rec(d, b[0], l105._em_volta(b, 560), destino, "caminho_%02d" % (len(arqs) + 1), 110))
    return ["?? %d cota(s) nova(s) de distância a percorrer. Recorte largo, para ver se o caminho parte do ponto mais distante%s. Se a origem ficar fora, abrir a planta (lições 146 e 151)." % (
        n, l105._ver(arqs, rel))] if n else []


def linhas_extintores(cia_txt, depois):
    ex = " ".join(_l69().exigencias(cia_txt).split())
    if not re.search(r"extintor[^.;]{0,160}(?:dist[âa]ncia|percorr)|(?:dist[âa]ncia|percorr)[^.;]{0,160}extintor", ex, re.I):
        return []
    L = []
    for f in l105._so(depois, "planta")[:6]:
        es = [b for b in _desenho(f, EXTINTOR, 12) if not CAMINHO.search(b[5]) and re.search(r"\d", b[5])]
        cotas = [b for b in _desenho(f, l105.METROS, 14) if CAMINHO.search(b[5]) or re.search(r"extint", b[5], re.I)]
        cotas = [b for b in cotas if re.search(r"extint", b[5], re.I)] or cotas  # "D. M. P. SAÍDA 40,0 m" não é do extintor
        amb = [b for b in _desenho(f, _l69().AREA, 25)]
        if not es:
            continue
        reg = [(b, b if l105.METROS.search(b[5]) else _perto(b, cotas, 220), _perto(b, amb, 400)) for b in es[:24]]
        sem = [_t(b, 30) for b, c, _a in reg if not c]
        L.append("%s Extintores em %s, pela proximidade do texto (extintor | cota | ambiente): %s.%s (lição 159)." % ("??" if sem else "  ", _l69()._base(f), "; ".join(
            "%s | %s | %s" % (_t(b, 30), _acha(l105.METROS, c) if c else "SEM COTA", _t(a, 25) if a else "?") for b, c, a in reg[:14]),
            " Sem cota escrita perto: %d. Pode estar só desenhada: é pergunta, não REITERO" % len(sem) if sem else ""))
    return L


ROTULO = re.compile(r"^(?:(?:AC|AM|ALM|BT|EXT|EX|HD)[-.]?\d{1,3}|[AEH][-.]?(?:0\d|\d{2,3}))$")  # A-2, H-1 e J-3 são divisões


def posicoes(a, d, pg=1):
    """{rótulo: "mesma posição"|"mudou de lugar"|"novo"|"saiu"} dos rótulos de equipamento que aparecem uma vez só (lição 148)."""
    import palpite_local as pl
    m = mudou(a, d, pg)
    if not m:
        return {}
    ox, oy = m[2]
    lado = []
    for f in (a, d):
        c = {}
        for w in pl.palavras(f)[0].get(pg) or []:
            t = w[5].strip(".,;:()").upper()
            if ROTULO.match(t) and not fora_do_desenho(f, pg, w[1], w[2]):
                c.setdefault(t, []).append((w[1], w[2]))
        lado.append({k: v[0] for k, v in c.items() if len(v) == 1})
    va, vd = lado
    out = {k: "novo" for k in vd if k not in va}
    out.update({k: "saiu" for k in va if k not in vd})
    out.update({k: "mesma posição" if abs(va[k][0] + ox - vd[k][0]) + abs(va[k][1] + oy - vd[k][1]) <= 20 else "mudou de lugar" for k in va if k in vd})
    return out


def linhas_posicao(cia_txt, prs):
    if not re.search(r"acionador|alarme|extintor|hidrante", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for d, a in prs:
        if not a or l105._tipo(d) != "planta":
            continue
        r = posicoes(a, d)
        if r:
            g = {}
            for k, v in sorted(r.items()):
                g.setdefault(v, []).append(k)
            L.append("   Rótulos de equipamento em %s: %s. Rótulo renumerado não compara (lição 148)." % (_l69()._base(d), "; ".join("%s: %s" % (k, ", ".join(v[:12])) for k, v in g.items())))
    return L


def linhas_afastamento(cia_txt, prs, destino, rel):
    ex, L = _l69().exigencias(cia_txt), []
    if not re.search(r"afastamento|isolamento", ex, re.I):
        return []
    for d, a in prs:
        m = mudou(a, d) if a else None
        if not m or l105._tipo(d) == "corte":
            continue
        num = lambda w: w[5].strip("mM ;").replace(".", ",")  # noqa: E731
        velhas = [w for w in m[1] if l105.COTA.match(num(w))]
        for w in [w for w in m[0] if l105.COTA.match(num(w)) and not fora_do_desenho(d, 1, w[1], w[2])]:
            v = next((x for x in velhas if abs(x[1] - w[1]) + abs(x[2] - w[2]) <= 25), None)
            if not v or num(v) == num(w) or len(L) >= 4 or min(l105._num(num(v)), l105._num(num(w))) < 1.5:  # abaixo disso é porta ou corredor
                continue
            cx = [w[1] - 170, w[2] - 170, w[3] + 170, w[4] + 170]
            igual = diferenca(a, d, 1, cx, (w[1] - 8, w[2] - 8, w[3] + 8, w[4] + 8))
            if igual is None or igual > 0.004:
                continue
            esc = l105.escala_real(d)
            med = medida_da_cota(d, w) if esc and esc[1] >= 5 else None
            med = med * esc[0] * .0254 / 72 if med else None
            L.append("?? Cota mudou de %s para %s com o desenho em volta igual, em %s. %s. Perguntar ao analista qual medida vale%s; não é exigência nem REITERO automático (lição 142)." % (
                num(v), num(w), _l69()._base(d), "Medida no desenho pela escala das outras cotas: cerca de %s m (indício)" % _br(med) if med else "Sem escala confiável para medir",
                l105._ver(_antes_depois(a, d, 1, cx, destino, "afastamento_%02d" % (len(L) + 1)), rel)))
    return L


def medida_da_cota(pdf, w):
    """Comprimento, em pontos, da linha de cota debaixo do texto; None se não achar."""
    import camadas as cm
    pag = cm.tem_pymupdf().open(pdf)[0]
    x, y, vert = (w[1] + w[3]) / 2, (w[2] + w[4]) / 2, (w[4] - w[2]) > (w[3] - w[1])
    melhor = None
    for g in pag.get_drawings():
        for it in g["items"]:
            if it[0] != "l":
                continue
            p, q = it[1] * pag.rotation_matrix, it[2] * pag.rotation_matrix
            (u0, v0), (u1, v1) = ((p.y, p.x), (q.y, q.x)) if vert else ((p.x, p.y), (q.x, q.y))
            comp, meio, perp = abs(u1 - u0), (u0 + u1) / 2, abs((v0 + v1) / 2 - (x if vert else y))
            if abs(v1 - v0) < 1 and comp > 12 and perp < 14:
                fora = abs(meio - (y if vert else x)) / comp
                if fora < 0.15 and (melhor is None or fora < melhor[0]):
                    melhor = (fora, comp)
    return melhor[1] if melhor else None


def _borda(p, q, x, y, w, h):
    """O ponto mudou só porque a mesma linha caiu um ponto ao lado? Procura o tom de um no vizinho do outro."""
    def tem(o, v):
        return any(abs(o.samples[j * o.stride + i] - v) <= 60 for j in range(max(0, y - 1), min(h, y + 2)) for i in range(max(0, x - 1), min(w, x + 2)))
    return tem(q, p.samples[y * p.stride + x]) and tem(p, q.samples[y * q.stride + x])


def diferenca(a, d, pg, caixa, fora=None, off=None):
    """Parte (0 a 1) dos pontos da caixa que mudaram entre as duas pranchas, sem contar o retângulo `fora`. None sem PyMuPDF."""
    import camadas as cm
    fitz, m = cm.tem_pymupdf(), mudou(a, d, pg)
    if not fitz or not m:
        return None
    pix = []
    for f, (ox, oy) in ((a, off or m[2]), (d, (0, 0))):
        pag = fitz.open(f)[pg - 1]
        c = fitz.Rect(max(0, caixa[0] - ox), max(0, caixa[1] - oy), min(pag.rect.width, caixa[2] - ox), min(pag.rect.height, caixa[3] - oy))
        pix.append(pag.get_pixmap(clip=c, colorspace=fitz.csGRAY, alpha=False))
    p, q = pix
    w, h = min(p.width, q.width), min(p.height, q.height)
    n = 0
    for y in range(h):
        lp, lq = p.samples[y * p.stride:y * p.stride + w], q.samples[y * q.stride:y * q.stride + w]
        if lp == lq:
            continue
        for x in range(w):
            if abs(lp[x] - lq[x]) > 60 and not _borda(p, q, x, y, w, h) and not (fora and fora[0] <= x + q.x <= fora[2] and fora[1] <= y + q.y <= fora[3]):
                n += 1
    return n / max(1, w * h)


def linhas_risco_extintor(antes, depois):
    def lista(fs):
        out = {}
        for f in fs:
            rs = _desenho(f, RISCO, 14)
            for b in _desenho(f, re.compile(r"\d+\s*-?\s*B\s*:?\s*C?\b"), 14):
                r = b if RISCO.search(b[5]) else _perto(b, rs, 60)
                c = re.search(r"(?:\d+\s*-?\s*A\s*:\s*)?(\d+)\s*-?\s*B", b[5])
                if r and c:
                    out.setdefault(_acha(RISCO, r).lower().rstrip("s"), []).append((int(c.group(1)), _t(b, 40)))
        return {k: sorted(v) for k, v in out.items()}
    a, d, L = lista(antes), lista(depois), []
    for k in a:
        va, vd = [x[0] for x in a[k]], [x[0] for x in d.get(k, [])]
        if sum(vd) < sum(va):
            L.append("?? Extintores junto de \"%s\": antes %s; agora %s. Ver os outros do mesmo risco antes de perguntar se atende (lição 165)." % (
                k, "; ".join(t for _n, t in a[k][:6]), "; ".join(t for _n, t in d.get(k, [])[:6]) or "nenhum"))
    return L


def linhas_larguras(cia_txt, prs, destino, rel):
    ex = " ".join(_l69().exigencias(cia_txt).split())
    if not re.search(r"largura", ex, re.I) or not re.search(r"escada|acesso|corredor|sa[íi]da|rampa|circula|\bportas?\b", ex, re.I):
        return []
    import camadas as cm
    L, arqs = [], []
    for d, a in prs:
        if l105._tipo(d) != "planta":
            continue
        for b in _desenho(d, re.compile(r"\bescada\b", re.I), 8)[:3]:
            if len(arqs) < 6:
                arqs.append(l105._rec(d, b[0], l105._em_volta(b, 200), destino, "largura_escada_%02d" % (len(arqs) + 1), 150))
        cot = lambda f: {x for k, v in cm.ler_pdf(f)["por_camada"].items() if cm.medida_da_camada(k)[0] == "saida" for x in cotas(v["texto"])}  # noqa: E731
        vd, va = cot(d), cot(a) if a else set()
        if vd:
            L.append("   Cotas na camada da saída, %s: %s (lição 184)." % (_l69()._base(d), "novas: %s; já existiam: %s" % (
                ", ".join(sorted(vd - va)[:15]) or "nenhuma nesta camada, ver a prancha inteira", ", ".join(sorted(vd & va)[:15]) or "nenhuma") if a else "%s; sem prancha anterior para dizer quais são novas" % ", ".join(sorted(vd)[:15])))
    if any(arqs):
        L.append("   Recorte de cada escada%s (lição 184)." % l105._ver(arqs, rel))
    return L


# ------------------------------------------------------------------ recortes pedidos pela CIA (147, 158, 163, 164, 172, 183, 187, 188, 190 e 191)

def alvos_da_cia(cia_txt):
    """[(como sai, [formas de procurar])] dos ambientes entre aspas, sanitários, rótulos de equipamento e reserva técnica (lições 147 e 190)."""
    ex = " ".join(_l69().exigencias(cia_txt).split())
    out = []
    for t in re.findall(r"[\"“']([^\"“”']{3,40})[\"”']", ex):
        t = t.strip(" .,;")
        if re.search(r"[A-Za-zÀ-ú]{3}", t) and len(t.split()) <= 5 and not re.search(r"^\d|medidas de seguran|elementos gr[áa]ficos|corre[çc][õo]es|caracter[íi]stica|sa[íi]das? de emerg|(?:alarme|extintores|detec[çc][ãa]o)(?: e \w+)? de inc|ilumina|sinaliza|hidrantes e|tabela|existente|plano de|validar|^[A-M]-\d{1,2}$|^(?:para|anexo|no campo|outros|sim|n[ãa]o)\b|\bRT\b|\bitem\b", t, re.I):
            out.append((t, [t] + ([t[:-1]] if t.lower().endswith("s") else [t + "s"])))
    if re.search(r"sanit[áa]rio|banheiro|\bWC\b", ex, re.I):
        out.append(("sanitários", ["sanitário", "sanit", "banheiro", "wc", "bwc", "sanitários"]))
    if RESERVA.search(ex):
        out.append(("reserva técnica", ["reserva técnica", "RTI", "total hidrante", "reservatório"]))
    out += [(t, [t]) for t in dict.fromkeys(re.findall(r"\b[A-Z]{1,3}-\d{1,3}\b", ex)) if not re.match(r"[A-M]-\d{1,2}$", t) or re.search(r"(?:acionador|extintor|hidrante|alarme)[^.;]{0,30}" + re.escape(t), ex, re.I)]
    return list({k: (k, v) for k, v in out}.values())[:8]


def linhas_alvos(cia_txt, depois, destino, rel):
    import palpite_local as pl
    feitos, sem = [], []
    for i, (nome, formas) in enumerate(alvos_da_cia(cia_txt)):
        achou = None
        for fo in formas:
            for f in depois:
                for pg, v in pl.palavras(f)[0].items():
                    achou = achou or next(((f, pg, x, y) for x, y in pl.ocorrencias(v, fo) if not fora_do_desenho(f, pg, x, y)), None)
            if achou:
                break
        arq = l105._rec(achou[0], achou[1], [achou[2] - 260, achou[3] - 260, achou[2] + 260, achou[3] + 260], destino, "alvo_%02d" % (i + 1), 130) if achou else None
        (feitos if arq else sem).append((nome, arq))
    if not feitos and not sem:
        return []
    return ["%s Ambientes e rótulos citados na CIA, fora da legenda: %s%s (lições 147 e 190)." % ("??" if sem else "  ", "; ".join("%s → %s" % (n, rel(a)) for n, a in feitos) or "nenhum recorte",
            ". Sem rótulo no desenho, procurar na planta: " + ", ".join(n for n, _a in sem) if sem else "")]


def linhas_vistas(cia_txt, prs, destino, rel):
    """Corte e fachadas no mesmo arquivo (157) e escada, guarda e corrimão nos cortes (158)."""
    ex, L, l69 = _l69().exigencias(cia_txt), [], _l69()
    tit = lambda f: list(dict.fromkeys(" ".join(m.group(0).split()).upper() for b in l69.blocos(f) for m in re.finditer(  # noqa: E731
        r"\b(?:FACHADA|CORTE)\b(?!\s+(?:DE|DO|DA|NO|GERAL)\s+(?:ENERGIA|FORNEC|G[ÁA]S|DISJUNTOR|EL[ÉE]TRIC))[^|.;:]{0,22}", b[5], re.I) if len(b[5].split()) < 12))
    if re.search(r"fachada", ex, re.I) and re.search(r"\bcortes?\b", ex, re.I):
        for d, a in prs:
            td, ta = tit(d), tit(a) if a else []
            if td or ta:
                juntos = any(t.startswith("FACHADA") for t in td) and any(t.startswith("CORTE") for t in td)
                L.append("%s Títulos em %s: %s (antes: %s).%s (lição 157)." % ("  " if juntos else "??", l69._base(d), "; ".join(td[:8]) or "nenhum", "; ".join(ta[:8]) or "nenhum",
                         " Corte e fachada no mesmo arquivo" if juntos else ""))
    if re.search(r"guarda|corrim|\bescada", ex, re.I):
        arqs = []
        for d, _a in prs:
            for b in _desenho(d, re.compile(r"^\W*(?:FACHADA|CORTE)\b(?!\s+DE\s+ENERGIA)", re.I), 8)[:4]:
                if len(arqs) < 6:
                    arqs.append(l105._rec(d, b[0], [b[1] - 350, b[2] - 520, b[3] + 350, b[4] + 60], destino, "vista_escada_%02d" % (len(arqs) + 1), 110))
        if any(arqs):
            L.append("   Escada, guarda ou corrimão: cortes e fachadas, acima do título%s. Altura sem cota: perguntar ao analista se aceita (RT 11, 5.8) (lição 158)." % l105._ver(arqs, rel))
    return L


def linhas_compensatoria(cia_txt, antes, depois, api, destino, rel):
    fonte = _l69().exigencias(cia_txt) + " " + _laudo(api)
    alvo = [(n, re.compile(p, re.I)) for n, p in COMPENSA if re.search(p, fonte, re.I)]
    if not alvo or not depois:
        return []
    conta = lambda p, fs: sum(max(len(p.findall(x)) for x in l105.texto_todo(f)) for f in fs)  # noqa: E731
    arqs = []
    for _n, p in alvo:
        for f in depois:
            for b in _desenho(f, p, 25)[:2]:
                if len(arqs) < 4:
                    arqs.append(l105._rec(f, b[0], l105._em_volta(b, 170), destino, "compensatoria_%02d" % (len(arqs) + 1), 150))
    return ["?? Compensatória citada no laudo ou na CIA, no texto inteiro das pranchas (antes → depois): %s%s (lição 163)." % (
        "; ".join("%s %d→%d" % (n, conta(p, antes), conta(p, depois)) for n, p in alvo), l105._ver(arqs, rel))]


def linhas_portas(cia_txt, antes, depois, destino, rel):
    """Cada nota do Anexo D com a porta e a placa vizinhas (164 e 172) e porta de correr sem a nota que outra tem (167)."""
    import licoes_reanalise as lr
    l69, L, arqs, reg = _l69(), [], [], []
    pad = re.compile(r"anexo\s+[\"“']?d\b", re.I)
    velhas = {l69._chave(b[5]) for f in antes for b in l69.blocos(f) if pad.search(b[5])}
    for f in l105._so(depois, "planta"):
        pls, por = _desenho(f, re.compile(r"\bS-?\d{1,2}\b"), 6), _desenho(f, lr.MEDIDA, 14)
        for b in _desenho(f, pad, 30):
            pp, po = _perto(b, pls, 160), b if lr.MEDIDA.search(b[5]) else _perto(b, por, 45)
            arq = l105._rec(f, b[0], l105._em_volta(b, 190), destino, "anexo_d_%02d" % (len(arqs) + 1), 140) if len(arqs) < 6 else None
            arqs.append(arq)
            reg.append("\"%s\" | porta %s | placa %s | %s | %s" % (_t(b, 45), _acha(lr.MEDIDA, po) if po else "nota não localizada junto à porta", _acha(re.compile(r"S-?\d{1,2}"), pp) if pp else "?",
                                                                "já existia" if l69._chave(b[5]) in velhas else "nova", rel(arq) if arq else "SEM RECORTE: \"não dá para ver\""))
        ds = [b for b in _desenho(f, PORTA_DESLIZA, 30) if re.search(r"port|gradil", b[5], re.I)]
        # 30/12/2026 (lição 230): a nota é da porta em que está escrita ou da mais próxima, nunca de todas as que couberem no raio
        donas = [b if b in ds else _perto(b, ds, 60) for b in _desenho(f, pad, 30)]
        com = [b for b in ds if b in donas]
        falta = [b for b in ds if b not in com]
        if com and falta:
            L.append("?? Portas de correr, enrolar ou gradil em %s: com \"Anexo D\": %s; sem: %s. A norma exige o termo do Anexo D (RT 11, 5.5.4.9), não a palavra na planta: perguntar ao analista "
                     "(lição 167)." % (l69._base(f), "; ".join(_t(b, 50) for b in com[:4]), "; ".join(_t(b, 50) for b in falta[:5])))
    if reg and re.search(r"anexo\s+[\"“']?d\b|port[ãa]o|\bportas?\b", l69.exigencias(cia_txt), re.I):
        L.append("?? Notas do Anexo D no desenho: %s. Porta interna é pergunta ao analista (lições 164 e 172)." % "; ".join(reg[:10]))
    return L


def linhas_legenda(cia_txt, prs, destino, rel):
    import palpite_local as pl
    if not re.search(r"hachur|localiza[çc][ãa]o|implanta[çc][ãa]o", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for d, a in prs:
        m = mudou(a, d) if a else None
        w = next((w for w in (m[0] if m else []) if w[0].startswith("legenda")), None)
        if w and l105._tipo(d) == "implantacao":
            H = pl.palavras(d)[1][1][1]
            arq = l105._rec(d, 1, [w[1] - 60, w[2] - 30, w[1] + 420, min(H, w[2] + 520)], destino, "legenda_%02d" % (len(L) + 1), 150)
            L.append("   Legenda nova na implantação%s: comparar a hachura de cada edificação com ela antes de perguntar (lição 183)." % l105._ver([arq], rel))
    return L


def linhas_resgate(cia_txt, prs, api, destino, rel):
    l69, L = _l69(), []
    pad, esc = re.compile(r"resgate|cadeirante|\bP\.?C\.?D\b", re.I), re.compile(r"\bescada\b", re.I)
    if re.search(r"[áa]rea\w*\s+de\s+resgate", l69.exigencias(cia_txt), re.I):
        fora, arqs = [], []
        for i, (d, a) in enumerate([p for p in prs if l105._tipo(p[0]) == "planta"][:8]):
            b = next(iter(_desenho(d, pad, 14) or _desenho(d, esc, 8)), None)
            if b:
                arqs += _antes_depois(a, d, b[0], l105._em_volta(b, 230), destino, "resgate_%02d" % (i + 1), 140)
            else:
                fora.append(l69._base(d))
        L.append("?? Área de resgate, por pavimento%s.%s (RT 11, 5.7.1.3.1) (lição 187)." % (l105._ver(arqs, rel) or ": nenhum recorte", " Não mostrado: %s" % ", ".join(fora) if fora else ""))
    subs = (api or {}).get("caracteristica") or {}
    if subs.get("pavimAbaixoSolo"):
        for d, _a in prs:
            bs = l69.blocos(d)
            sub = re.search(r"\bsubsolo\b", l69._sa(os.path.basename(d))) or bool(_desenho(d, re.compile(r"planta[^|]{0,30}subsolo|^\W*subsolo\b", re.I)))
            if sub and l105._tipo(d) == "planta" and any(esc.search(b[5]) for b in bs) and not _desenho(d, re.compile(r"resgate|cadeirante", re.I)):  # "PCD" sozinho é vaga ou sanitário
                L.append("?? Subsolo que cita escada e não tem \"área de resgate\" escrita no desenho, em %s: ver no desenho e perguntar. Escada comum (NE) é dispensada (RT 11, 5.7.1.3, 5.7.7.1 e 5.7.8.1) (lição 192)." % l69._base(d))
    return L


def linhas_cor(cia_txt, prs, destino, rel):
    import camadas as cm
    import licoes_reanalise as lr
    import palpite_local as pl
    itens = [t for t in re.split(r"\n\s*-\s", _l69().exigencias(cia_txt)) if re.search(r"\bcor\b|\bvermelh|\bazul\b|\bverde\b|\bamarel", t, re.I)]
    termos = [t for i in itens for t in lr.termos_dos_itens("seguintes inconformidades\n" + i) if t not in ("viatura", "escala", "legenda")]
    fitz, L = cm.tem_pymupdf(), []
    for t in dict.fromkeys(termos):
        if len(L) >= 3 or not fitz:
            break
        for d, a in prs:
            ws = pl.palavras(d)[0]
            p = next(((pg, x, y) for pg in ws for x, y in pl.ocorrencias(ws[pg], t) if not fora_do_desenho(d, pg, x, y)), None)
            if not p:
                continue
            cx = [p[1] - 110, p[2] - 110, p[1] + 110, p[2] + 110]
            pag, r = fitz.open(d)[p[0] - 1], fitz.Rect(cx)
            cores = {}
            for g in pag.get_drawings():
                c = g.get("color") or g.get("fill")
                if c and (fitz.Rect(g["rect"]) * pag.rotation_matrix).intersects(r):
                    n = "vermelho" if cm._vermelho(c) else "cinza/preto/branco" if max(c) - min(c) < .15 else "outra cor"
                    cores[n] = cores.get(n, 0) + 1
            L.append("   Cor junto de \"%s\", em %s: %s%s (lição 188)." % (t, _l69()._base(d), ", ".join("%s %d traços" % kv for kv in sorted(cores.items(), key=lambda k: -k[1])) or "sem traço vetorial",
                                                                    l105._ver(_antes_depois(a, d, p[0], cx, destino, "cor_item_%02d" % (len(L) + 1), 260), rel)))
            break
    return L


def linhas_combustivel(prs, destino, rel):
    l69, L = _l69(), []
    for d, a in prs:
        if not a or l105._tipo(d) != "planta" or not mudou(a, d):
            continue
        novas = {l69._chave(b[5]) for b in l69.blocos(d)}
        inteiro = " ".join(novas)
        for b in _desenho(a, COMBUST, 25):
            if l69._chave(b[5]) not in novas and l69._chave(b[5]) not in inteiro and len(L) < 3:
                off = mudou(a, d)[2]
                cx = [b[1] - 180 + off[0], b[2] - 180 + off[1], b[3] + 180 + off[0], b[4] + 180 + off[1]]
                L.append("?? Texto de risco que saiu ou mudou em %s: \"%s\"%s (lição 191)." % (l69._base(d), _t(b, 80), l105._ver(_antes_depois(a, d, b[0], cx, destino, "risco_%02d" % (len(L) + 1)), rel)))
    return L


# ------------------------------------------------------------------ camadas (154 a 156 e 168 a 171)

EM_PLANTA = ("extintores", "alarme", "hidrantes", "saida", "sinalizacao")  # RT 05 Parte 1.1, Tabela L.1; as outras medidas se conferem no memorial


def cotas(txt):
    """Cotas escritas: 1,20 m, 1,20, 120 a 999 ou 60 a 99 sozinho (centímetros; porta de 80 cm, lição 207)."""
    return list(dict.fromkeys(re.findall(r"(?<![\d.,x])\d{1,3},\d{1,2}(?![\d.,])(?!\s*m[²2])|(?<=· )(?:[1-9]\d{2}|[6-9]\d)(?= ·)", " · " + (txt or "") + " · ")))


def medidas_da_prancha(f):
    """{medida: [camadas com algo desenhado ou escrito]}."""
    import camadas as cm
    out = {}
    for n, v in cm.ler_pdf(f)["por_camada"].items():
        k = cm.medida_da_camada(n)[0]
        if k in EM_PLANTA and (v["tracos"] or v["texto"]):
            out.setdefault(k, []).append(n)
    return out


def linhas_camadas(cia_txt, prs, api, destino, rel):
    import camadas as cm
    l69, L = _l69(), []
    ex = " ".join(l69.exigencias(cia_txt).split())
    pls = [(d, a) for d, a in prs if l105._tipo(d) == "planta"]
    if not cm.tem_pymupdf() or not pls:
        return []
    no4 = {m["chave"] for m in cm.medidas_campo4(api or {})}
    med = {f: medidas_da_prancha(f) for p in pls for f in p if f}
    faltam, todas = [], set().union(*(set(med[d]) for d, _a in pls))
    nomes = {"extintores": r"extintor", "alarme": r"alarme|acionador", "hidrantes": r"hidrante|mangotinho", "saida": r"sa[íi]da", "sinalizacao": r"sinaliza"}
    for d, a in pls:
        if not med[d] and not (a and med[a]):
            continue
        sumiu = [k for k in (med[a] if a else ()) if k not in med[d] and (not no4 or k in no4)]
        falta = [] if re.search(r"cobertura|reservat|casa ?de ?m|fotovolt|telhado", l69._sa(l69._base(d)), re.I) else [k for k in todas if k not in med[d] and k not in sumiu and (not no4 or k in no4)]
        for k in sumiu:
            L.append("?? Camada de %s sumiu de %s.%s Confirmar no desenho: o símbolo pode estar em outra camada (RT 05 Parte 1.1, Tabela L.1) (lição 168)." % (
                k, l69._base(d), " A medida tinha item na CIA: confirmada a falta, propor exigência com texto próprio, não só aviso." if re.search(nomes[k], ex, re.I) else ""))
        if len(sumiu) > 1:
            L.append("?? %d medidas sumiram juntas de %s: propor uma linha curta por medida e um texto geral na prancha (restabelecer as camadas; itens anteriores não puderam ser analisados) (lição 169)." % (
                len(sumiu), l69._base(d)))
        if falta:
            faltam.append("%s (%s)" % (l69._base(d), ", ".join(falta)))
    if faltam:
        L.append("?? Planta sem camada que outra desta análise tem: %s. Aviso: o pavimento ou prédio pode não ter a medida, ou o símbolo está em outra camada (lição 170)." % "; ".join(faltam[:8]))
    if re.search(r"\bcamadas?\b|\blayers?\b", ex, re.I):
        sem = []
        for d, a in pls:
            cd = cm.ler_pdf(d)["por_camada"]
            ca = cm.ler_pdf(a)["por_camada"] if a else {}
            if not a:
                sem.append(l69._base(d))
                continue
            pal = lambda c, n: set((c.get(n) or {}).get("texto", "").split(" · ")) - {""}  # noqa: E731
            muda = ["%s: entrou %s; saiu %s" % (n or "(fora de camada)", ", ".join(sorted(pal(cd, n) - pal(ca, n))[:8]) or "nada", ", ".join(sorted(pal(ca, n) - pal(cd, n))[:8]) or "nada")
                    for n in sorted(set(cd) & set(ca)) if pal(cd, n) != pal(ca, n) and cm.medida_da_camada(n)[0] in EM_PLANTA]
            L.append("   Camadas de %s: entraram %s; saíram %s.%s (lição 155)." % (l69._base(d), ", ".join(sorted(set(cd) - set(ca))[:12]) or "nenhuma", ", ".join(sorted(set(ca) - set(cd))[:12]) or "nenhuma",
                                                                             " Texto por camada: %s." % l69._limpo(" / ".join(muda[:5])) if muda else ""))
        if sem:
            L.append("   Sem prancha anterior para comparar as camadas: %s (lição 155)." % ", ".join(sem[:8]))
        if re.search(r"largura|\bcotas?\b|cotad", ex, re.I):
            for d, _a in pls[:6]:
                q = {n or "(fora de camada)": cotas(v["texto"]) for n, v in cm.ler_pdf(d)["por_camada"].items()}
                q = {n: v for n, v in q.items() if v}
                L.append("   Cotas escritas por camada, %s: %s (lição 154)." % (l69._base(d), "; ".join("%s: %s" % (n, ", ".join(v[:12])) for n, v in q.items()) or "nenhuma: a cota pode ser desenho, sem texto"))
        if re.search(r"dist[âa]ncia|percorr", ex, re.I):
            arqs, dist = [], " ".join(t for t in re.split(r"\n\s*-\s", l69.exigencias(cia_txt)) if re.search(r"dist[âa]ncia|percorr", t, re.I))
            for i, (d, _a) in enumerate(pls[:4]):
                for k, ns in med[d].items():
                    if re.search(nomes[k], dist, re.I):
                        arqs += [l105.recorte_da_camada(d, n, destino, "so_camada_%02d_%s_%d" % (i + 1, k, j)) for j, n in enumerate(ns[:2])]
            if any(arqs):
                L.append("?? Só a camada da medida, por pavimento, para ver a distância antes de propor REITERO%s (RT de Implantação, 6.3.6.1.2.4, Nota 01) (lição 156)." % l105._ver(arqs[:8], rel))
    return L


def andou(a, d, pg, cx):
    """Deslocamento (dx, dy) de um trecho que só mudou de lugar na prancha: a maioria das palavras dele aparece na anterior com o mesmo
    afastamento. None se não for o caso (lição 195)."""
    import palpite_local as pl
    wa, wd = pl.palavras(a)[0].get(pg) or [], pl.palavras(d)[0].get(pg) or []
    dentro = [w for w in wd if cx[0] <= (w[1] + w[3]) / 2 <= cx[2] and cx[1] <= (w[2] + w[4]) / 2 <= cx[3]]
    if len(dentro) < 4:
        return None
    votos, onde = {}, {}
    for w in wa:
        onde.setdefault(w[0], []).append(w)
    for w in dentro:
        for k in {(round((w[1] - v[1]) / 3), round((w[2] - v[2]) / 3)) for v in onde.get(w[0], [])[:40]}:
            votos[k] = votos.get(k, 0) + 1
    if not votos:
        return None
    k, n = max(votos.items(), key=lambda x: x[1])
    if n < 0.7 * len(dentro):
        return None
    des = sorted((w[1] - v[1], w[2] - v[2]) for w in dentro for v in onde.get(w[0], []) if (round((w[1] - v[1]) / 3), round((w[2] - v[2]) / 3)) == k)
    return des[len(des) // 2]


def linhas_mesmo_texto(prs, destino, rel, cia_txt=""):
    """Arquivo trocado com o mesmo texto, ou quase: recorta onde o desenho mudou (lições 171 e 195)."""
    import palpite_local as pl
    L, iguais = [], []
    alvos = [re.compile(re.escape(x), re.I) for _k, v in alvos_da_cia(cia_txt) for x in v] if cia_txt else []
    for d, a in prs:
        m = mudou(a, d) if a else None
        if not m or l105._hash(a) == l105._hash(d):
            continue
        ent, sai = ([w for w in ws if not fora_do_desenho(d, 1, w[1], w[2])] for ws in m[:2])
        if len(ent) + len(sai) > 6:
            continue
        W, H = pl.palavras(d)[1][1]
        fx, passo, c, andaram = l105.folha(d), 300, [], 0
        for i in range(int(min(W, fx[2]) // passo) + 1):
            for j in range(int(min(H, fx[3]) // passo) + 1):
                cx = [i * passo, j * passo, (i + 1) * passo, (j + 1) * passo]
                if cx[0] + 60 < W and cx[1] + 60 < H and not fora_do_desenho(d, 1, cx[0] + passo / 2, cx[1] + passo / 2):
                    v = diferenca(a, d, 1, cx)
                    if v and v > 0.0004:
                        o = andou(a, d, 1, cx)
                        w = diferenca(a, d, 1, cx, off=o) if o and abs(o[0] - m[2][0]) + abs(o[1] - m[2][1]) > 2 else None
                        if w is not None and w < 0.35 * v:  # legenda ou quadro que só desceu na folha não é mudança (A00045247AB001)
                            andaram += 1
                            continue
                        c.append((v, cx))
        def perto(cx):  # primeiro onde o texto mudou ou onde está o que a CIA cita
            f = lambda x, y: cx[0] - 60 <= x <= cx[2] + 60 and cx[1] - 60 <= y <= cx[3] + 60  # noqa: E731
            return any(f(w[1], w[2]) for w in ent) or any(f(w[1] + m[2][0], w[2] + m[2][1]) for w in sai) or any(
                b[0] == 1 and f((b[1] + b[3]) / 2, (b[2] + b[4]) / 2) and any(p.search(b[5]) for p in alvos) for b in _l69().blocos(d))
        c.sort(key=lambda x: (not perto(x[1]), -x[0]))
        arqs = [x for k, (_v, cx) in enumerate(c[:4]) for x in _antes_depois(a, d, 1, [cx[0] - 60, cx[1] - 60, cx[2] + 60, cx[3] + 60], destino, "desenho_%02d_%d" % (len(L) + 1, k + 1))]
        txt = "com o mesmo texto" if not ent and not sai else "com pouca mudança de texto (entrou: %s; saiu: %s)" % (", ".join(w[5] for w in ent) or "nada", ", ".join(w[5] for w in sai) or "nada")
        if c or ent or sai:
            L.append("?? %s foi trocada %s%s%s%s (lições 171 e 195)." % (_l69()._base(d), txt, (", e o desenho mudou em %d trecho(s)%s" % (len(c), ", quase na folha toda: pode ser só nova impressão ou deslocamento" if len(c) > 15 else "")) if c else "", l105._ver(arqs, rel),
                                                                     "; %d trecho(s) só mudaram de lugar na folha" % andaram if andaram else ""))
        else:
            iguais.append(_l69()._base(d))
    return L + (["?? Trocadas, e a comparação não achou diferença no texto nem no desenho: %s. \"Não achei\" não prova que nada mudou: olhar antes e depois (lições 171 e 195)." % ", ".join(iguais)] if iguais else [])


# ------------------------------------------------------------------ dados da edificação e laudo (160, 173, 175, 177 a 180 e 193)

def linhas_selo(depois, api):
    import licoes_reanalise as lr
    l69, L = _l69(), []
    grau = {}
    for f in depois:
        g = {l69._sa(m.group(1)).lower() for b in l69.blocos(f) for m in re.finditer(r"(?:grau de risco|risco de inc[êe]ndio|\brisco)\W{0,4}(baixo|m[ée]dio|alto)\b", b[5].replace(" | ", " "), re.I)}
        if len(g) == 1:  # vários graus na mesma prancha são o quadro dos compartimentos, não o selo
            grau.setdefault(g.pop(), set()).add(l69._base(f))
    sol = {str(o.get("grauRisco") or "").lower() for o in ((api or {}).get("caracteristica") or {}).get("ocupacoes") or [] if o.get("ocupacao") == "PREDOMINANTE"} - {""}
    alto = next((g for g in ("alto", "medio", "baixo") if g in sol), None)
    if len(grau) > 1 or (grau and alto and set(grau) != {alto}):
        L.append("?? Grau de risco escrito: %s; SOL (maior das predominantes): %s. Aviso (lição 160)." % ("; ".join("%s em %s" % (k, ", ".join(sorted(v)[:4])) for k, v in grau.items()), alto or "?"))
    ar = {l69._base(f): lr.area_quadro(lr.texto_pdf(f)) for f in depois}
    ar = {k: v for k, v in ar.items() if v}
    if len(set(ar.values())) > 1:
        L.append("?? Área total diferente entre as pranchas: %s. Pode ser área de um bloco: aviso (lição 160)." % "; ".join("%s %s m²" % (k, _br(v)) for k, v in ar.items()))
    return L


def linhas_legenda_populacao(depois, api):
    """Só avisa: a posição na legenda é indício fraco, e tirar da soma sozinho já escondeu rótulo de compartimento na prova de 29/12/2026."""
    import licoes_reanalise as lr
    sol = ((api or {}).get("caracteristica") or {}).get("populacaoTotal")
    soma = lr.populacao_planta(_l69().texto_da_populacao(depois))[0] if depois else 0
    r = [x for f in depois for x in pessoas_da_legenda(f)] if sol and soma > sol else []
    v = {int(re.sub(r"\D", "", x)) for x in r}
    return ["?? A planta soma %d e o campo 3 tem %d. A diferença (%d) é igual a rótulo que parece estar na legenda (modelo de placa): conferir antes de apontar divergência (lição 186)." % (
        soma, sol, soma - sol)] if v and (soma - sol in v or soma - sol == sum(int(re.sub(r"\D", "", x)) for x in r)) else []


def linhas_tabela_populacao(cia_txt, depois):
    import licoes_reanalise as lr
    if not re.search(r"popula[çc][ãa]o", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for f in l105._so(depois, "planta"):
        cs = l105.compartimentos(f)
        if not cs:
            continue
        def conta(dv, a):
            d = lr.DENSIDADE.get(dv) or lr.DENSIDADE.get((dv or "")[:1])
            return ("%s × %.3g = %.2f" % (_br(a), d, a * d)).replace(".", ",") if d and a else "sem conta por área"
        n = len([1 for b in _l69().blocos(f) if _l69().POPUL.search(b[5]) or l105.POP_IGUAL.search(b[5])])
        L.append("   População em %s, %d compartimentos de %d rótulos%s: %s (RT 11, Anexo A, Tabela 1) (lição 173)." % (_l69()._base(f), len(cs), n, "" if len(cs) == n else ", CONFERIR OS QUE FALTAM", "; ".join(
            "%s | %s | %s m² | escrito %d | %s" % (c[0] or "?", c[1] or "?", _br(c[2]), c[3], conta(c[1], c[2])) for c in cs[:30])))
    return L


def pavimentos(implantacoes):
    """{pavimento: área} do quadro de áreas da implantação."""
    out = {}
    for f in implantacoes:
        for t in [b[5].replace(" | ", " ") for b in _l69().blocos(f)]:
            for m in re.finditer(r"(\d{1,2}\s*[º°o]?\s*pav\w*\.?|pav\w*\.?\s+(?:t[ée]rreo|tipo|superior)|t[ée]rreo|mezanino|subsolo\s*\d*)[^\d]{0,35}(\d{1,3}(?:\.\d{3})+,\d{1,2}|\d+,\d{2})\s*m", t, re.I):
                out.setdefault(" ".join(m.group(1).lower().split()), l105._num(m.group(2)))
    return out


def linhas_maior_pavimento(depois, api):
    car = (api or {}).get("caracteristica") or {}
    v, ps = car.get("areaMaiorPopulacao"), pavimentos(l105._so(depois, "implantacao"))
    if not v or (car.get("pavimAcimaSolo") or 0) < 2 or len(ps) < 2 or any(abs(x - float(v)) < 0.6 for x in ps.values()):
        return []
    return ["?? Área do pavimento de maior população no SOL: %s m². Nenhum pavimento do quadro da implantação tem essa área (%s). Aviso: a RT 02, 4.30, define a \"área do maior pavimento\", sem o da "
            "descarga (lição 175)." % (_br(float(v)), "; ".join("%s %s m²" % (k, _br(x)) for k, x in ps.items()))]


def linhas_do_laudo(depois, api):
    import licoes_46_67 as l46
    laudo, L, l69 = _laudo(api), [], _l69()
    if not laudo:
        return []
    if re.search(r"(?:sa[íi]da|escada|corredor|acesso|circula)[^.;]{0,120}largura|largura[^.;]{0,120}(?:sa[íi]da|escada|corredor|acesso|circula)", laudo, re.I):
        cit = {round(float(x.replace(",", ".")), 2) for x in re.findall(r"(?<![\d.,])\d[.,]\d{1,2}(?!\d)", laudo)}
        fora = {}
        for f in l105._so(depois, "planta"):
            for b in _desenho(f, re.compile(r"corredor|escada|acesso|circula|passagem|rampa", re.I), 14):
                for x in re.findall(r"(?<![\d.,])([01][.,]\d{1,2})(?!\d)\s*(?!m[²2])", b[5]):
                    n = round(float(x.replace(",", ".")), 2)
                    if .5 <= n < 1.1 and n not in cit:
                        fora.setdefault(n, "%s em %s" % (_br(n), _t(b, 40)))
        if fora:
            L.append("?? Larguras menores que 1,10 m em rota, escritas na planta e que o laudo não cita: %s. Ver se o laudo cobre a rota inteira (RT 11, 5.4.2.1 e 5.4.3.1) (lição 177)." % "; ".join(list(fora.values())[:8]))
    tot, amb = l46.limites_do_laudo(api)
    if tot or amb:
        n = sum(len(_desenho(f, re.compile(r"lota[çc][ãa]o\s+m[áa]xima", re.I), 20)) for f in depois)
        if not n:
            L.append("?? O laudo limita a população (%s) e não achei \"lotação máxima\" no desenho. A placa é exigida na instalação (RT 12, 5.4.2.3.1); em planta, perguntar ao analista (lição 178)." % (
                "%d pessoas no total" % tot if tot else "; ".join(l69._curto(a, 80) for a in amb[:2])))
    return L


def linhas_determinante(depois, api):
    oc = ((api or {}).get("caracteristica") or {}).get("ocupacoes") or []
    det = [((o.get("cnae") or {}).get("divisao") or "") for o in oc if o.get("determinaSeguranca")]
    tabs = {m.upper() for f in l105._so(depois, "implantacao") for b in _l69().blocos(f) for m in re.findall(r"tabela\s+6\s*\.?\s*([A-M])\b", b[5], re.I)}
    if not det or not tabs or any(d[:1] in tabs for d in det):
        return []
    return ["?? A implantação cita a Tabela 6%s e a ocupação determinante no SOL é %s. Propor a correção da tabela, com o ok do analista; havendo empate de risco, a determinante é decisão dele "
            "(RT 01/2024, 5.1.2) (lição 179)." % ("/6".join(sorted(tabs)), ", ".join(det))]


def linhas_retirar(cia_txt, depois, destino, rel):
    import palpite_local as pl
    ex, L = _l69().exigencias(cia_txt), []
    for t in dict.fromkeys(t for i in re.split(r"\n\s*-\s", ex) for t in pl.termos_retirar(" ".join(i.split()))):
        p, onde = re.compile(re.escape(t), re.I), []
        for f in depois:
            bs = _desenho(f, p, 25)
            if bs:
                onde.append((f, bs[0], len(bs)))
        if onde and len(L) < 4:
            arq = l105._rec(onde[0][0], onde[0][1][0], l105._em_volta(onde[0][1], 170), destino, "retirar_%02d" % (len(L) + 1), 140)
            L.append("?? \"%s\", que a CIA mandou retirar ou trocar, ainda aparece em: %s%s. Em prancha que a CIA não citou é item novo, não REITERO (lição 180)." % (
                t, "; ".join("%s (%d)" % (_l69()._base(f), n) for f, _b, n in onde), l105._ver([arq], rel)))
    return L


def linhas_140(depois):
    l69, L = _l69(), []
    for f in l105._so(depois, "planta"):
        bs = l69.blocos(f)
        if any(re.search(r"\b140(?:,0+)?\s*m(?:etros)?\b", t) and re.search(r"[áa]reas?\W{0,3}t[ée]cnica|nota\W{0,3}F\b", t, re.I) for t in (b[5].replace(" | ", " ") for b in bs)):
            pop = sum(c[3] for c in l105.compartimentos(f))
            if pop:
                L.append("?? %s usa 140 m por área técnica e tem população escrita (%d pessoas). A Nota F da Tabela 3 só vale para local de equipamento, sem permanência humana e de acesso restrito: perguntar "
                         "(RT 11, Anexo B) (lição 193)." % (l69._base(f), pop))
    return L


# ------------------------------------------------------------------ montagem

def linhas(cia_txt, antes, depois, api, anterior, destino, rel=lambda a: a, eventos=(), pasta=None):
    """Todas as linhas das lições 139 a 193, com o contexto das que apareceram. Cada bloco falha sozinho."""
    api, L = api or {}, []
    try:
        prs = l105.pares(antes, depois)
    except Exception as e:  # noqa: BLE001
        return ["?? As conferências das lições 139 a 193 falharam ao abrir as pranchas (%s): seguir o roteiro." % e]
    partes = (("norma citada", lambda: linhas_norma(cia_txt, antes, depois)),
              ("documentos", lambda: linhas_documentos(cia_txt, api, anterior, pasta, eventos)),
              ("comprovante", lambda: linhas_comprovante(api, anterior, pasta)),
              ("medição no PDF", lambda: linhas_medicao(cia_txt, prs)),
              ("caminho", lambda: linhas_caminho(cia_txt, prs, destino, rel)),
              ("extintores", lambda: linhas_extintores(cia_txt, depois)),
              ("posição", lambda: linhas_posicao(cia_txt, prs)),
              ("afastamento", lambda: linhas_afastamento(cia_txt, prs, destino, rel)),
              ("extintor de risco", lambda: linhas_risco_extintor(antes, depois)),
              ("larguras", lambda: linhas_larguras(cia_txt, prs, destino, rel)),
              ("ambientes citados", lambda: linhas_alvos(cia_txt, depois, destino, rel)),
              ("corte, fachada e escada", lambda: linhas_vistas(cia_txt, prs, destino, rel)),
              ("compensatória", lambda: linhas_compensatoria(cia_txt, antes, depois, api, destino, rel)),
              ("portas e Anexo D", lambda: linhas_portas(cia_txt, antes, depois, destino, rel)),
              ("legenda", lambda: linhas_legenda(cia_txt, prs, destino, rel)),
              ("resgate", lambda: linhas_resgate(cia_txt, prs, api, destino, rel)),
              ("cor", lambda: linhas_cor(cia_txt, prs, destino, rel)),
              ("combustível", lambda: linhas_combustivel(prs, destino, rel)),
              ("camadas", lambda: linhas_camadas(cia_txt, prs, api, destino, rel)),
              ("mesmo texto", lambda: linhas_mesmo_texto(prs, destino, rel, cia_txt)),
              ("selo", lambda: linhas_selo(depois, api)),
              ("população na legenda", lambda: linhas_legenda_populacao(depois, api)),
              ("tabela de população", lambda: linhas_tabela_populacao(cia_txt, depois)),
              ("maior pavimento", lambda: linhas_maior_pavimento(depois, api)),
              ("laudo", lambda: linhas_do_laudo(depois, api)),
              ("determinante", lambda: linhas_determinante(depois, api)),
              ("rótulo a retirar", lambda: linhas_retirar(cia_txt, depois, destino, rel)),
              ("nota de 140 m", lambda: linhas_140(depois)))
    for nome, f in partes:
        try:
            L += f()
        except Exception as e:  # noqa: BLE001 — uma conferência não derruba as outras
            L.append("?? A conferência \"%s\" (lições 139 a 193) falhou (%s): seguir o roteiro." % (nome, e))
    return L + contextos(cia_txt, L)
