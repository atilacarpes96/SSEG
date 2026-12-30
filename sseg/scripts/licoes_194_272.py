#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
licoes_194_272.py — lições 194 a 272, aprovadas pelo Átila em 30/12/2026 ("Todas, juntando as repetidas"): 149 das 150 propostas pelas rodadas às
cegas de 29 e 30/12, juntadas em 79. A que falta (texto da NBR 13714, 5.2.2) espera o PDF da norma na base.

Pedido dele ao aprovar: cada uma com o contexto, porque depende do projeto se ela é usada ou não. Por isso LICOES traz quando vale, o caso de origem e
quando NÃO vale, e o contexto só sai na análise em que a situação aparece. Dois tipos, como nas lições 139 a 193:
  - "modo": como conferir. Vale em qualquer processo com aquela situação; não decide nada.
  - "caso": veio do mérito de um processo. É só aviso ou pergunta, nunca regra geral nem exigência automática.

Onde está o código das que consertam o robô: 194, 207 e 230 em licoes_139_193.py; 195 idem (linhas_mesmo_texto); 196 a 200 em populacao_rotulos.py;
202 e 203 em licoes_reanalise.py; 204 e 219 em licoes_69_100.py. O resto está aqui.

Conferido no PDF antes de entrar, com o que mudou em relação ao texto da lição:
  - 225: RT 10/2024, 5.1.2 (peso de 28.000 kg em dois eixos, até 5 m da fachada, inclinação até 5%, sem obstáculo) e 5.1.3 (portão 4 m x 4,5 m).
  - 236: RT 11, 5.3.1, 5.3.2 e 5.3.6; Anexo A, Tabela 1, Nota B (valores mínimos aceitáveis, ver 5.3).
  - 237: RTISOL, 6.3.6.1.1.1: na ART só se conferem os dados vinculados (endereço, profissional e serviço, contratante, data, quitação).
  - 247 e 262: RT 05 Parte 1.1, Tabela L.1, saídas, item 2, "c": o detalhamento de rampa ali é só das ocupações dos grupos F e H.
  - 253: RT 18, 6.1.2, "recomenda-se": recomendação, não exigência.
  - 257: RT 22, B.6.5.1 (1,10 m) não alcança escada de silo e de máquina, que segue a NR-12 (B.6.5.1.2).
  - 252: RT 11, 5.7.5.1, "a": 0,80 m só para mezanino, com menos de 20 pessoas e até 3,70 m de altura.
  - 260: RT 14, 5.4.1.14: baterias em pelo menos dois pontos. 251: IT 37, 4.4.1.1, 4.4.2.1, 4.4.5.4, 4.5.2 e Tabela 3.
"""
import collections
import os
import re

import licoes_105_138 as l105
import licoes_139_193 as l139

# número: (tipo, gatilho na CIA ou None, o que fazer, vale quando, caso de origem, não vale quando)
LICOES = {
    194: ("modo", None, "rótulo que não casa com o padrão é listado com \"?\", sem parar a conferência", "a conferência lê rótulo de equipamento ou porta", "A00051643AA001: a de extintores parou no meio", "-"),
    195: ("modo", None, "só dizer \"mesmo texto\" ou \"sem diferença\" depois de comparar palavras e desenho com as folhas alinhadas", "a prancha foi trocada",
          "A00047932AB001 (cinco cotas novas), A00049887AA001 (terreno subiu no corte), A00045247AB001 (nota saiu)", "o trecho só mudou de lugar na folha; \"não achei\" não prova que nada mudou"),
    196: ("modo", None, "somar só os rótulos de compartimento e mostrar à parte total, limite do laudo e quadro de saída", "a planta escreve população",
          "nove processos com diferença falsa (A00049670AA001: 209 no lugar de 85)", "o SOL ou o laudo limita a população: comparar com o limite, não com a soma"),
    197: ("modo", None, "contagem zero ou menor que a lida por camada é falha de leitura: somar no recorte", "a planta fala em população e o robô não achou rótulo, ou achou menos",
          "A00050433AA001 (seis rótulos inclinados) e A00051665AA001 (rótulos em desenho)", "a prancha não traz população mesmo: aí falta o rótulo"),
    198: ("modo", None, "mostrar ocupação e população antes e depois e perguntar se aceita a troca de uso", "a população caiu porque o rótulo mudou de ocupação",
          "A00051020AA001: sala passou de F-5 (48) para D-1 (7)", "a ocupação é a mesma e só o número caiu: aí se pede o critério"),
    199: ("modo", None, "antes de calcular, comparar a divisão do quadro de saída com a do compartimento e a do SOL", "o quadro de saída escreve uma divisão que não está no SOL",
          "A00048953AA001: quadro dizia F-4, compartimento G-4", "a divisão está no SOL como outra ocupação do mesmo pavimento"),
    200: ("modo", None, "ler F8 como F-8 na conta da população", "o rótulo escreve a divisão sem hífen", "A00049782AA001: cozinha F8 ficou sem conta", "é número de placa, sala ou porta, não divisão"),
    201: ("modo", None, "perguntar ao analista o que era pedido no \"Outros\" sem texto", "a CIA tem \"Outros\" só com o título, em qualquer seção",
          "A00050802AA001 e mais cinco: a conclusão ficou presa por item vazio", "confirmado que estava vazio no SOL: não há pedido e o item não impede a conclusão"),
    202: ("modo", None, "ler o trecho inteiro das compensatórias e comparar a capacidade do extintor no laudo e na planta", "há laudo com seção de compensatórias",
          "A00050140AA001: laudo com 6-A, planta com 4-A", "os extintores do laudo são de outro prédio ou pavimento"),
    203: ("modo", None, "tratar rede seca como compensatória própria e procurar na planta", "o laudo promete rede seca", "A00048832AA001: foi lida como a medida hidrantes", "a edificação também tem hidrantes exigidos: são duas coisas"),
    204: ("modo", None, "ler item com três dígitos depois do ponto (4.243)", "a CIA cita a RT 02", "A00049887AA001: 4.243 virou 4.24, que é outro assunto", "-"),
    205: ("modo", None, "trazer o texto da norma mesmo quando a CIA cita sem número de item", "a CIA cita IT 37, Tabela 1 da RT 11, distância, rampa, isolamento ou escada de silo sem o item",
          "A00047872AA002, A00049397AA001, A00050271AA001", "o item trazido é apoio de leitura: não é o fundamento que o analista escolheu"),
    206: ("modo", None, "avisar quando o item citado na CIA trata de outro assunto", "o texto do item não fala do que a exigência pede", "A00050805AA001: descrição da ART fundamentada no 6.4.1.4, que é a taxa",
          "a exigência resume o item com outras palavras; conferir no PDF antes de levar"),
    207: ("modo", None, "comparar as cotas da prancha inteira, inclusive as de dois dígitos (80, 90)", "a CIA pede largura de porta, acesso ou escada", "A00047932AB001: \"novas: nenhuma\" com cinco cotas 80 novas",
          "o número é degrau, placa ou nível"),
    208: ("modo", None, "ver no recorte de onde até onde vai a cota nova", "entrou cota nova", "A00049089AA001 (40,77 m decidia o item) e A00046995AB001 (cotas do corte fora do recorte)", "a cota é de item que a CIA não tratou"),
    209: ("modo", None, "CIA sem inconformidade escrita não serve de gabarito", "a CIA não lista nenhum item antes do prazo de 30 dias", "A00048832AA001", "o texto se perdeu na extração: ler no SOL"),
    210: ("modo", None, "item de cadastro sem a ficha da época fica \"não avaliável\"", "a ficha do SOL é posterior à decisão", "A00051667AA001, A00048997AA001, A00048953AA001 e A00049595AA001",
          "análise em andamento: a ficha é a de agora e vale"),
    211: ("modo", None, "no treino, tirar da ficha o arquivo enviado depois da decisão", "rodada às cegas", "A00050079AA001", "análise real"),
    212: ("modo", None, "descontar palavra que saiu e entrou igual, e listar o desenho antes da legenda", "a lista de mudanças ficou longa", "A00005803AJ001: a lista cortada escondeu a área nova", "-"),
    213: ("modo", None, "achado que toca item dado como cumprido reabre o item", "há dúvida nos achados sobre o mesmo assunto do item", "A00050079AA001: resgate dos subsolos", "a dúvida é de outro pavimento ou elemento, já respondida"),
    214: ("modo", None, "conferir se o rótulo citado como prova está mesmo no recorte indicado", "a prova cita recorte", "A00043043AA002: citou o recorte m04 e a placa estava no m05", "o rótulo é desenho: o texto não prova nem desmente"),
    215: ("modo", None, "ver antes e depois do ambiente, título ou trecho citado, na mesma posição", "a CIA cita lugar pelo nome, entre aspas, pelo número da saída ou pela área",
          "A00032721AB001, A00043043AA002, A00049594AA001, A00005803AJ001", "prancha nova, sem anterior"),
    216: ("modo", None, "recortar cada equipamento na planta baixa, não na legenda nem no corte", "a CIA trata de extintor, acionador, hidrante, central ou placa",
          "A00050433AA001, A00047872AA002, A00031654AB001, A00049595AA001", "item de altura: aí vale o corte"),
    217: ("modo", None, "sem texto na prancha, olhar o desenho inteiro em quadros", "o termo da CIA não foi achado ou a prancha é quase toda desenho", "A00003646AB001, A00009243AA003, A00006434AA003", "o termo foi achado e recortado"),
    218: ("modo", None, "não gastar recorte com carimbo, trecho repetido ou a palavra \"escala\"", "qualquer reanálise", "A00003646AB001 e A00050151AA001", "-"),
    219: ("modo", None, "só dizer \"arquivo novo\" com ficha anterior ou data de envio que prove", "documento com número maior que o da CIA", "A00050271AA001: procuração dada como nova sem data", "há ficha anterior sem o arquivo: aí é novo"),
    220: ("modo", None, "dizer de que campo do SOL veio cada documento e a data que aparece no nome", "a CIA trata de ART, termo ou documento", "A00005945AA001 (documento do RT chamado de ART) e A00048832AA001", "data no nome é só pista"),
    221: ("modo", r"procura[çc][ãa]o|\bART\b|\bRRT\b|identidade", "ler o arquivo em imagem no próprio computador (OCR) e responder só confere, não confere ou ilegível; o ilegível vira uma pergunta por arquivo",
          "a CIA pede ART ou procuração e o PDF é imagem", "A00050271AA001, A00050140AA001, A00003646AB001, A00009243AA003 e A00049782AA001", "o PDF tem texto: o robô já leu; sem o Tesseract (PC do analista), abrir o arquivo; é leitura de máquina e não decide o item; nunca escrever nome nem documento"),
    222: ("modo", r"assinatura", "perguntar se as assinaturas validam em validar.iti.gov.br, dizendo os números dos arquivos", "há documento, ART ou procuração sem assinatura testada",
          "A00005945AA001: a CIA saiu só por assinatura", "sem resposta, não propor CA nem exigência (RT 01, 3.2.2.1)"),
    223: ("modo", None, "ler na ART a descrição do serviço", "a CIA questiona a descrição ou a atividade da ART ou RRT", "A00050805AA001", "na ART só se conferem os dados vinculados (RTISOL, 6.3.6.1.1.1)"),
    224: ("modo", None, "separar o pedido de cadastro do pedido sobre o laudo e perguntar uma vez se o deferimento resolveu", "a CIA questiona o laudo e houve deferimento depois dela",
          "A00026998AB001: faltou o laudo da época", "o deferimento é anterior à CIA; nunca dar como cumprido só pelo deferimento"),
    225: ("modo", None, "listar o que a implantação e a planta baixa escrevem sobre viatura, e dizer se o símbolo está na via pública ou no lote", "a CIA trata de acesso de viaturas",
          "A00049089AA001 (\"AV\" não reconhecido) e A00051667AA001 (cota de via pública lida como via interna)", "zero achado não é REITERO: a cota pode ser desenho; os 6 m de largura são da via interna"),
    226: ("caso", None, "perguntar por que aceitou o símbolo sem cota e registrar", "viatura pela via pública, com símbolo e sem cota", "A00049089AA001: CA sem motivo registrado", "não prova que o símbolo basta"),
    227: ("modo", None, "procurar a relação de medidas em vermelho também nas camadas", "edificações isoladas na implantação", "A00051667AA001: o robô não achou e ela existia", "a camada existe e está sem traço vermelho"),
    228: ("modo", None, "ler no texto a linha do quadro de carga de incêndio (MJ/m²)", "a CIA cita carga de incêndio, depósito ou divisão J", "A00048997AA001: quadro com J, 100 MJ/m², não visto", "diferença para o SOL é pergunta, não exigência"),
    229: ("modo", r"exist[êe]ncia|regulariza[çc][ãa]o|\b(?:1997|2013)\b", "separar três perguntas: data, área e ocupação da época", "a CIA pede comprovação da edificação existente", "A00039634AA002: mudou o período e continuou faltando área e ocupação",
          "existente não regularizada: só a existência se comprova (RT 05 Parte 07, 6.2.2)"),
    230: ("modo", None, "ligar a nota do Anexo D só à porta que está ao lado dela", "planta com porta de correr, enrolar ou gradil", "A00049782AA001: porta de 1,25 x 2,10 levou a nota da vizinha", "a nota é geral, para todas as portas"),
    231: ("caso", None, "perguntar se tira a prancha que é só o termo do Anexo D, para entrega na vistoria", "o Anexo D foi enviado no campo de planta baixa", "A00000893AF001", "o termo está escrito dentro da planta"),
    232: ("modo", r"largura[^.;]{0,60}escada|escada[^.;]{0,60}largura", "listar as cotas do trajeto (acesso, vão, patamar e lanço) antes de dar a largura como cumprida", "a CIA trata de largura de escada",
          "A00000893AF001: escada com 1,20 m e acesso com 1,01 m", "escada de mezanino com menos de 20 pessoas (RT 11, 5.7.5.1, a)"),
    233: ("caso", None, "mostrar a divisão da planta que não está no SOL e perguntar", "a planta escreve divisão fora da ficha", "A00000893AF001 (gerador rotulado M-6) e A00050140AA001 (C-2 no lugar de C-1)",
          "gerador já cadastrado como risco específico; o motivo daquele CA é desconhecido"),
    234: ("modo", None, "listar número de equipamento repetido na mesma prancha", "a planta numera hidrante, alarme ou extintor", "A00000893AF001: dois alarmes nº 4 e dois hidrantes nº 3", "são prédios diferentes com numeração própria: dúvida, não erro"),
    235: ("modo", r"dist[âa]ncia[^.;]{0,40}percorr", "montar por pavimento: maior rota cotada, tem layout?, limite", "a CIA trata de distância a percorrer", "A00000893AF001: a rota sem layout não foi comparada",
          "o limite depende de layout, detecção, chuveiros e número de saídas (RT 11, Tabela 3 e notas)"),
    236: ("caso", None, "mostrar a norma invocada e perguntar", "a planta limita a população por norma de outro órgão", "A00049397AA001: limite do conselho de educação recusado", "a limitação vem de laudo deferido pelo CBMRS"),
    237: ("modo", None, "pôr a causa em item próprio, com \"ou apresentar fundamento do CBMRS\"", "a mesma justificativa recusada segura mais de um item", "A00049397AA001", "as exigências têm causas diferentes"),
    238: ("caso", r"\bGLP\b[^.;]{0,120}dist[âa]ncia|dist[âa]ncia[^.;]{0,120}\bGLP\b", "descrever de onde até onde vai a cota do GLP e perguntar se aceita o ponto de medida", "cota da central até abertura",
          "A00030638AB001: 1,54 m cotado e item reiterado", "a cota sai do ponto mais próximo da abertura"),
    239: ("caso", None, "perguntar em uma linha por que a correção não bastou", "o analista reitera item cujo desenho ou cota mudou", "A00030638AB001", "nada mudou no item"),
    240: ("caso", None, "avisar que \"distância entre acionadores\" não é a distância a percorrer", "a camada de alarme só tem distância entre acionadores", "A00016445AA002", "há também a distância máxima por área (RT 18, 8.2: 30 m)"),
    241: ("modo", None, "ver compartimento fechado por compartimento fechado se chega linha de percurso", "a CIA trata de cobertura de extintores", "A00016445AA002: muitas cotas boas e compartimento sem nenhuma", "planta sem compartimento fechado"),
    242: ("modo", None, "procurar tipo do sistema, volume da reserva e em que camada ela está", "a CIA trata de hidrantes ou reserva técnica", "A00016445AA002 (reservatório sem volume) e A00047872AA002 (reserva na camada errada)", "o texto pode ser desenho; notificar é do analista"),
    243: ("caso", None, "separar código da placa (S12, com dimensão) do número de ordem", "a sinalização numera cada placa", "A00016445AA002 (número de ordem exigido) e A00047932AB001 (número lido como código)", "não achei item que imponha o número de ordem: pergunta"),
    244: ("modo", r"escada\s+externa", "ver se a linha de percurso chega ao espaço livre exterior passando pela escada", "há escada externa na rota", "A00016445AA002", "a escada externa não faz parte da rota"),
    245: ("caso", None, "propor a população por compartimento igual no laudo, na planta e no memorial", "o laudo limita a população e a planta traz o cálculo padrão", "A00016445AA002", "a planta já escreve a população limitada"),
    246: ("modo", None, "decidir em duas partes: representou? o que representou atende?", "a CIA dizia \"não representado em planta\"", "A00016445AA002: cinco medidas aceitas só pelo texto", "o que não atende vira exigência nova, não REITERO"),
    247: ("caso", r"\brampa", "propor primeiro o detalhamento (largura, inclinação, localização, desnível)", "rampa nova sem inclinação escrita", "A00017743AB001 e A00049594AA001", "a Tabela L.1 (RT 05 Parte 1.1) pede esse detalhamento só nos grupos F e H"),
    248: ("caso", None, "mostrar duas saídas, REITERO ou FACT para a chefia, e perguntar", "o RT mantém a posição em ponto de interpretação da norma", "A00017743AB001: área \"desativada\"", "o RT só não respondeu: é REITERO comum"),
    249: ("modo", None, "recortar cada porta de saída dos dois lados e procurar cota de nível", "a CIA trata de patamar", "A00049887AA001: nenhum recorte mostrava o nível externo", "porta interna no mesmo nível (RT 11, 5.7.3.3.1)"),
    250: ("modo", None, "conferir a cor do caminhamento, além do trajeto", "a planta escreve distância em camada de medida", "A00047872AA002: linhas em cinza sem comentário", "símbolo e linha de chamada não são caminhamento (RTISOL, 6.3.6.1.2.3)"),
    251: ("modo", None, "conferir ponto a ponto: contenção, extintor portátil, extintor sobre rodas, demais medidas", "transformador a óleo ou subestação", "A00047872AA002: paredes e extintores não bastaram; A00031654AB001", "transformador a seco"),
    252: ("modo", None, "perguntar a altura da escada antes de aceitar 0,80 m", "escada de mezanino sem altura nos cortes", "A00032010AB002", "a altura está cotada, até 3,70 m, com menos de 20 pessoas (RT 11, 5.7.5.1, a)"),
    253: ("modo", None, "mostrar o símbolo novo e dizer se a prancha tem legenda no texto", "a CIA trata de central, painel ou acionador", "A00049670AA001: símbolo sem rótulo", "o rótulo identifica o equipamento; repetidor é recomendação (RT 18, 6.1.2)"),
    254: ("modo", None, "escrever a escala do carimbo de cada prancha, antes e depois, e avisar quando são diferentes", "a CIA fala em escala, cota ou área", "A00050151AA001 (1/50 e 1/100) e A00031654AB001", "o carimbo pode não corresponder ao desenho: medir"),
    255: ("modo", None, "montar edificação, altura da parede, 1,5 vez e distância cotada", "a CIA cita o B.17.9 da RT 22", "A00031654AB001: alturas estavam nos cortes", "a bomba não é a de incêndio"),
    256: ("modo", None, "comparar os equipamentos numerados, antes e depois", "a CIA trata de equipamento numerado", "A00031654AB001: acionadores de 12 para 17", "foi só renumeração"),
    257: ("modo", None, "olhar o desenho da escada do silo, não a nota", "a CIA trata de escada de silo ou de máquina", "A00031654AB001", "1,10 m não se aplica: escada de silo e de máquina segue a NR-12 (RT 22, B.6.5.1.2)"),
    258: ("modo", r"\bresgate\b", "dizer, pavimento por pavimento, se o espaço está no patamar, na antecâmara, no hall ou no lanço", "a CIA trata de área de resgate", "A00050079AA001: símbolo presente e lugar errado nos subsolos",
          "escada comum, dispensada pelo 5.7.7.1 da RT 11; hall pode ser antecâmara: perguntar"),
    259: ("modo", None, "abrir com uma pergunta só: a exclusão da área é aceita?", "a área do PPCI caiu entre as análises", "A00003646AB001", "a redução veio de erro de digitação corrigido"),
    260: ("modo", None, "agrupar os extintores vizinhos e listar as baterias", "a CIA trata de bateria de extintores ou risco alto", "A00050433AA001: três pares, só um foi visto", "dois extintores de tipos diferentes no mesmo ponto não são bateria (RT 14, 5.4.1.14)"),
    261: ("modo", None, "propor a compatibilização, dizendo o que contradiz o quê", "a cota ou o desenho novo contradiz nota que ficou", "A00049594AA001: cota de 5 m com a nota da passagem coberta", "o recorte não mostra o local: aí \"não dá para ver\""),
    262: ("caso", None, "ampliar cada marca \"INVIABILIDADE n\" e dizer se há desenho ou só círculo e nota", "a planta marca inviabilidade por círculo numerado", "A00043086AA001: só o círculo não foi aceito",
          "a inviabilidade não é de elemento que se desenha (rampa, degrau, vão)"),
    263: ("caso", None, "cruzar com o laudo antes de dar a rampa ou o desnível como resolvido", "a nota trocou \"rampa\" por \"desnível\"", "A00043086AA001: o laudo ainda descrevia o degrau", "o laudo novo também retirou o desnível"),
    264: ("caso", None, "montar inviabilidade, compensatória no laudo, aparece na planta?", "a CIA já pede uma compensatória em planta", "A00043086AA001: cobrou as fitas de todas", "não achei item que imponha toda compensatória em planta: pergunta"),
    265: ("caso", None, "no REITERO, cobrar só a representação e a compensatória", "o laudo deferido declara inviável a correção física", "A00043086AA001", "o laudo não cobre aquele ponto"),
    266: ("caso", None, "avisar \"possível aferição na escala errada\" e pedir nova medida", "a razão entre área aferida e escrita bate com o quadrado da razão entre escalas", "A00050151AA001: 919 e 230,04 m² (4 vezes)", "as pranchas têm a mesma escala; o aviso não decide o item"),
    267: ("caso", r"medi[çc][ãa]o|ferramenta de medi", "pedir ao analista o teste de medição por prancha (funciona ou não)", "a CIA reclama que o PDF não deixa medir", "A00046995AB001: PDF voltou igual e o pedido foi repetido", "característica igual é indício, não prova"),
    268: ("modo", r"assento|layout das mesas|mesas e cadeiras", "ver o compartimento inteiro e contar os lugares", "população por assentos e layout mudado", "A00005803AJ001: 226 pessoas sem conferir", "a população não sai de assento fixo (RT 11, Anexo A, Nota N)"),
    269: ("modo", None, "ver a planta de localização, antes e depois", "a CIA trata de corredor lateral, recuo ou pátio externo", "A00051665AA001: a edificação mudou de lugar no lote", "corredor interno"),
    270: ("caso", r"esclarec[^.;]{0,120}(?:caso|prever|se necess)", "decidir em duas partes: esclareceu? representou a solução?", "a CIA pediu esclarecer e, se preciso, prever", "A00009243AA003: altura do palco anotada, sem degrau nem rampa", "o esclarecimento afasta a necessidade"),
    271: ("caso", None, "comparar ocupação, área, altura e risco e propor a exigência, para o ok do analista", "a medida saiu do campo 4", "A00009243AA003: extintores saíram com os mesmos dados", "laudo ou recurso deferido afasta a medida, ou os dados mudaram"),
    272: ("caso", None, "listar a menor largura cotada na rota e perguntar se aceita", "entrou layout novo em depósito", "A00050271AA001: corredor de 1,04 m e CA sem motivo", "corredor entre prateleiras que não é rota de saída; não é precedente"),
}
ROTEIRO = [
    "Lições 194 a 272 (30/12/2026): cada linha traz o número da lição, e o contexto no fim diz quando ela vale, o caso de origem e quando não vale. Se a situação não for a deste processo, desconsiderar a lição.",
    "Antes de \"cumprida\": há achado seu sobre o mesmo assunto? O rótulo citado está mesmo no recorte indicado? A CIA dizia \"não representado\": representou e atende? (lições 213, 214 e 246).",
    "Item sem texto (\"Outros\" vazio) não é pendência nem cumprida: vira a pergunta \"o que era pedido aqui?\" (lição 201). Item que só dependia do cadastro da época, sem a ficha: \"não avaliável\" (lição 210).",
    "Quando a mesma causa ou a mesma dúvida segura vários itens, escrever uma vez e listar os itens que dependem dela (lições 237 e 259).",
]
NUM = re.compile(r"liç(?:ão|ões)\s+((?:\d{3}(?:,\s*|\s+e\s+)?)+)")
DIV = re.compile(r"(?<![\w.-])([A-M])\s?-\s?(\d{1,2})(?![\d\w]|[.,]\d)")
EQUIP = {"extintor": r"\bextintor|\bEXT\b|\bEX-?N|\d-?A\s*:\s*\d+-?B|\bPQS\b", "alarme": r"\balarme|acionador|\bAL-?N|\bAI-?\d|\bAM-?\d", "hidrante": r"\bhidrante|\bHD-?\d|\bponto\s+\d", "gás": r"central de g[áa]s|\bGN\b|\bGLP\b"}
PEDE = {"extintor": r"extintor", "alarme": r"alarme|acionador|\bcentral de alarme|painel repetidor", "hidrante": r"hidrante|mangotinho", "gás": r"central de (?:g[áa]s|GLP)|g[áa]s natural|\bGN\b"}
NUMERADO = re.compile(r"\b(EXTINTOR|EXT|EX|ALARME|ACIONADOR|AL|AM|AI|HIDRANTE|HD|PONTO)\b[\s.:-]*(?:MANUAL\s*)?(?:N\s*[º°o.]*\s*)?[\s.:-]*(\d{1,3})\b(?!\s*(?:m\b|[,.]\d|-?[AB]\s*:|x))", re.I)
NOME = {"EXTINTOR": "extintor", "EXT": "extintor", "EX": "extintor", "ALARME": "acionador", "ACIONADOR": "acionador", "AL": "acionador", "AM": "acionador", "AI": "acionador", "HIDRANTE": "hidrante", "HD": "hidrante", "PONTO": "hidrante"}
MAX_RECORTES = 14


def _l69():
    import licoes_69_100
    return licoes_69_100


def _c(t, n=60):
    return _l69()._curto(" ".join(t.replace("|", " ").split()), n)


def _n(t):
    return float(t.replace(".", "").replace(",", ".")) if "," in t else float(t)


class Recortes:
    """Teto de recortes da rodada, sem repetir a mesma região (lição 218)."""

    def __init__(self, destino, rel):
        self.destino, self.rel, self.feitos, self.n = destino, rel, [], 0

    def fazer(self, a, d, pg, cx, nome, dpi=130):
        if self.n >= MAX_RECORTES or any(f[0] == d and f[1] == pg and _cobre(f[2], cx) for f in self.feitos):
            return []
        r = [x for x in l139._antes_depois(a, d, pg, cx, self.destino, "%s_%02d" % (nome, self.n + 1), dpi) if x]
        if r:
            self.n += 1
            self.feitos.append((d, pg, cx))
        return r

    def ver(self, arqs):
        return l105._ver(arqs, self.rel)


def _cobre(f, c):
    ix, iy = min(f[2], c[2]) - max(f[0], c[0]), min(f[3], c[3]) - max(f[1], c[1])
    return ix > 0 and iy > 0 and ix * iy > 0.7 * (c[2] - c[0]) * (c[3] - c[1])


def _tipo(f):
    b = os.path.basename(f).lower()
    return next((t for t in ("corte", "implantacao", "localizacao") if t in b), "planta")


# ------------------------------------------------------------------ CIA e norma

def linhas_cia(cia_txt):
    L = []  # "Outros" sem texto: licoes_139_193.linhas_documentos (lições 166 e 201)
    ex = _l69().exigencias(cia_txt)
    if cia_txt and len(cia_txt) > 400 and not re.search(r"\d+\.\s*\w+|\n\s*-\s", ex):
        L.append("?? A CIA não lista nenhuma inconformidade no texto: ler no SOL antes de comparar (lição 209).")
    if re.search(r"n[ãa]o\s+(?:est[áa]|foi|foram|est[ãa]o)?\s*representad", ex, re.I):
        L.append("   A CIA dizia \"não representado\": decidir em duas partes, se representou e se o que representou atende (lição 246).")
    if re.search(r"B\.17\.9", ex):
        L.append("?? Item do B.17.9: ler as alturas nos cortes e montar edificação, altura da parede, 1,5 vez e distância cotada; se houver mais de um ambiente de bombas, perguntar qual é a de incêndio (lição 255).")
    if re.search(r"escada[^.;]{0,80}(?:silo|m[áa]quina|elevador de gr)|silo[^.;]{0,80}escada", ex, re.I):
        L.append("   Escada de silo ou de máquina: conferir no desenho; a largura segue a NR-12, não os 1,10 m (RT 22, B.6.5.1 e B.6.5.1.2) (lição 257).")
    return L


SEM_SENTIDO = set("dever deverao devera conforme item itens tabela anexo parte norma tecnica resolucao cbmrs quando sendo para pelo pela como mais entre todos todas edificacao edificacoes ppci planta baixa plantas representar apresentar atender ser estar "
                  "previsto prevista referente mesmo mesma outro outra onde qual projeto incendio".split())


def _raizes(t):
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
    return {w[:6] for w in re.findall(r"[a-z]{5,}", t) if w not in SEM_SENTIDO}


def linhas_assunto_do_item(cia_txt):
    """Item citado que trata de outro assunto (lição 206). Só acusa quando não há nenhuma palavra em comum e o item é o único da exigência."""
    l69, L = _l69(), []
    for par in re.split(r"\n\s*\n|\n\s*-\s", l69.exigencias(cia_txt)):
        cs = [c for c in l69.citacoes("seguintes inconformidades\n- " + par) if c[0] and c[2] == "item"]
        if len(cs) != 1 or len(par.split()) < 12:
            continue
        t = l69.texto_do_item(cs[0][0], cs[0][3]) or ""
        if len(t.split()) >= 12 and len(_raizes(t)) >= 6 and not (_raizes(t) & _raizes(par)):
            L.append("?? A exigência \"%s\" cita o item %s, que na base diz \"%s\": não têm palavra em comum. Conferir no PDF se o item é esse; não muda a decisão do item (lição 206)." % (_c(par, 90), cs[0][3], _c(t, 120)))
    return L[:3]


def citacoes_extras(cia_txt, antes, depois):
    """Itens a acrescentar ao normas-citadas.txt quando a CIA cita a norma sem o item que decide (lição 205). Todos conferidos no PDF."""
    ex, out = _l69().exigencias(cia_txt), []

    def se(p, *itens):
        if re.search(p, ex, re.I | re.S):
            out.extend(itens)
    se(r"Tabela\s+1\b.{0,80}(?:RT|T[ée]cnica)[^.;]{0,30}11|dados para o dimensionamento", *("População e saídas, item %s da RT CBMRS nº 11." % i for i in ("5.3.1", "5.3.2", "5.3.6")))
    se(r"dist[âa]ncia[^.;]{0,40}percorr", "Distância máxima a percorrer, item 5.5.2.1 e Tabela 3 da RT CBMRS nº 11.")
    se(r"\brampa", *("Rampas, item %s da RT CBMRS nº 11." % i for i in ("5.6.1", "5.6.2", "5.6.2.5", "5.6.3")))
    se(r"passagem coberta|isolamento de risco", "Afastamento, item 5.4.1 da RT CBMRS nº 04.", *("Passagem coberta, item 8.%d da RT CBMRS nº 04." % i for i in range(2, 9)))
    se(r"subesta[çc]|transformador|\btrafo|IT\s*(?:n[º°.]*\s*)?37", *("Subestação, item %s da IT nº 37." % i for i in ("4.4.1.1", "4.4.2.1", "4.4.5.4", "4.5.2")))
    se(r"escada[^.;]{0,80}silo|silo[^.;]{0,80}escada", "Escada, item B.6.5.1 e item B.6.5.1.2 da RT CBMRS nº 22.")
    return "".join("\n- " + x for x in dict.fromkeys(out))


# ------------------------------------------------------------------ ocupação, população, laudo

def _divs_sol(api):
    c = (api or {}).get("caracteristica") or {}
    out = set()
    for o in c.get("ocupacoes") or []:
        d = re.sub(r"\s", "", (o.get("cnae") or {}).get("divisao") or "")
        m = re.fullmatch(r"([A-M])-(\d+)a\1-(\d+)", d)  # o SOL grava depósito como "J-1aJ-4"
        out |= {"%s-%d" % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(3)) + 1)} if m else {d}
    return out - {""}


def linhas_divisoes(depois, api):
    sol, na = _divs_sol(api), collections.defaultdict(list)
    if not sol:
        return []
    for f in depois:
        for b in l139._desenho(f, DIV):
            if re.search(r"popula|pessoa|\bpop\b|[ÁA]rea|m²|ocupa|gerador|MJ", b[5], re.I):  # rótulo de ambiente, não nome de equipamento
                for g, n in DIV.findall(b[5]):
                    na["%s-%s" % (g, n)].append(_c(b[5], 50))
    fora = {k: v for k, v in na.items() if k not in sol and not (k.startswith("M") and int(k[2:]) > 8)}
    if not fora:
        return []
    return ["?? Divisão escrita na planta que não está nas ocupações do SOL (%s): %s. Perguntar ao analista; %s (lições 199 e 233)." % (
        ", ".join(sorted(sol)), "; ".join("%s em \"%s\"%s" % (k, v[0], " (mesmo grupo de uma do SOL)" if any(s[0] == k[0] for s in sol) else "") for k, v in sorted(fora.items())[:6]),
        "gerador cadastrado como risco específico não precisa ser ocupação M-6" if any(k == "M-6" for k in fora) else "pode ser digitação, subsidiária ou ocupação sem cadastro")]


def _chave(t):
    return re.sub(r"[^a-zà-ú]", "", re.split(r"[ÁA]rea|popula|\bpop\b|\d", t.replace("|", " "), maxsplit=1, flags=re.I)[0].lower())


def linhas_troca_de_uso(prs):
    """População que caiu porque o rótulo mudou de ocupação (lição 198)."""
    import populacao_rotulos as pr
    L = []
    for d, a in prs:
        if not a or _tipo(d) != "planta":
            continue
        lado = [{_chave(r["texto"]): r for r in pr.classificar(_l69().blocos(f)) if r["tipo"] == "compartimento" and len(_chave(r["texto"])) > 3} for f in (a, d)]
        for k in lado[0].keys() & lado[1].keys():
            x, y = lado[0][k], lado[1][k]
            u, w = (DIV.findall(z["texto"]) for z in (x, y))
            if u and w and u[0] != w[0] and x["valor"] != y["valor"]:
                L.append("?? \"%s\" passou de %s-%s com %d pessoas para %s-%s com %d. Perguntar se a troca de uso é aceita; não é erro de conta (lição 198)." % (_c(y["texto"], 40), *u[0], x["valor"], *w[0], y["valor"]))
    return L[:4]


def linhas_carga(cia_txt, prs, api):
    if not re.search(r"carga (?:de )?inc[êe]ndio|\bMJ\b|\bJ-\d|dep[óo]sito|ocupa[çc]", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for d, a in prs:
        t = [sorted({_c(b[5], 110) for b in _l69().blocos(f) if len(b[5].split()) <= 40 and not re.search(r"\bonde\b|somat|f[óo]rmula", b[5], re.I) and (re.search(r"\d\s*(?:\|\s*)?MJ\s*/", b[5], re.I) or (re.search(r"MJ\s*/", b[5], re.I) and re.search(r"\b\d{2,5}\b", b[5])))}) if f else [] for f in (a, d)]
        if t[1]:
            L.append("   Carga de incêndio escrita em %s: %s%s. No SOL: %s. Diferença é pergunta (lição 228)." % (
                _l69()._base(d), "; ".join("\"%s\"" % x for x in t[1][:4]), "; igual à anterior" if a and t[0] == t[1] else "; antes: " + "; ".join(t[0][:3]) if t[0] else "", ", ".join(sorted(_divs_sol(api))) or "?"))
    return L[:3]


def linhas_laudo(depois, api, eventos, cia_txt):
    import licoes_reanalise as lr
    tr, L = lr.trecho_compensatorias(api) or "", []
    txt = " ".join(l105._texto(f) for f in depois)
    if re.search(r"rede seca", tr, re.I):
        a = sorted({m.group(0) for m in re.finditer(r"rede seca|\bRS[ -]?\d+\b", txt, re.I)})
        L.append("?? O laudo promete rede seca, que é compensatória própria, não a medida hidrantes. No texto da planta: %s. Perguntar ao analista o que tem de aparecer (lição 203)." % (", ".join(a[:5]) or "nada escrito, procurar o símbolo"))
    cap = lambda t: sorted({(int(m.group(1)), m.group(0).upper().replace(" ", "")) for m in re.finditer(r"\b(\d{1,2})\s*-?\s*A\b(?=\s*[:;,. ]\s*\d{1,3}\s*-?\s*B|\W)", t)})  # noqa: E731
    lc = cap(" ".join(m.group(0) for m in re.finditer(r"extintor[^.]{0,200}", tr, re.I)))
    pc = cap(txt) if lc else []
    if lc and pc and {x[0] for x in lc} - {x[0] for x in pc}:
        L.append("?? Capacidade do extintor: laudo %s, planta %s. Mostrar ao analista (lição 202)." % (", ".join(x[1] for x in lc), ", ".join(x[1] for x in pc)))
    marcas = [(f, b) for f in depois for b in l139._desenho(f, re.compile(r"inviabilidade\s*(?:t[ée]cnica\s*)?(?:n?[º°.]*\s*)?\d", re.I), 12)]
    if marcas and re.search(r"inviabil|rampa|desn[íi]vel|degrau|compensat", _l69().exigencias(cia_txt), re.I):
        ns = sorted({re.search(r"\d+", re.split("inviabilidade", b[5], flags=re.I)[1]).group(0) for _f, b in marcas if re.search(r"\d", re.split("inviabilidade", b[5], flags=re.I)[1])}, key=int)
        L.append("?? A planta marca INVIABILIDADE %s. Em cada uma: há desenho do elemento ou só círculo e nota? A compensatória dela aparece? O laudo ainda descreve o ponto? (lições 262, 263 e 264)." % ", ".join(ns))
    return L


# ------------------------------------------------------------------ equipamentos

def _equipamentos(f):
    """{(tipo, número): [caixas]} dos equipamentos numerados no desenho."""
    out = collections.defaultdict(list)
    for b in l139._desenho(f, NUMERADO, 14):
        t = b[5].replace(" | ", " ")
        if re.search(r"dist[âa]ncia|m[áa]xim|percorr|total|quadro|legenda", t, re.I):
            continue
        for m in NUMERADO.finditer(t):
            if m.group(1).upper() == "PONTO" and not re.search(r"hidrante", t, re.I):
                continue
            out[(NOME[m.group(1).upper()], int(m.group(2)))].append(b)
    return out


def linhas_equipamentos(cia_txt, prs, R):
    ex, L = _l69().exigencias(cia_txt), []
    pede = [k for k, p in PEDE.items() if re.search(p, ex, re.I)]
    for d, a in prs:
        if _tipo(d) != "planta" or not pede:
            continue
        nd, na = _equipamentos(d), _equipamentos(a) if a else {}
        for t in ("extintor", "acionador", "hidrante"):
            quer = "alarme" if t == "acionador" else t
            if quer not in pede:
                continue
            s, v = sorted(n for k, n in nd if k == t), sorted(n for k, n in na if k == t)
            if s and a and s != v:
                L.append("   Numeração de %s em %s: antes %d, agora %d; entraram %s; saíram %s. Pode ser só renumeração (lição 256)." % (
                    t, _l69()._base(d), len(v), len(s), ", ".join(map(str, [x for x in s if x not in v][:20])) or "nenhum", ", ".join(map(str, [x for x in v if x not in s][:20])) or "nenhum"))
            rep = [(n, len(nd[(t, n)])) for n in s if len(nd[(t, n)]) > 1 and all(l139._dist(x, y) > 40 for i, x in enumerate(nd[(t, n)]) for y in nd[(t, n)][:i])]
            if rep and len(rep) <= max(3, len(s) // 3):  # quase tudo repetido é a mesma planta desenhada duas vezes
                L.append("?? Número repetido em %s, %s: %s. Se forem prédios ou pavimentos com numeração própria, desconsiderar (lição 234)." % (_l69()._base(d), t, ", ".join("nº %d (%d vezes)" % x for x in rep[:6])))
            if t == "extintor" and re.search(r"bateria|risco alto|5\.4\.1\.14", ex, re.I):
                bs, gr = [(n, b) for (k, n), c in nd.items() if k == t for b in c], []
                for n, b in bs:
                    g = next((g for g in gr if any(x[1][0] == b[0] and l139._dist(x[1], b) < 40 for x in g)), None)
                    g.append((n, b)) if g is not None else gr.append([(n, b)])
                gr = [sorted({n for n, _b in g}) for g in gr if len({n for n, _b in g}) > 1]
                if gr:
                    L.append("   Extintores agrupados em %s: %s. Tipo e distância até o acesso, conferir no recorte (RT 14, 5.4.1.14) (lição 260)." % (_l69()._base(d), "; ".join("nº " + " e ".join(map(str, g)) for g in gr[:8])))
        # um recorte por grupo de equipamentos vizinhos, na planta baixa
        for k in pede:
            bs = [b for b in l139._desenho(d, re.compile(EQUIP[k], re.I), 14) if not re.search(r"dist[âa]ncia m[áa]xima|quadro|legenda", b[5], re.I)]
            novos = [b for b in bs if not a or not any(x[5] == b[5] for x in _l69().blocos(a))] or bs
            grupos = []
            for b in sorted(novos, key=lambda b: (b[0], b[1])):
                g = next((g for g in grupos if g[0] == b[0] and max(g[3], b[3]) - min(g[1], b[1]) < 520 and max(g[4], b[4]) - min(g[2], b[2]) < 520), None)
                if g:
                    g[1:5] = [min(g[1], b[1]), min(g[2], b[2]), max(g[3], b[3]), max(g[4], b[4])]
                    g[5] += 1
                else:
                    grupos.append([b[0], *b[1:5], 1])
            arqs = [x for g in sorted(grupos, key=lambda g: -g[5])[:3] for x in R.fazer(a, d, g[0], [g[1] - 90, g[2] - 90, g[3] + 90, g[4] + 90], "equip")]
            if arqs:
                L.append("   Equipamentos (%s) em %s, %d rótulo(s)%s%s (lições 215 e 216)." % (k, _l69()._base(d), len(bs), ", os que mudaram primeiro" if novos is not bs else "", R.ver(arqs)))
    return L


def linhas_alarme(cia_txt, depois):
    ex, L = _l69().exigencias(cia_txt), []
    if not re.search(PEDE["alarme"], ex, re.I):
        return L
    for f in depois:
        t = l105._texto(f)
        if re.search(r"dist[âa]ncia\s+entre\s+(?:os\s+)?(?:AI|AM|acionador)", t, re.I) and not re.search(r"(?:dist[âa]ncia\s+(?:m[áa]xima|a\s+percorrer)|\bDMP\b|caminh)[^|\n]{0,60}(?:alarme|acionador|\bA[IM]\b)", t, re.I):
            L.append("?? %s escreve a distância entre acionadores e não achei a distância a percorrer até o acionador (RT 18, 8.2: do ponto mais afastado). Perguntar antes de dar como cumprida (lição 240)." % _l69()._base(f))
    if re.search(r"central|painel|repetidor", ex, re.I) and depois and not any(re.search(r"\blegenda\b|simbologia", l105._texto(f), re.I) for f in depois):
        L.append("   Nenhuma prancha tem \"legenda\" no texto: se o símbolo novo não tiver rótulo, perguntar ao analista com o recorte (central, painel repetidor ou avisador) (lição 253).")
    return L


def linhas_hidrante(cia_txt, depois):
    if not re.search(r"hidrante|mangotinho|reserva t[ée]cnica|\bRTI\b", _l69().exigencias(cia_txt), re.I) or not depois:
        return []
    import camadas as cm
    txt = " \n ".join(l105._texto(f) for f in depois)
    tipo = sorted({" ".join(m.group(0).split()) for m in re.finditer(r"\b(?:sistema\s+)?tipo\s*(?:[1-5]|I{1,3}|IV|V)\b", txt, re.I)})
    vol = sorted({" ".join(m.group(0).split()) for m in re.finditer(r"(?:reserva|reservat|RTI|hidrante|mangotinho)[^\n]{0,60}?\d[\d.,]*\s*(?:m³|m3|litros|L\b)", txt, re.I)})
    onde = []
    if cm.tem_pymupdf():
        for f in depois:
            for n, v in cm.ler_pdf(f)["por_camada"].items():
                m = re.search(r"[^·]{0,30}(?:total hidrante|reserva t[ée]cnica|\bRTI\b|bomba (?:de )?inc)[^·]{0,40}", v["texto"] or "", re.I)
                if n and m and not re.search(r"legenda|simbol|carimbo|selo", n, re.I):
                    onde.append("\"%s\" na camada \"%s\"%s" % (_c(m.group(0), 45), _c(n, 30), "" if re.search(r"hidrant|mangot|rti|reserva", n, re.I) else " (não é a de hidrantes)"))
    return ["%s Hidrantes. Tipo do sistema: %s. Volume da reserva: %s.%s Reservatório desenhado sem volume não basta para \"cumprida\" (lição 242)." % (
        "  " if tipo and vol else "??", ", ".join(tipo[:3]) or "não achei no texto", "; ".join(_c(v, 60) for v in vol[:3]) or "não achei no texto", " Onde está: " + "; ".join(onde[:4]) + "." if onde else "")]


def linhas_cor_do_caminho(depois):
    """Texto de distância escrito fora do vermelho nas camadas das medidas (lição 250)."""
    import camadas as cm
    fitz, L = cm.tem_pymupdf(), []
    for f in depois if fitz else []:
        fora = collections.Counter()
        for pag in fitz.open(f):
            for t in pag.get_texttrace():
                n = t.get("layer") or ""
                if re.search(r"alarme|hidrant|extintor", n, re.I):
                    s = "".join(chr(c[0]) for c in t.get("chars") or () if c[0] >= 32).strip()
                    if re.match(r"(?:D\s*=\s*)?\d{1,3}[,.]\d{1,2}\s*m\b|D\s*=\s*\d", s, re.I):
                        fora[(n, cm._vermelho(t.get("color")) if len(t.get("color") or ()) == 3 else False)] += 1
        r = [(n, q) for (n, v), q in fora.items() if not v and q >= 2]
        if r:
            L.append("?? Distância escrita fora do vermelho em %s: %s. Conferir também a linha (RTISOL, 6.3.6.1.2.3) (lição 250)." % (_l69()._base(f), "; ".join("%d na camada \"%s\"" % (q, _c(n, 40)) for n, q in r[:4])))
    return L


def linhas_trafo(cia_txt, depois):
    txt = " \n ".join(l105._texto(f) for f in depois)
    m = re.search(r"[^\n]{0,60}(?:trafo|transformador)[^\n]{0,80}", txt, re.I)
    oleo = re.search(r"(?:trafo|transformador)[^\n]{0,80}[óo]leo|[óo]leo (?:isolante|mineral)", txt, re.I)
    if not oleo and not re.search(r"subesta[çc]|\btrafo|transformador", _l69().exigencias(cia_txt), re.I):
        return []
    acha = lambda p: "escrito" if re.search(p, txt, re.I) else "não achei no texto"  # noqa: E731
    return ["?? Subestação ou transformador (\"%s\"). Contenção do líquido: %s; extintor sobre rodas: %s; parede com TRRF: %s. O que faltar vai ao analista com o limite lido no PDF (IT 37, 4.4.1.1, 4.4.2.1, 4.4.5.4, 4.5.2 e Tabela 3) (lição 251)." % (
        _c((m or oleo).group(0), 90) if m or oleo else "só na CIA", acha(r"conten[çc][ãa]o|bacia|caixa de reten"), acha(r"sobre rodas|carreta"), acha(r"TRRF|corta[- ]fogo"))]


# ------------------------------------------------------------------ viatura, cotas, escala, desenho

def linhas_viatura(cia_txt, prs, R):
    if not re.search(r"viatura", _l69().exigencias(cia_txt), re.I):
        return []
    import camadas as cm
    L, achou = [], []
    for d, a in prs:
        imp = _tipo(d) in ("implantacao", "localizacao")
        for b in _l69().blocos(d):
            t = b[5].replace(" | ", " ")
            if l139.fora_do_desenho(d, b[0], (b[1] + b[3]) / 2, (b[2] + b[4]) / 2) or re.search(r"\bGLP\b|extintor|\bPQS\b", t, re.I):
                continue
            if imp and re.search(r"\d\s*(?:kg|ton|t\b)|suporta|capacidade|eixos|\braio\b|(?<![\w])AV(?![\w.])\s*(?:-|$)|via p[úu]blica|viatura", t, re.I) or re.search(r"port[ãa]o|p[óo]rtico|cancela", t, re.I):
                viz = l139._perto(b, [o for o in _l69().blocos(d) if re.fullmatch(r"\d{1,2}[.,]\d{1,2}\s*m?", o[5].strip())], 40)
                achou.append((d, a, b, "\"%s\"%s" % (_c(t, 60), " com a cota %s ao lado" % viz[5].strip() if viz else "")))
        if cm.tem_pymupdf():
            for n, v in cm.ler_pdf(d)["por_camada"].items():
                if re.search(r"viatura", n, re.I) and (v["tracos"] or v["texto"]):
                    L.append("   Camada \"%s\" em %s: %d traços%s (lição 225)." % (_c(n, 40), _l69()._base(d), v["tracos"], ", texto \"%s\"" % _c(v["texto"], 80) if v["texto"] else ", sem texto"))
    if achou:
        arqs = [x for d, a, b, _t in achou[:3] for x in R.fazer(a, d, b[0], l105._em_volta(b, 170), "viatura")]
        L.append("?? Acesso de viaturas, escrito na implantação e nos portões da planta baixa: %s%s. Dizer se o símbolo está na via pública ou dentro do lote (lição 225)." % (
            "; ".join("%s: %s" % (_l69()._base(d), t) for d, _a, _b, t in achou[:8]), R.ver(arqs)))
    else:
        L.append("?? Acesso de viaturas: não achei peso, eixos, raio, \"AV\", portão nem cota escritos. Pode ser desenho: olhar a implantação, e não é REITERO por isso (lição 225).")
    return L


def linhas_cotas_novas(cia_txt, prs, R):
    """Cotas que entraram na prancha inteira, com o recorte em volta de cada uma (lições 207 e 208)."""
    ex, L = _l69().exigencias(cia_txt), []
    if not re.search(r"largura|\bcot[aá]|v[ãa]o|porta|escada|afastament|dist[âa]ncia|altura|corredor|rampa", ex, re.I):
        return L
    for d, a in prs:
        m = l139.mudou(a, d) if a and l105._hash(a) != l105._hash(d) else None
        if not m:
            continue
        novas = [w for w in m[0] if re.fullmatch(r"\d{1,2}[.,]\d{2}m?|[6-9]\d|[1-4]\d{2}", w[5]) and not l139.fora_do_desenho(d, 1, w[1], w[2])]
        if not novas or len(novas) > 40:
            if novas:
                L.append("   Entraram %d números com cara de cota em %s: demais para recortar um a um, ver a lista de mudanças (lição 208)." % (len(novas), _l69()._base(d)))
            continue
        gr = []
        for w in novas:
            g = next((g for g in gr if abs(g[0] - w[1]) < 260 and abs(g[1] - w[2]) < 260), None)
            gr.append([w[1], w[2], [w[5]]]) if g is None else g[2].append(w[5])
        arqs = [x for g in sorted(gr, key=lambda g: -len(g[2]))[:4] for x in R.fazer(a, d, 1, [g[0] - 230, g[1] - 230, g[0] + 290, g[1] + 290], "cota")]
        L.append("   Cotas ou medidas que entraram em %s: %s%s. Ver de onde até onde cada uma vai (lições 207 e 208)." % (_l69()._base(d), ", ".join(w[5] for w in novas[:20]), R.ver(arqs)))
    return L


def escalas(f):
    """Escalas escritas no carimbo ou nos títulos da prancha."""
    return sorted({int(m.group(1)) for m in re.finditer(r"\b1\s*[/:]\s*(\d{2,4})\b", " ".join(l105.texto_todo(f))) if 10 <= int(m.group(1)) <= 2000})


def linhas_escala(cia_txt, prs):
    ex, L = _l69().exigencias(cia_txt), []
    if not re.search(r"\bescala\b|aferi|\bmedi(?:u|[çc][ãa]o)|[áa]rea[^.;]{0,60}(?:diverg|diferen|confer|corresp)", ex, re.I):
        return L
    es = [(d, escalas(d), escalas(a) if a else None) for d, a in prs]
    if any(e for _d, e, _a in es):
        dif = len({tuple(e) for d, e, _a in es if e and _tipo(d) == "planta"}) > 1
        L.append("%s Escala escrita: %s.%s (lição 254)." % ("??" if dif else "  ", "; ".join("%s %s%s" % (_l69()._base(d), ", ".join("1/%d" % x for x in e) or "sem escala no texto", " (antes %s)" % ", ".join("1/%d" % x for x in a) if a and a != e else "")
                                                         for d, e, a in es), " As plantas baixas têm escalas diferentes: medir cada uma na sua" if dif else ""))
    todas = sorted({x for _d, e, _a in es for x in e})
    for par in re.split(r"\n\s*\n|\n\s*-\s", ex):
        v = sorted({_n(m) for m in re.findall(r"(\d{1,3}(?:\.\d{3})*(?:,\d+)?)\s*m²", par) if _n(m) > 5})
        for x, y in ((x, y) for i, x in enumerate(v) for y in v[i + 1:]) if re.search(r"aferi|medi", par, re.I) else ():
            for s, t in ((s, t) for i, s in enumerate(todas) for t in todas[i + 1:]):
                if abs(y / x / (t / s) ** 2 - 1) < 0.03:
                    L.append("?? As áreas %s e %s m² da CIA estão na razão %.2f, igual ao quadrado da razão entre 1/%d e 1/%d: possível aferição na escala errada. Medir de novo na escala do carimbo; não decide o item (lição 266)." % (l139._br(x), l139._br(y), y / x, s, t))
    return L[:3]


def linhas_grade(cia_txt, prs, R):
    """Prancha com quase todo o texto em desenho, ou ambiente da CIA que não aparece no texto: a planta baixa inteira, em quadros (lição 217)."""
    import licoes_reanalise as lr
    import palpite_local as pl
    ex = _l69().exigencias(cia_txt)
    plantas = [(d, a) for d, a in prs if _tipo(d) == "planta"]
    sa = _l69()._sa
    txt = sa(" ".join(l105._texto(f) for f, _a in prs)).lower()
    termos = [t for t in lr.ambientes_citados(ex) + [n for n, p in (("escada", r"\bescada"), ("sanitário", r"sanit[áa]ri|banheiro")) if re.search(p, ex, re.I)] if len(t) > 3 and not re.search(r"arquivo|separa", t, re.I) and sa(t).lower()[:6] not in txt]
    L = []
    for d, a in plantas:
        ws, tam = pl.palavras(d)
        if len(ws.get(1) or []) >= 60 and not termos:
            continue
        x0, y0, x1, y1 = l105.folha(d)
        nx, ny = (3, 2) if x1 - x0 >= y1 - y0 else (2, 3)
        lx, ly = (x1 - x0) / nx, (y1 - y0) / ny
        arqs = [x for j in range(ny) for i in range(nx) for x in R.fazer(None, d, 1, [max(x0, x0 + i * lx - 40), max(y0, y0 + j * ly - 40), min(x1, x0 + (i + 1) * lx + 40), min(y1, y0 + (j + 1) * ly + 40)], "quadro", 150)]
        if arqs:
            L.append("?? %s em %s: a prancha foi recortada em quadros%s. Procurar no desenho antes de escrever \"não dá para ver\" (lição 217)." % (
                "Não achei no texto: " + ", ".join(termos[:5]) if termos else "Quase todo o texto é desenho", _l69()._base(d), R.ver(arqs)))
        if len(L) >= 2:
            break
    return L


def linhas_lugar_citado(cia_txt, prs, R):
    """Saída citada pelo número e compartimento citado pela área, antes e depois (lição 215)."""
    ex, L = _l69().exigencias(cia_txt), []
    ns = sorted({int(n) for m in re.finditer(r"\bsa[íi]das?\s+(?:n[º°.]*\s*)?((?:\d{1,2}(?:\s*,\s*|\s+e\s+)?)+)", ex, re.I) for n in re.findall(r"\d+", m.group(1))})
    alvos = [("Saída %02d" % n, re.compile(r"\bsa[íi]da\s*(?:n[º°.]*\s*)?0?%d\b(?!\s*[.,]?\d)" % n, re.I)) for n in ns[:4]]
    alvos += [("área de %s m²" % v, re.compile(r"(?<![\d.,])" + re.escape(v) + r"(?!\d)")) for v in list(dict.fromkeys(re.findall(r"(\d{1,3}(?:\.\d{3})*,\d{2})\s*m²", ex)))[:4]]
    for nome, p in alvos:
        for d, a in prs:
            b = next(iter(l139._desenho(d, p)), None) if _tipo(d) == "planta" else None
            if b:
                arqs = R.fazer(a, d, b[0], l105._em_volta(b, 200), "lugar")
                if arqs:
                    L.append("   %s, em %s%s (lição 215)." % (nome, _l69()._base(d), R.ver(arqs)))
                break
    return L


def linhas_localizacao(cia_txt, prs, R):
    if not re.search(r"corredor lateral|corredor externo|\brecuo|p[áa]tio|[áa]rea externa", _l69().exigencias(cia_txt), re.I):
        return []
    L = []
    for d, a in prs:
        if _tipo(d) in ("implantacao", "localizacao") and a and l105._hash(a) != l105._hash(d):
            arqs = R.fazer(a, d, 1, l105.folha(d), "localizacao")
            if arqs:
                L.append("?? A implantação mudou%s. O corredor ou recuo do item ainda existe na posição nova? (lição 269)." % R.ver(arqs))
    return L


# ------------------------------------------------------------------ cadastro e documentos

def _area(api):
    c = (api or {}).get("caracteristica") or {}
    return next((float(c[k]) for k in ("areaTotalEdificada", "areaConstruida", "areaTotal", "areaEdificacao") if c.get(k)), None)


def linhas_cadastro(anterior, api):
    if not anterior or not api:
        return []
    L, (x, y) = [], (_area(anterior), _area(api))
    if x and y and y < 0.95 * x:
        L.append("?? A área do PPCI caiu de %s para %s m². Abrir com uma pergunta só: a exclusão do restante é aceita? E listar os itens que dependem dela (lição 259)." % (l139._br(x), l139._br(y)))
    med = lambda p: {((m.get("tipo") or {}).get("nome") or "").strip() for m in ((p.get("especSeguranca") or {}).get("medidas") or [])} - {""}  # noqa: E731
    sairam = sorted(med(anterior) - med(api))
    if sairam and med(api):
        ca, cb = anterior.get("caracteristica") or {}, api.get("caracteristica") or {}
        chaves = [k for k in ca if re.search(r"area|altura|risco", k, re.I) and isinstance(ca[k], (int, float, str))]
        iguais = _divs_sol(anterior) == _divs_sol(api) and all(ca.get(k) == cb.get(k) for k in chaves)
        L.append("?? Saiu do campo 4: %s. %s (lição 271)." % ("; ".join(sairam[:5]), "Ocupação, área, altura e risco continuam iguais: se nenhum laudo ou recurso afasta a medida, propor a exigência, para o ok do analista" if iguais
                                                             else "Os dados da edificação também mudaram: refazer a tabela antes"))
    return L


def linhas_campo_do_documento(cia_txt, api):
    """De que campo do SOL veio cada ART ou documento do RT, com a data que aparece no nome (lição 220)."""
    if not re.search(r"\bART\b|\bRRT\b|termo|Anexo\s+.?D|documento|procura[çc]", _l69().exigencias(cia_txt)):
        return []
    import licoes_46_67 as l46
    arqs, _ok = l46.arquivos_do_processo(api)
    tem = [(t, i, n) for t, i, n, *_r in arqs if re.search(r"ART|RRT|documento|procura", t)]
    data = lambda n: next(iter(re.findall(r"\d{2}[-_.]\d{2}[-_.]\d{2,4}|20\d{2}[-_.]?\d{2}[-_.]?\d{2}", n or "")), None)  # noqa: E731
    return ["   Campo do SOL de cada documento: %s. Documento do RT não é a ART: conferir o arquivo certo (lição 220)." % "; ".join(
        "%s %s%s" % (t, i, " (nome traz %s, só pista)" % data(n) if data(n) else "") for t, i, n in tem[:10])] if len(tem) > 1 else []


def linhas_descricao_art(cia_txt, pasta):
    """Trecho da atividade técnica da ART mais recente que tenha texto (lição 223). Só o serviço: sem contratante, endereço nem documento."""
    if not pasta or not re.search(r"(?:ART|RRT)[^;]{0,200}(?:descri[çc]|atividade|servi[çc]o)|(?:descri[çc]|atividade|servi[çc]o)[^;]{0,120}(?:ART|RRT)\b", _l69().exigencias(cia_txt), re.S):
        return []
    import licoes_reanalise as lr
    fs = [os.path.join(r, f) for r, _d, x in os.walk(pasta) for f in x if f.lower().endswith(".pdf") and re.search(r"art|rrt|doc", f, re.I) and not re.search(r"parte|corte|planta", f, re.I)]
    for f in sorted(fs, key=lambda f: [int(n) for n in re.findall(r"\d{5,}", os.path.basename(f))] or [0], reverse=True):
        t = lr.texto_pdf(f)
        m = re.search(r"(?:Atividade T[ée]cnica|Descri[çc][ãa]o da (?:Obra|Atividade)[^\n]*)\s*\n(.{20,900}?)(?:\n\s*(?:Observa|Declara|Assinatura|Valor|Local|ENTIDADE|\d\.\s))", t, re.S | re.I)
        if m:
            s = re.sub(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}|\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}", "[documento]", m.group(1))
            s = "\n".join(x for x in s.splitlines() if not re.search(r"contratante|propriet|\brua\b|avenida|endere|CEP|nome", x, re.I))
            return ["   Serviço descrito na ART/RRT %s: \"%s\" (lição 223)." % (os.path.basename(f), _c(s, 500))]
    return ["?? Descrição do serviço da ART/RRT não lida (imagem ou formato desconhecido): abrir o arquivo (lição 223)."] if fs else []


def linhas_ocr(cia_txt, api, pasta):
    """ART/RRT e procuração em imagem, lidas pelo Tesseract da máquina: só confere, não confere ou ilegível (lição 221, 30/12/2026)."""
    import licoes_reanalise as lr
    import ocr_local
    ex, l69 = _l69().exigencias(cia_txt), _l69()
    alvos = [("ART/RRT", i, None) for n, i, _d in l69.documentos_citados(cia_txt, api) if n == "ART/RRT" and i]
    if re.search(r"procura[çc]", ex, re.I):
        alvos += [(rot, i, env) for rot, i, env, tipo in l139.envolvidos(api) if tipo == "procuração"]
    L = []
    for rot, i, env in alvos[:5]:
        arq = l69._doc_local(pasta, i)
        if not arq or l139._tipo_arquivo(arq) != "PDF" or len(lr.texto_pdf(arq).split()) >= 15 or not ocr_local.tem():
            continue
        try:
            r = ocr_local.procuracao(arq, env) if env is not None else ocr_local.art(arq, api)
        except Exception as e:  # noqa: BLE001 — só o tipo do erro: a mensagem pode trazer texto do documento
            L.append("?? %s (arquivo %d): a leitura da imagem falhou (%s): abrir o arquivo (lição 221)." % (rot, i, type(e).__name__))
            continue
        falta = [k for k, v in r.items() if v != ocr_local.SIM]
        L.append("%s %s (arquivo %d), imagem lida por OCR: %s. Leitura de máquina, não decide o item%s (lição 221)." % (
            "??" if falta else "  ", rot, i, "; ".join("%s: %s" % kv for kv in r.items()),
            ": abrir o arquivo e responder: %s?" % "; ".join(falta) if falta else ""))
    return L


# ------------------------------------------------------------------ saída

def contextos(cia_txt, L):
    ex = _l69().exigencias(cia_txt)
    saiu = {int(n) for x in L for m in NUM.finditer(x) for n in re.findall(r"\d{3}", m.group(1))}
    ns = [n for n, v in LICOES.items() if n in saiu or (v[1] and re.search(v[1], ex, re.I))]
    if not ns:
        return []
    return ["   Contexto das lições 194 a 272 que apareceram aqui (se a situação não for a do processo, desconsiderar):"] + [
        "%s lição %d, %s: %s. Vale quando: %s. Origem: %s. Não vale quando: %s." % (
            "??" if LICOES[n][1] and n not in saiu else "  ", n, "aviso de caso" if LICOES[n][0] == "caso" else "modo de conferir", *LICOES[n][2:]) for n in ns]


def linhas(cia_txt, antes, depois, api, anterior, destino, rel=lambda a: a, eventos=(), pasta=None):
    """Todas as linhas das lições 194 a 272, com o contexto das que apareceram. Cada bloco falha sozinho."""
    api, L, R = api or {}, [], Recortes(destino, rel)
    try:
        prs = l105.pares(antes, depois)
    except Exception as e:  # noqa: BLE001
        return ["?? As conferências das lições 194 a 272 falharam ao abrir as pranchas (%s): seguir o roteiro." % e]
    partes = (("texto da CIA", lambda: linhas_cia(cia_txt)),
              ("assunto do item", lambda: linhas_assunto_do_item(cia_txt)),
              ("cadastro", lambda: linhas_cadastro(anterior, api)),
              ("documentos", lambda: linhas_campo_do_documento(cia_txt, api)),
              ("leitura de documento em imagem", lambda: linhas_ocr(cia_txt, api, pasta)),
              ("descrição da ART", lambda: linhas_descricao_art(cia_txt, pasta)),
              ("divisões", lambda: linhas_divisoes(depois, api)),
              ("troca de uso", lambda: linhas_troca_de_uso(prs)),
              ("carga de incêndio", lambda: linhas_carga(cia_txt, prs, api)),
              ("laudo", lambda: linhas_laudo(depois, api, eventos, cia_txt)),
              ("cotas novas", lambda: linhas_cotas_novas(cia_txt, prs, R)),
              ("lugar citado", lambda: linhas_lugar_citado(cia_txt, prs, R)),
              ("viatura", lambda: linhas_viatura(cia_txt, prs, R)),
              ("equipamentos", lambda: linhas_equipamentos(cia_txt, prs, R)),
              ("alarme", lambda: linhas_alarme(cia_txt, depois)),
              ("hidrantes", lambda: linhas_hidrante(cia_txt, depois)),
              ("cor do caminho", lambda: linhas_cor_do_caminho(depois)),
              ("transformador", lambda: linhas_trafo(cia_txt, depois)),
              ("escala", lambda: linhas_escala(cia_txt, prs)),
              ("localização", lambda: linhas_localizacao(cia_txt, prs, R)),
              ("planta em quadros", lambda: linhas_grade(cia_txt, prs, R)))
    for nome, f in partes:
        try:
            L += f()
        except Exception as e:  # noqa: BLE001 — uma conferência não derruba as outras
            L.append("?? A conferência \"%s\" (lições 194 a 272) falhou (%s): seguir o roteiro." % (nome, e))
    return L + contextos(cia_txt, L)
