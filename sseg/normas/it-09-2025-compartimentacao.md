---
name: it-09-2025-compartimentacao
description: IT 09/2025 do CBPMESP — Compartimentação horizontal e compartimentação vertical. Norma do RS por remissão da RT 01/2024, 4.3.1 + Tabela 2, item 2; em vigor no CBMRS desde 01/07/2025. Anexo B (área máxima de compartimentação por divisão e altura) transcrito e conferido na imagem; afastamento entre aberturas (4.2.5 a 4.2.11, Tabela 1), TRRF mínimo 60 min (4.4.1, 5.4.1), unidades autônomas (4.5.1 a 4.5.3), fachadas (5.2.1), átrios (5.3.7, Tabela 2), interligação de até 3 pavimentos (5.5.1), portas de enrolar (6).
sources: [claude-code]
---

# IT 09/2025 (CBPMESP) — Compartimentação horizontal e compartimentação vertical

✅ **Íntegra lida no PDF oficial** (`normas/pdf/IT09.pdf`, 19 p.). O Átila baixou o arquivo da página Instruções Técnicas do site do CBMRS (`25170826-it-09-25-compartimentacao-horizontal-e-compartimentacao-vertical.pdf`), e ele foi incorporado em 03/12/2026.
- **Págs. 2 a 10:** corpo em duas colunas. Ler com `pdftotext` **sem** `-layout`. Mesmo assim a ordem sai trocada, então localizar pelo número do item.
- **Págs. 11 a 16:** figuras A1 a A10.
- **Pág. 17:** Anexo B.
- **Págs. 18 e 19:** Anexos C e D (informativos).

Conversão verificada em `normas/base/IT09.md` (ver "Conversão"). Ver [[00-indice-normativo]] e [[rt-01-2024-diretrizes-basicas]].

## Identificação e vigência no RS

- **Instrução Técnica n.º 09/2025** do Corpo de Bombeiros da PMESP: "Compartimentação horizontal e compartimentação vertical". Na pág. 1: "Atualizada pela Portaria nº CCB 003/800/25 publicada no Diário Oficial do Estado, de 20 de março de 2025".
- **Por que vale no RS:** pela **RT 01/2024, item 4.3.1 + Tabela 2, item 2**. A medida Compartimentação Horizontal e Vertical segue a IT 09 "em sua edição mais recente", até haver RT CBMRS específica.
  - A incorporação é por citação: a IT 09 é **a norma da medida**, não referência subsidiária.
  - A nota da Tabela 2 diz que a compartimentação como medida obrigatória não se destina à isenção de outras medidas.
- **Edição pela data de protocolo:** a IT 09/2025 está na lista do CBMRS "em vigor a contar de 1º de julho de 2025". PPCI protocolado para 1ª análise **antes de 01/07/2025** pode estar sob a edição anterior (IT 09/2019), que **não está** no projeto.
- **Onde ela aparece no RS:**
  - na linha "Compartimentação Horizontal" e na linha "Compartimentação Vertical" das tabelas de exigências do Decreto 51.803 (Tabela 5, 6A a 6M);
  - nas Tabelas 6 da RT 05 Parte 7 (existentes);
  - como alternativa aos chuveiros nas câmaras frigoríficas (RT 31/2025, 5.1.3.1; [[rt-31-2025-camaras-frigorificas]]).
- **Quando a IT 09 se refere ao "Regulamento de Segurança contra Incêndio" de SP** (nota "a" do Anexo B, 4.5.5 e 5.3.7.1), no RS valem as **tabelas e notas do Decreto 51.803**. Isso inclui as notas "pode ser substituída por sistema de chuveiros automáticos / controle de fumaça, exceto para as compartimentações das fachadas e selagens dos shafts…" (ver `scripts/dados/tabelas_conferidas.json`).
- **Altura:** os tipos I a VI do Anexo B são **os mesmos da Tabela 2 do Decreto 51.803**:
  - I: térrea;
  - II: H ≤ 6 m;
  - III: 6 < H ≤ 12 m;
  - IV: 12 < H ≤ 23 m;
  - V: 23 < H ≤ 30 m;
  - VI: acima de 30 m.

  No RS a altura é a da RT 02/2014, item 4.20 (percurso até a saída; trava de erro nº 1).

## 1 a 3 — Objetivo, aplicação, definições (pág. 2)

- **2.1** "Esta Instrução Técnica (IT) aplica-se a todas as edificações onde são exigidas a compartimentação horizontal e/ou compartimentação vertical."
- **3.1** As definições são as da IT 03 do CBPMESP e do Regulamento de SP. No RS, conferir antes a RT 02/2014 (trava nº 4).

## 4 — Compartimentação horizontal

### 4.1 Área máxima e composição (pág. 2)

- **4.1.1** "Sempre que houver exigência de compartimentação horizontal (de áreas) deve-se restringir as áreas dos compartimentos, de acordo com o Anexo B 'Tabela de área máxima de compartimentação'."
- **4.1.2** "Para o atendimento da área máxima de compartimentação, conforme o Anexo B desta IT, deve-se levar em consideração a área de todos os pavimentos e mezaninos interligados com o pavimento considerado no cálculo."
- **4.1.3** Elementos:
  - a. paredes corta-fogo (EI);
  - b. portas corta-fogo (EI);
  - c. vedadores corta-fogo (EI);
  - d. registros corta-fogo (EI) (dampers);
  - e. selagem (EI);
  - f. dispositivos automatizados de enrolar (EI);
  - g. afastamento horizontal entre aberturas.
- **4.1.4** Qualquer material pode ser usado (alvenaria, gesso acartonado, vidro…), "desde que a medida de proteção seja testada e aprovada em seu conjunto". Precisa atender a resistência mecânica, estanqueidade e isolamento térmico.
- **4.1.5** A solução empregada deve constar no Memorial Básico de Construção (Anexo I da IT 01).
- **4.1.7** "As medidas de segurança contra incêndio, tais como sistema de hidrantes e extintores, dimensionadas para uma determinada área compartimentada não podem oferecer cobertura a outra área compartimentada, mesmo que adjacente."

### 4.2 Características de construção (págs. 2–3)

- **4.2.1** A parede EI vai do piso ao teto. Deve estar vinculada à estrutura, com selagem das juntas conforme a NBR 16944.
- **4.2.2** Com cobertura combustível, a parede sobe **no mínimo 1 m acima da linha de cobertura**. **4.2.3:** telhas combustíveis afastadas **pelo menos 2 m** da parede dispensam esse prolongamento (Figura 1).
- **4.2.4** Telhas translúcidas combustíveis não podem ser instaladas de modo contínuo. Exigências:
  - a. intercalar a cada 10 m lineares com no mínimo 2 m lineares de telhas incombustíveis;
  - b. manter no mínimo 2 m de outras telhas translúcidas combustíveis, na perpendicular.
- **4.2.5** "As aberturas situadas na mesma fachada, em lados opostos de uma parede de compartimentação, devem ser afastadas no mínimo 2 m entre si, por trecho de parede, com TRRF exigido para a edificação, conforme parâmetros da IT 08 (Figura A1)."
  - **4.2.6:** abertura em área fria: 0,90 m.
  - **4.2.7:** o afastamento pode ser trocado por um prolongamento externo da parede de no mínimo 0,90 m.
- **4.2.8** Aberturas em **fachadas ortogonais** de compartimentos distintos: **4 m** na projeção horizontal (Figura 3).
  - **4.2.8.1:** medir entre as aberturas mais próximas, independente do pavimento.
  - **4.2.8.2:** banheiro, vestiário, sauna e piscina: 2 m.
- **4.2.9** Aberturas em **fachadas paralelas**: conforme a **Tabela 1**, a seguir.
- **4.2.10** As distâncias de 4.2.8 e 4.2.9 **caem pela metade** com proteção para-chama (E). **4.2.11:** podem ser **suprimidas** com proteção corta-fogo (EI). Nos dois casos, nas condições do 4.4.2.
- **4.2.12** A parede não pode colapsar se a cobertura do lado afetado ruir. **4.2.13:** parede sem função estrutural deve ter a resistência comprovada pela NBR 10636.
- **4.2.14** "A compartimentação horizontal deve ser compatibilizada com o atendimento da IT 11, quanto às distâncias máximas a serem percorridas, de forma que cada área compartimentada seja dotada de no mínimo uma saída para local de segurança." No RS, saídas são a RT 11 Parte 01.

**Tabela 1 — Afastamento entre fachadas paralelas** (pág. 3, conferida na imagem)

| % de abertura de toda a fachada | Até 20 | 21–30 | 31–40 | 41–50 | 51–60 | 61–70 | Acima de 70 |
|---|---|---|---|---|---|---|---|
| Distância "d" (m) | 4 | 5 | 6 | 7 | 8 | 9 | 10 |

Notas da Tabela 1:
1. A % é a soma das aberturas dividida pela área total de fachada **das duas edificações**.
2. A distância vale entre as aberturas mais próximas na projeção horizontal, independente do pavimento.
3. Banheiros, vestiários, saunas e piscinas: 2 m.

### 4.3 Proteção das aberturas nas paredes de compartimentação (págs. 3–5)

- **4.3.1** As aberturas são protegidas por elementos EI, nas condições do 4.4.2.
- **4.3.2** São aceitos visores fixos EW ou EI até **20 % da área da parede**. **4.3.3:** o envidraçado tem o mesmo TRRF da parede e precisa de certificação.
- **4.3.4 Portas:**
  - PCF (EI) conforme **NBR 11742** (saída de emergência) e **NBR 11711** (ambientes comerciais, industriais e depósitos), pelo 4.3.4.2.
  - **4.3.4.4:** porta de aço de enrolar EI é aceita só em comércio, indústria e depósito, com as dimensões da NBR 11711 e o item 6.2.
  - **4.3.4.5:** se a abertura é rota de saída e tem porta NBR 11711 ou de enrolar, instala-se **também** porta NBR 11742.
- **4.3.5 Vedadores** (passagem só de materiais):
  - seguem a NBR 11711;
  - fora de indústria e depósito, o fechamento é comandado por detecção conforme a NBR 17240 (4.3.5.4);
  - **4.3.5.6:** se há obstáculo (ex.: esteira), cabe cortina d'água em abertura até 1,5 m², conforme a IT 23, com hidrante de acionamento automático.
- **4.3.6 Selagem:** passagens de instalações seladas EI conforme a NBR 16944. Tubo plástico com diâmetro interno **> 40 mm** exige selagem que feche o furo (4.3.6.3).
- **4.3.7 Dampers:**
  - duto que atravessa a parede leva registro EI conforme a NBR 17136, com fusível térmico ou detecção;
  - fora de indústria e depósito, o comando é por detecção (4.3.7.4);
  - a falha deve deixar o registro na posição fechada (4.3.7.6);
  - sem registro, o duto é protegido em toda a extensão (4.3.7.7).

### 4.4 Resistência ao fogo (pág. 5)

- **4.4.1** "As áreas de compartimentação horizontal devem ser separadas por paredes de compartimentação que atendam aos tempos requeridos de resistência ao fogo (TRRF), conforme IT 08, não podendo ser inferior a 60 minutos (EI-60)."
- **4.4.2** "Os elementos de proteção das aberturas existentes nas paredes corta-fogo (EI) de compartimentação podem apresentar TRRF de 30 min menor que a resistência das paredes de compartimentação, porém nunca inferior a 60 min."

### 4.5 Condições especiais (pág. 5)

- **4.5.1** "As paredes divisórias entre unidades autônomas e entre unidades e as áreas comuns, para as ocupações dos Grupos A (Divisões A-2 e A-3), B, e H (Divisões H-2 e H-3), devem possuir TRRF mínimo de 60 min (EI-60), independente do TRRF da edificação e das possíveis isenções."
- **4.5.2** As portas das unidades autônomas para corredor e hall nas B-1, B-2, H-2 e H-3, **exceto em edificação térrea**, são resistentes ao fogo (30 min).
- **4.5.3** "Dispensam-se as exigências dos itens 4.5.1 e 4.5.2 para as edificações com sistema de chuveiros automáticos."
- **4.5.4** Contam como unidades autônomas: apartamentos, quartos de hotel, motel e flat, enfermarias e quartos de hospital, e assemelhados.
- **4.5.5** Subsolo ocupado segue a Tabela 7 do Regulamento de SP. No RS: a **Tabela 7 do Decreto 51.803**.
- **4.5.6** Estrutura de madeira: IT 08/25 Parte 2.
- **4.5.7** "As escadas e rampas destinadas à circulação de pessoas provenientes dos subsolos das edificações devem ser compartimentadas com PCF P-90 (EI-90) em relação aos demais pisos contíguos, independente da área máxima compartimentada." O 5.5.3 repete a regra.
- **4.5.8 e 4.5.9** Sem relatório de ensaio, valem o Anexo C (alvenaria) e o Anexo D (drywall).
- **4.5.10** Drywall acima de **6,5 m** de altura exige:
  - a. atestado do fabricante com a altura limite, a tipologia e o TRRF;
  - b. o documento de responsabilidade técnica do instalador.

## 5 — Compartimentação vertical

### 5.1 Área máxima e composição (pág. 5)

- **5.1.1** "A inexistência ou a simples quebra da compartimentação vertical, por qualquer meio, implica na somatória das áreas dos pavimentos, para fins de cálculo da área máxima compartimentada, de acordo com o anexo 'B' desta IT."
- **5.1.2** Elementos:
  - a. entrepisos EI;
  - b. escadas enclausuradas (parede e PCF);
  - c. poços de elevador e monta-carga;
  - d. selagem;
  - e. dampers;
  - f. vedadores;
  - g. separação vertical entre pavimentos consecutivos;
  - h. selagem perimetral;
  - i. dispositivos de enrolar.
- **5.1.4** A solução deve constar no memorial básico de construção.

### 5.2.1 Fachadas (págs. 5–6)

- **5.2.1.1** Elemento com o TRRF da IT 08 separando as aberturas de pavimentos consecutivos: viga ou parapeito (anteparo vertical) ou prolongamento do entrepiso (anteparo horizontal).
- **5.2.1.2** Anteparo vertical: **altura mínima de 1,2 m** entre as aberturas (Figura A2).
- **5.2.1.3** Anteparo horizontal: **no mínimo 0,90 m** além do alinhamento da fachada (Figura A3).
- **5.2.1.4** **Residencial A-2:** os anteparos vertical e horizontal podem ser somados, inclusive sacadas, varandas, balcões e terraços, até o mínimo de 1,20 m. Condições:
  - os anteparos ficam expostos ao exterior;
  - a sacada é separada dos ambientes internos por portas e janelas;
  - a sacada é aberta para o exterior;
  - o acabamento da sacada é incombustível.

  **5.2.1.5:** pode haver fechamento com vidro, desde que os anteparos fiquem expostos e a sacada não se una à sala (Figuras A6 a A9).
- **5.2.1.8 a 5.2.1.10:**
  - caixilhos incombustíveis (ISO 1182), salvo o vidro laminado;
  - vidros conforme a NBR 7199;
  - revestimento de fachada conforme a IT 10. No RS: a RT CBMRS 09 (CMAR).
- **5.2.1.11** Fachada-cortina:
  - se ela não for EI (NBR 14925), anteparos EI atrás da fachada conforme o 5.2.1.1;
  - selos EI em todo o perímetro;
  - os itens 5.2.1.8 e 5.2.1.9.

### 5.2.2 a 5.3 Interior e aberturas nos entrepisos (págs. 6–9)

- **5.2.2.1** As aberturas só para ventilação de aparelhos a gás não contam como quebra de compartimentação vertical (ITs 28 e 29).
- **5.2.2.4** A resistência do entrepiso é comprovada por ensaio (NBR 5628) ou por dimensionamento conforme norma.
- **5.3.1 Escadas** enclausuradas com parede de compartimentação e PCF:
  - parede conforme a NBR 10636;
  - PCF conforme a NBR 11742, incombustível;
  - porta mantida aberta só com retenção que solta por detecção no hall (5.3.1.4);
  - a falha fecha a porta (5.3.1.5);
  - o estado da porta é indicado na central (5.3.1.6).
- **5.3.2 Elevadores:**
  - portas de andar **E-30**;
  - ou hall enclausurado com parede e PCF (5.3.2.4);
  - ou dispositivo de enrolar E (5.3.2.5).
- **5.3.3 Monta-cargas:** mesma regra, com portas E-30.
- **5.3.4 Prumadas de instalações:**
  - selagem EI conforme a NBR 16944;
  - tubo plástico com diâmetro > 40 mm com proteção especial;
  - **d.** os selos podem ser trocados por paredes de compartimentação cegas, do piso ao teto.
- **5.3.5 e 5.3.6** Dutos e aberturas de materiais nos entrepisos: registro ou proteção integral, e vedadores.
- **5.3.7 Átrios:**
  - **5.3.7.1** "A falta de compartimentação vertical proveniente de átrios cobertos pode ser solucionada por medidas de proteções alternativas (sistemas de chuveiros automáticos, detecção de fumaça e controle de fumaça), de acordo com o previsto nas Tabelas do Regulamento de Segurança contra Incêndio." No RS: as notas das Tabelas 6 do Decreto.
  - **5.3.7.2:** átrio coberto em edificação **acima de 90 m** é protegido por elemento para-chama (E).
  - **5.3.7.3:** átrio descoberto precisa do 5.2.1 e das dimensões da **Tabela 2**.
  - **5.3.7.4:** com aberturas protegidas por elemento E, a Tabela 2 é dispensada.
- **5.3.8** Prumada totalmente enclausurada com paredes de compartimentação dispensa a selagem interna; as derivações continuam seladas.
- **5.3.9** Prumadas de ventilação permanente de banheiros, lareiras e churrasqueiras:
  - material incombustível;
  - uma única área de compartimentação horizontal por prumada, ou um registro EI em cada derivação;
  - a prumada é compartimentada das demais áreas.

**Tabela 2 — Dimensões mínimas para átrios descobertos, diâmetro "d" em metros** (pág. 8, conferida na imagem)

| % de abertura das faces laterais | até 30 m | 30 a 60 m | 60 a 90 m | 90 a 120 m |
|---|---|---|---|---|
| Até 20 | 6 | 7 | 8 | 9 |
| 21 a 30 | 7 | 8 | 9 | 11 |
| 31 a 40 | 8 | 9 | 10 | 13 |
| 41 a 50 | 9 | 10 | 12 | 15 |
| 51 a 60 | 10 | 11 | 14 | 18 |
| 61 a 70 | 11 | 13 | 16 | 21 |
| Acima de 70 | 12 | 15 | 20 | 25 |

Notas da Tabela 2:
1. A % é a soma das aberturas das faces laterais dividida pela área total das faces.
2. "d" é o diâmetro do cilindro reto que cabe em toda a altura do átrio.
3. Em poço de ventilação e iluminação de cozinha, banheiro, vestiário e área de serviço, o desconto pode ser de até 70 %.
4. Acima de 120 m: Comissão Técnica.

### 5.4 Resistência ao fogo (pág. 9)

- **5.4.1** "Os entrepisos devem atender ao TRRF da edificação conforme IT 08, não podendo ser inferior a 60 minutos (EI-60)."
- **5.4.2** Selagens, fachadas (inclusive as cegas) e proteção de átrios seguem o TRRF da IT 08, **nunca abaixo de 60 min**.
- **5.4.2.1** Portas e vedadores EI podem ter 30 min a menos que a parede, nunca abaixo de 60 min.
- **5.4.2.2** As paredes de enclausuramento de escadas e elevadores **de segurança** seguem a IT 08, **mínimo 120 min (EI-120)**.
- **5.4.2.3** Selagens de prumadas e registros: mínimo 60 min.
- **5.4.2.4** "As portas corta-fogo de ingresso nas escadas em cada pavimento devem apresentar resistência mínima ao fogo de 90 min (EI-90) quando forem únicas (escadas sem antecâmaras) e de 60 min (EI-60) quando a escada for dotada de antecâmara." ⚠️ No RS, a PCF da escada segue também a **RT 11 Parte 01**: antes de notificar, conferir se as duas exigências conversam.
- **5.4.2.5** Duto sem registro na transposição: proteção de **120 min**, nunca abaixo do TRRF da IT 08.
- **5.4.2.6** Prumada de ventilação permanente: paredes de 60 min e registros de 30 min.

### 5.5 Condições especiais (pág. 9)

- **5.5.1** "Quando exigida a compartimentação vertical, será permitida a interligação de, no máximo, três pavimentos consecutivos (nos pisos acima do térreo), por intermédio de átrios, escadas, rampas de circulação ou escadas rolantes, desde que o somatório de áreas desses pavimentos não ultrapasse os valores estabelecidos para a compartimentação de áreas, conforme Anexo 'B'. Esta exceção não se aplica para as compartimentações das fachadas, selagens dos shafts e dutos de instalações."
- **5.5.2** Os dutos e shafts dos subsolos são compartimentados integralmente em relação ao térreo, ao piso de descarga e aos pisos elevados, independente da área.
- **5.5.3** As escadas e rampas vindas dos subsolos levam **PCF P-90 (EI-90)**, independente da área máxima.

## 6 — Dispositivos automatizados de enrolar corta-fogo (pág. 9)

- **6.1** Portas, cortinas e vedadores de enrolar EI são permitidos **só em edificação com chuveiros automáticos** (ou aspersores em cortina d'água). As situações:
  - interligação de no máximo 2 pavimentos consecutivos acima da descarga (6.1.1);
  - estacionamento exclusivo com os demais pavimentos (6.1.2);
  - abertura entre o existente e a ampliação no mesmo pavimento (6.1.3).
- **6.2** Condições de uso:
  - TRRF igual ao da parede (NBR 6479);
  - acionamento por detecção (NBR 17240) e manual;
  - a falha ou a falta de energia fecha o dispositivo;
  - **não pode estar em rota de fuga** (6.2.4);
  - não dispensa a compartimentação de fachadas e shafts (6.2.6);
  - sem material combustível a menos de 2 m (6.2.7);
  - treinamento da brigada (6.2.8);
  - ensaio do conjunto (6.2.9).

## ⭐ Anexo B — Tabela de área máxima de compartimentação (m²) (pág. 17)

**Conferida célula a célula na imagem da página** (pdftoppm, 150 dpi) em 03/12/2026. Também confere com o `pdftotext -layout`.

| Divisão | I Térrea (um pavimento) | II Baixa (H ≤ 6 m) | III Baixa-média (6 < H ≤ 12 m) | IV Média (12 < H ≤ 23 m) | V Mediamente alta (23 < H ≤ 30 m) | VI Alta (> 30 m) |
|---|---|---|---|---|---|---|
| A-1, A-2, A-3 | – | – | – | – | – | – |
| B-1, B-2 | – | 5.000 | 4.000 | 3.000 | 2.000 | 1.500 |
| C-1, C-2 | 5.000 | 3.000 | 2.000 | 2.000 | 1.500 | 1.500 |
| C-3 | 5.000 | 2.500 | 1.500 | 1.000 | 2.000 | 2.000 |
| D-1, D-2, D-3, D-4 | 5.000 | 2.500 | 1.500 | 1.000 | 800 | 2.000 |
| E-1 a E-6 | – | – | – | – | 1.500 | 2.000 |
| F-1, F-2, F-3, F-4, F-7, F-9 | – | – | – | – | – | – |
| F-5, F-6 | 5.000 | 4.000 | 3.000 | 2.000 | 1.000 | 1.500 |
| F-8 | – | – | – | 2.000 | 1.000 | 1.500 |
| F-10, F-11 | 5.000 | 2.500 | 1.500 | 1.000 | 1.000 | 1.000 |
| G-1, G-2, G-3, G-5 | – | – | – | – | – | – |
| G-4 | 10.000 | 5.000 | 3.000 | 2.000 | 1.000 | 1.000 |
| H-1, H-2, H-4, H-5 | – | – | – | – | – | – |
| H-3 | – | 5.000 | 3.000 | 2.000 | 1.500 | 1.000 |
| H-6 | 5.000 | 2.500 | 1.500 | 1.000 | 800 | 2.000 |
| I-1 | – | 10.000 | 5.000 | 3.000 | 1.500 | 2.000 |
| I-2 | - | 10.000 | 5.000 | 3.000 | 2.000 | 2.000 |
| I-3 | 7.500 | 5.000 | 3.000 | 2.000 | 1.500 | 1.500 |
| J-1 | – | – | – | – | – | – |
| J-2 | 10.000 | 5.000 | 3.000 | 1.500 | 2.000 | 1.500 |
| J-3, J-4 | 4.000 | 3.000 | 2.000 | 2.500 | 1.500 | 1.000 |
| K-1 | 5.000 | 3.000 | 2.000 | 1.000 | 500 | 500 |
| M-2 ⁽¹⁾ | 1.000 | 500 | 500 | 300 | 300 | 200 |
| M-3 | 5.000 | 3.000 | 2.000 | 1.000 | 500 | 500 |

**Nota específica 1:** "A área máxima de compartimentação para edificações do grupo M-2 pode ser substituída quando a edificação for protegida por sistema de chuveiro automático de água ou de espuma, conforme IT 25."

**Notas genéricas:**
- **a)** "Observar os casos permitidos de substituição da compartimentação de áreas por sistema de chuveiros automáticos, acrescidos, em alguns casos, do sistema de detecção de incêndio, conforme tabelas de exigências do Regulamento de Segurança contra Incêndio do CBPMESP." No RS valem as **notas das tabelas do Decreto 51.803** (ver "Identificação").
- **b)** "Os locais assinalados com traço ( – ) estão dispensados de áreas máximas de compartimentação, mantendo a compartimentação vertical, de acordo com as tabelas de exigências do Regulamento de Segurança contra Incêndio."
- **c)** "A inexistência de compartimentação vertical implica na somatória das áreas dos pavimentos para fins de cálculo da área máxima compartimentada."

⚠️ **Valores que parecem fora de ordem, mas são os do PDF:** em algumas linhas a área sobe na coluna mais alta. Por exemplo:
- C-3: IV 1.000 → V 2.000;
- D-1 a D-4 e H-6: V 800 → VI 2.000;
- J-2: IV 1.500 → V 2.000;
- J-3/J-4: III 2.000 → IV 2.500;
- I-1: V 1.500 → VI 2.000.

É o que está impresso. **Não "corrigir"** ao citar, e citar a coluna certa pela altura (RT 02, 4.20).

**Como usar na análise:**
1. Divisão (a de cada compartimento; em ocupação mista, conferir a definidora).
2. Tipo pela altura.
3. Área do compartimento, somando pavimentos e mezaninos interligados (4.1.2) e todos os pavimentos sem compartimentação vertical (5.1.1, nota c).
4. Comparar com a célula.

Traço = sem limite de área, mas a compartimentação vertical continua (nota b).

## Anexos C e D (informativos, págs. 18–19)

- **Anexo C (alvenaria):** usado quando não há relatório de ensaio (4.5.8). Resistência ao fogo em horas, paredes sem função estrutural ensaiadas em 2,8 × 2,8 m, uma face exposta. Exemplos:

  | Parede | Espessura total | Resistência |
  |---|---|---|
  | Tijolo de barro, meio tijolo sem revestimento | 10 cm | 1½ h |
  | Tijolo de barro, meio tijolo com revestimento | 15 cm | 4 h |
  | Bloco de concreto 14 cm sem revestimento | 14 cm | 1½ h |
  | Bloco de concreto 14 cm com revestimento | 17 cm | 2 h |
  | Bloco de concreto 19 cm com revestimento | 22 cm | 3 h |
  | Cerâmico de 8 furos, meio tijolo com revestimento | 13 cm | 2 h |
  | Concreto armado monolítico | 11,5 cm | 1½ h |
  | Concreto armado monolítico | 16 cm | 3 h |

  Demais linhas: ler na imagem da pág. 18.
- **Anexo D (drywall, NBR 15758):** 20 tipologias. Exemplos:

  | Tipologia | Altura máxima, montante simples / duplo | Resistência ST/RU | Resistência RF |
  |---|---|---|---|
  | 73/48/600 (1 chapa de 12,5 mm por face) | 2,50 / 2,90 m | CF30 | CF30 |
  | 98/48/600 (2 + 2 chapas de 12,5 mm) | 2,90 / 3,50 m | CF60 | CF90 |
  | 108/48/600 (2 + 2 chapas de 15 mm) | 3,00 / 3,60 m | CF90 | CF120 |

  Notas do Anexo D:
  - execução conforme a NBR 15758;
  - atestado do PSQ Drywall (PBQP-H);
  - acima de 6,5 m, atestado do fabricante.

  Demais linhas: ler na imagem da pág. 19. As células de cabeçalho "Itens", "Espessura total" e "Distância entre montantes" só existem como imagem no md.

## Relação com outras normas

- **RT 01/2024** (4.3.1 + Tabela 2, item 2): é ela que torna a IT 09 a norma da medida. ⚠️ Erro típico no campo 4: citar **IT 08** para compartimentação, quando a IT 08 é a de segurança estrutural ([[rt-01-2024-diretrizes-basicas]]). O TRRF das paredes e entrepisos, porém, **vem da IT 08** (4.4.1, 5.4.1), com piso de 60 min.
- **Decreto 51.803:** define *quando* a compartimentação é exigida e quando é substituível (notas das Tabelas 6). A IT 09 define *como* e *quanto*. Ver [[decreto-51803-2014]].
- **RT 05 Parte 07** (existentes): tem a linha "Compartimentação Horizontal (áreas)" nas Tabelas 6I e 6J, entre outras. Ver [[rt-05-parte07-2025-edificacoes-existentes]].
- **RT 31/2025** (câmaras frigoríficas), 5.1.3.1: a compartimentação horizontal pela IT 09 é alternativa aos chuveiros.
- **RT 11 Parte 01** (saídas): o 4.2.14 manda compatibilizar cada compartimento com pelo menos uma saída. As PCF de escada (5.3.1, 5.4.2.4) conversam com a RT 11.
- **IT 10 do CBPMESP** (CMAR), citada em 4.2.4 e 5.2.1.10: no RS foi substituída pela **RT CBMRS 09** (Nota de Atualização 001/2026). Ver [[rt-09-2025-cmar]].
- **Aparente conflito, banco de notificações:** o modelo "Não foram identificados elementos corta-fogo que caracterizem compartimentação horizontal…" traz a ressalva "IT CBPMESP nº 09 — referência técnica subsidiária, não norma cogente do RS". Isso **diverge** da RT 01/2024, 4.3.1 + Tabela 2, que torna a IT 09 a norma da medida.
  - A ressalva deve ser revista pela chefia: o texto do modelo é validado e não foi alterado aqui.
  - O próprio modelo cita C-2 = 3.000 m², que é a **coluna II** (H ≤ 6 m). Em C-2 térrea o limite é **5.000 m²**, e na coluna III é 2.000 m². Conferir a altura antes de usar o número.

## Reflexo na análise

- **Campo 4 do SOL:** para Compartimentação Horizontal/Vertical, citar a **IT 09 – CBPMESP** é regular. Citar a IT 08 é erro de norma.
- **"Compartimentação: sim" no SOL** exige:
  - compartimentos dentro da área do Anexo B, com as somas do 4.1.2 e do 5.1.1;
  - paredes de no mínimo EI-60, com TRRF pela IT 08 (4.4.1);
  - aberturas protegidas (4.3, 4.4.2) ou afastadas (4.2.5 a 4.2.11);
  - a solução descrita no memorial (4.1.5).

  Sem elementos corta-fogo em planta, não há compartimentação.
- **Medidas por compartimento:** hidrante e extintor de um compartimento **não cobrem** o vizinho (4.1.7).
- **Residencial e hospedagem (A-2, A-3, B, H-2, H-3):** paredes entre unidades EI-60 e portas de unidade de 30 min (B-1, B-2, H-2, H-3, não térreas), salvo com chuveiros (4.5.1 a 4.5.3). Vale mesmo onde o Anexo B traz traço.
- **Subsolos:** escada e rampa com PCF EI-90; shafts e dutos compartimentados (4.5.7, 5.5.2, 5.5.3).
- **Porta de enrolar** em compartimentação: só com chuveiros e nunca em rota de fuga (6.1, 6.2.4).
- A leitura da planta (paredes, aberturas, distâncias) é do analista. Aqui fica o dispositivo e o número a conferir.

## Conversão (normas_converter.py, 03/12/2026)

- **Resultado:** `normas/base/IT09.md` saiu com `APROVADO: true` depois de uma correção à mão. No 4.2.5, o "IT 08 (Figura A1)" quebrado em linha tinha virado item "**08**"; foi juntado de volta.
- **O que o verificador ainda acusa, e por quê:**
  - Fica o aviso "5.4.2.6 → 5.3.9". É a remissão "tratadas em 5.3.9" partida em início de linha no próprio PDF, mantida para o verificador contar 174 itens dos dois lados.
  - O salto "5.3.9 → 5.5" é da mesma origem.
- Ordem das duas colunas trocada em vários pontos do `pdftotext`, mas o md segue a ordem do PDF.
- **Tabelas que saem em `|...|`:** Tabela 1, Tabela 2, Anexo B, Anexo C e Anexo D. Usar as transcrições acima ou a imagem da página.
- No Anexo D, três células de cabeçalho só existem como imagem (`img/IT09-p019-cel8x*.png`).
