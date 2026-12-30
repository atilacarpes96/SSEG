---
name: casos-referencia
description: Lições anonimizadas das análises de PPCI já feitas — definidora, roteamento de tabelas, campos 3/4/5/6, laudo, decisões de "não notificar" e erros já cometidos. Ler antes de analisar um processo novo.
---

# Casos de referência — lições das análises anteriores

Lições tiradas dos registros de processo, **sem dado de cliente**: sem código de processo,
nome, endereço, CNPJ, RT ou id do SOL. Os registros completos ficam fora do repositório, na
pasta privada de cada analista (ver `CLAUDE.md`).

Cada caso vem identificado pelo **tipo** da edificação. Os números de área e população foram
arredondados ou omitidos quando não mudam a lição.

**Como usar:** estas lições mostram como a norma foi aplicada e o que o analista decidiu. Não
dispensam conferir o dispositivo no PDF oficial antes de citar em CIA (instruções do projeto).
Quando está marcado **⏳ provisório**, o item ainda não foi conferido no PDF.

---

## 1. Definidora (RT 01/2024, item 5.1.2)

**1.1 · Cinco predominantes, todas de grau médio (existente não regularizada, H≤6).**
C-2, D-1, J-3, F-8 e I-2, com I-2 declarada definidora. O critério (a) empata e vai para o (b):
6J.2 = **12**, 6C = 11, 6D = 11, 6F.3 = 10, 6I.1 = 10. **A definidora é a J-3, não a declarada.**
As 12 medidas da J-3 já estavam no campo 4, então a correção era só documental. Mesmo assim, foi
notificada e depois reiterada, com a contagem das tabelas no texto.
- Contagem: na 6C, Plano X⁸ ("somente C-3") sai e Detecção X⁹ ("depósitos > 750 m²") só entra
  se a área de depósito passar de 750 m². Na 6D, Plano X⁷ ("somente D-5") sai.
- ⚠️ Decisão do analista: **não invocar o 5.2.2.1** quando o J já está declarado predominante.
  Puxar o limiar dos 10% abriria porta para o RT reclassificar o depósito como subsidiário e
  derrubar a exigência.

**1.2 · Depósito J subsidiário acima de 10% da área total, sem isolamento.**
O J passa a predominante pelo **5.2.2.1** (sempre enunciar com a condição de 10% / 1.500 m²).
Com J-3 × D-1 empatados em risco médio, fica 6J.2 = 12 × 6D = 11, e a definidora é a J-3.
Notificação em duas partes: reclassificar o J com a carga, e trocar a definidora.

**1.3 · Uma única predominante de risco alto.** J-4 de 3.600 MJ/m², ou J-4 acima de 1.200 MJ/m²,
contra predominantes de risco médio: fecha no critério (a), sem contagem. Grau pela
**Tabela 3 do Anexo A do Decreto**: baixo até 300, médio de 300 a 1.200, alto acima de 1.200 MJ/m².

**1.4 · Empate total que não é pendência.**
- Três predominantes de risco médio na Tabela 5, todas com 5 medidas. A norma não tem terceiro
  critério, então a definidora declarada não se notifica, porque o campo 4 fecha igual.
- C-2 × D-1 com as mesmas 11 medidas na coluna 6<H≤12: empate inócuo. Só volta a importar com
  depósito > 750 m² em C-2 (nota 9 → Detecção), com edificação sem janelas (nota geral "c" da 6C)
  ou se a altura mudar de coluna.
- Uma G-2 de carga 200 perde no critério (a). Dúvida sobre o enquadramento dela no 5.2.3 não
  muda a definidora, **então não parar a análise por isso**.

**1.5 · Grupo M predominante (RT 01/2024, 5.1.2.4).** As medidas do M são individualizadas e o
5.1.2 não se aplica a ele.
- Subestação M-6 com D-1 em edificações isoladas no mesmo lote: M-6 pela **6M.6** (Térrea, 12
  medidas); as D-1 isoladas pela **Tabela 5**, coluna "A, D, E e G". Medidas a mais que as
  edificações adjacentes declaram não se notificam. Fundamento: **RT 01/2024, 4.8.5**.
- Revenda de GLP M-2 descoberta com atendimento coberto: o M-2 pela **6M.2**, coluna
  "Produtos acondicionados — gases até 24.960 kg", dá só as 4 básicas. Segurança Estrutural,
  CMAR e Iluminação são X², "apenas para instalações cobertas". A parte coberta (atendimento C-2)
  vai pela **Tabela 5**, coluna C, e é ela que exige a **Iluminação de Emergência**. A C-2 também
  precisa ser declarada no campo 3.
- Por que o M-2 pequeno não cai na Tabela 5: **nota geral "a" da Tabela 5** do Anexo B ("Para o
  Grupo M, exceto Divisões M-3 e M-4, atender as exigências das Tabelas 6M"), pág. 67 do PDF.
  O `normas/md/` cola essa nota junto da Tabela 4: citar pela Tabela 5. A coluna da 6M.2 depende
  da capacidade da área de armazenamento (até ou acima de 24.960 kg), que o cadastro não traz.

**1.6 · Ocupação única.** Nada para disputar: a definidora é ela.

## 2. Roteamento das tabelas (Anexo B do Decreto 51.803/2014)

- **Existente não regularizada (1997–2013) e "a construir"** vão pelo **Anexo B**. As dispensas
  5.4/5.5 da RT 05 P07 valem **só para regularizada**. Para não regularizada, a norma vigente
  na data do protocolo se aplica em cheio.
- **Tabela 5:** área ≤ 750 m² e H ≤ 12 m. A F-11 e a F-12 ficam na Tabela 5 até **1.500 m²**.
- A rota usa a **área a ser protegida** (RT 01/2024, 3.7). A **nota 7** da Tabela 5 (Plano de
  Emergência e Hidrantes para F-11/F-12 "acima de 750 m² até 1.500 m²") usa a **área total
  construída**. São duas portas diferentes. Caso real: 730 m² protegidos contra 749 m²
  construídos, com a CIA pedindo para computar áreas cobertas omitidas. Na análise seguinte,
  refazer a contagem antes de qualquer outra coisa.
- A regra de acesso de viaturas dos 20 m é nota das **Tabelas 6**, não da Tabela 5. Viaturas
  declaradas a mais em edificação da Tabela 5 não se notificam.
- **Característica construtiva Z** acrescenta **Controle de Fumaça (IT 15 CBPMESP)** ao campo 4.
  Isso apareceu em dois casos de depósito J predominante.
- G-5 (hangar): a Tabela 5 exige **Brigada** na coluna "A, D, E e G", sem nota restritiva. A
  nota geral "b" da Tabela 5 (drenagem para bacia de contenção à distância, proibição de
  líquidos combustíveis no hangar) é condição de projeto, não medida do campo 4.
- ⚠️ O `sseg.py check` já roteou F-12 de 515 m² para a coluna "Térrea" das Tabelas 6, e está
  errado: a tabela certa é a 5. Aviso do script sobre linha não conferida, nesse caso, não se
  aplica.

## 3. Campo 3 — dados gerais

- **Data de protocolo para a 1ª análise (vigência, RT 01/2024 4.3.3).** É a data do marco
  **"Número do licenciamento gerado"** na aba Marcos do SOL — decisão do analista, 19/10/2026. Não usar
  a do rascunho, do pagamento da taxa nem do encaminhamento para análise. O `marcos.py` já lê esse
  marco (`marcos-resumo.json`, campo `protocolo`) e a pré-análise o mostra: não perguntar.
- **Altura e pavimento de maior população (RT 02/2014, 4.20 e 4.30).**
  - Edificação térrea tem alturas 0 e pavimento de maior população **0/0**, porque o único
    pavimento é o de descarga. Isso está correto, **não notificar**. Quando vem preenchido,
    notificar (modelo do banco).
  - Dois pavimentos, **cada um com descarga própria**: alturas 0 e pavimento de maior população
    0 também estão corretos (confirmar isso com o analista).
  - 1 pavimento, sem subsolo e descendente 0, mas **ascendente 5,5 m** e pavimento de maior
    população preenchido: os dados são internamente inconsistentes. Notificado como **pedido de
    esclarecimento**, porque não se sabe qual dado está certo, e não como correção de um campo
    específico.
  - Altura do memorial divergente da do corte: notificar com cláusula de salvaguarda. Se a
    correção mudar a coluna de altura, refazer a contagem.
- **População do memorial × planta (RT 11 P01/2016, 5.3.6).** Rótulos da planta somando mais
  que o memorial, ou o memorial abaixo do cálculo correto da planta: compatibilizar.
  - Diferença de poucas pessoas em ambientes pequenos que não entram nos blocos do SOL é
    **limitação do SOL**. Não notificar.
  - Arredondamento de blocos do memorial (ex.: 353,73 → 354) também é limitação do SOL.
- **Residencial em edificação mista (RT 01/2024, 4.1 — conferido no PDF).**
  - O 4.1 inteiro é restrito ao **unifamiliar**. **4.1.1:** com acessos independentes para a via
    pública, a área não é computada e a residência não é analisada. **4.1.2:** sem esses acessos,
    fica **A-1** e a área é computada, mas as medidas vão **fora** da residência, que também não
    é analisada nem vistoriada.
  - Mais de uma unidade habitacional no pavimento é **A-2**. O 4.1 não alcança: as medidas
    passam a valer **dentro** da unidade, que é analisada e vistoriada.
  - Nota em prancha citando a RT 05 Parte 03/2025 (PSPCI, item 4.4.1) em processo de PPCI
    completo cita a norma errada. A de PPCI é a RT 01/2024, item 4.1.
- **Carga de incêndio em branco:** o SOL **só mostra o campo de carga em ocupação
  predominante**. Carga em branco de subsidiária não é pendência sozinha. Só entra se a ocupação
  for reclassificada como predominante.
- **Comprovante de existência (não regularizada):** ART anexada no lugar do comprovante não
  prova existência antes de 26/12/2013. Fundamento: RT 05 P07/2025, 6.2.2 (fotos, documentos
  históricos ou públicos).
- **Diferença mínima entre área construída e área a ser protegida** (0,10 m²) sem desconto
  justificado: não foi notificada.

## 4. Campo 4 — medidas e normas

- **Norma ABNT com RT específica vigente (RT 01/2024, 4.3.1 — conferido):** as normas da
  Tabela 2 valem "somente até a entrada em vigor de Resolução Técnica específica". Por isso
  NBR 12693, NBR 10898 e NBR 9077 no campo 4 estão desatualizadas: o correto é RT 14/2016,
  RT 13/2025 e RT 11 P01/2016. Os três textos lançados seguem o mesmo molde.
- **Hidrantes:** NBR 13714 ou RT 17 P01/2025 são as duas regulares até 31/12/2026. Houve um
  erro na base, já desfeito, que dava a RT 17 vigente desde 01/07/2026. Ele teria gerado
  notificação indevida. **Nunca notificar a NBR 13714 antes de 2027.**
  - Se o RT adotou a RT 17, os dispositivos dela valem. **5.2.1 "a"**: hidrante a até 5 m do
    acesso principal. **"b"**: a até 5 m dos acessos às escadas e rampas em todos os
    pavimentos. **"c"**: junto às portas externas, a critério do RT (não é exigência).
  - Reserva técnica pela RT 17, Tabela 1: Tipo 3, 20.001–50.000 m², 1.201–2.000 MJ/m² dá
    **100 m³**. A leitura da redução por chuveiros ("limitada a 25 m³", nota "a") **não foi
    decidida**.
- **Alarme (RT 18/2025, 8.1 "a"):** acionador a mais de 7 m do acesso principal deve ser
  notificado.
- **Extintores:**
  - Risco alto, classe A, com áreas sem cobertura de 15 m: RT 14, Tabela 1. O **5.4.1.14**
    (baterias) é faculdade e entra como sugestão.
  - Extintores sobre rodas em área de transformadores fundamentados na IT 25: fundamento
    errado. Para subestação, o correto é **IT 37, 4.4.2.1 e 4.4.2.4**, com RT 01/2024, 4.8.1 e
    RT 14.
- **Medida que falta:** vai em "Adicionar correções → Outros", com a tabela do Anexo B que a
  exige. Para medida que pode valer em duas colunas de altura, redigir sem altura nem coluna e
  citar as duas tabelas, para não depender da definidora.
- **Medida declarada a mais** (Detecção, Hidrante Urbano, Acesso de Viaturas): não se notifica,
  fica valendo para a vistoria.
- **Saídas — distâncias máximas (RT 11 P01, Tabela 3, notas conferidas):**
  - A **nota F** (140 m em área técnica) exige "locais destinados a equipamentos, sem permanência
    humana e de acesso restrito". Pavimento rotulado "área técnica" mas com ocupação e população
    não se enquadra.
  - Mudar a característica construtiva de Z para Y exige revisar as notas das pranchas que ainda
    dimensionam com +30%.
  - Garagem G-1/G-2 usa a nota N (50/45 m).
- **Saídas — outros:**
  - Porta automática não se submete ao 5.5.4.10 (porta de correr), pelo 5.5.5.1.
  - Escada em leque: 5.7.1.2.
  - Desnível em porta: 5.7.3.3.1 (banco).
  - Rampa de 20%: 5.6.3.1 com NBR 9050 6.6.2.1 (banco).
  - Cálculo populacional: circulação que não é corredor não se desconta (5.3.2, 5.3.4 a 5.3.6).
- **Sinalização de lotação máxima (F predominante):** RT 12/2021, 5.4.2.3.1 e 5.4.2.3.1.1.
  Placa em entrada da edificação foi aceita.

## 5. Laudo de inviabilidade e compensatórias

- A compensatória de laudo deferido **tem que estar representada em planta** e ter
  correspondência no campo 4 (brigadista extra, extintor sobre rodas em "Outras").
- **Compensatória vazia** ("limitação de população" sem número) quando o próprio laudo demonstra
  que as saídas já atendem: o analista decidiu **não notificar**, porque as saídas se sustentam
  pelo cálculo do laudo.
- **Nota de "medida compensatória" em planta sem laudo:** retirar. RT 05 P07, 5.6.1 e 5.6.2.
- Leitura do SOL: a inviabilidade fica em **`medidas[].inviabilidade`** (`NAO_POSSUI` /
  `POSSUI_PARCIAL`). A chave `inviabilidadeTecnica` não existe. Já houve erro de concluir "sem
  laudo" lendo a chave errada.

## 6. Campo 5 — riscos específicos

- **Vaso de pressão:**
  - Declarado e não representado em planta: RT 05 P1.1, **Tabela L.3, item 2 "a" e "b"**.
  - Representado mas sem extintor: tirar a alínea "a" e somar a **RT 01/2024, Tabela 3,
    item 4, nota 1** (extintor entre 3 m e 15 m).
  - Riscos específicos cotados entre 3 e 15 m resolvem.
- **Gerador:**
  - Não declarado: RT 05 P1.1, Tab. L.3, linha "Gerador de Energia Elétrica", e RT 05 P08, 5.5
    (simbologia e legenda).
  - Declarado e com extintor em planta: aprovado.
- **Subestação:**
  - Dados em branco: **RT 01/2024, 4.8.6.1** (tipo, tipo e volume de óleo de **todos** os
    transformadores).
  - Transformador externo acima de 20 m³: IT 37, 4.6.1. Com população fixa, admitem-se sistemas
    manuais e móveis (4.4.7.2, 4.4.9.4).
- **Câmaras frias / compressor de amônia ou fluido inflamável:** IN CBMRS 056/2024, arts. 4º a
  6º (banco).
- **Líquidos combustíveis e inflamáveis:**
  - IT 25 pela RT 01/2024, 4.5.1.
  - Com o I ou o J predominante e mais de **400 L**, é **local de elevado risco** (5.3.1 "a").
    Isso reduz a validade do APPCI para **2 anos** (LC 14.376/2013, art. 10).
  - Em ocupação mista, vale a predominante de menor validade (5.1.2.3).
- **Armazenamento a granel:** RT 01/2024, 4.11. Produto ensacado ou embalado fica fora. Silos e
  graneleiros vão pela RT 22.
- **Fotovoltaico:** RT 23 (Tabela 2 da RT 01/2024, item 18).
- **Observação não notificada:** pelo 4.8.1 e 4.8.2 da RT 01/2024, a 6M.6 vale para subestação
  e instalação de geração "independentemente da área". Sala de gerador ou subestação dentro de
  outra ocupação foi tratada só como risco específico, e a questão ficou em aberto.
- ⏳ Não há dispositivo expresso localizado que obrigue **declarar** risco específico no campo 5:
  a Tab. L.3 manda analisá-lo no memorial.

## 7. Campo 6 — elementos gráficos e ART

- **Só a coluna "A" da Tabela L.1** vai em planta (RTISOL 6.3.6.1.2). Iluminação e placas de
  equipamento em planta são para retirar. Exceções que a L.1 remete de volta: sinalização de
  orientação e salvamento, e iluminação de balizamento.
- **Arquivo errado no elemento** (planta baixa no lugar de corte, foto aérea no lugar de
  implantação): reapresentar, citando a alínea "c" ou "a" do 6.3.6.1.2.
- **Implantação:**
  - Representar todas as edificações do lote.
  - Com isolamento, linha de chamada e hachura vermelha (RTISOL 6.3.3.1; RT 01/2024, 4.3.9 e
    5.1.3).
  - Sem isolamento, cobrir todas as áreas com todas as medidas.
  - Situação e implantação em elemento único: 6.3.6.1.2 "a" e 6.3.6.1.2.1.
- **ART:**
  - Divergência de área não é item de conferência da ART. Vai como **"Sugiro verificar"** no
    campo do RT, sem norma, e a exigência real vai no elemento Implantação.
  - Assinatura do proprietário ou responsável pelo uso e do RT: RTISOL 6.3.6.1.1.5.
  - Documentos de legitimidade de quem assina pela PJ: 6.3.6.1.3.2.
- **Remissão entre campos:** "conforme inconformidade citada no campo X" tem que apontar o campo
  certo. Já saiu "campo 3" para exigência que estava no campo 4.

## 8. Operação do SOL — erros que já aconteceram

- As opções pré-definidas do modal "Reprovar" citam itens superados. **Nunca usar.** Ao abrir o
  modal por "Editar", conferir os checkboxes marcados antes de salvar, porque já apareceu opção
  marcada sem ter sido gravada.
- A caixa "Especificar" tem limite de **2.000 caracteres**. Já saiu CIA truncada: conferir o
  texto salvo pela API.
- O texto vai **sem aspas nem escape de CSV**. Já saiu `";` e `""A""` numa CIA.
- Formatação: começar com quebra de linha, uma notificação por hífen.
- Depois de emitida a CIA, a API devolve todos os itens como "Analisar". É o ciclo novo, não
  perda do que foi lançado.
- Pranchas: baixar por `/solcbm/api/v1/adm/arquivo/<id>` com o token e ler com pdf.js na própria
  página. Isso permite comparar revisão × revisão sem baixar nada.
- **2ª análise:** o RT costuma responder só nas pranchas. Conferir se o arquivo foi de fato
  substituído (mesmo id = não substituído).
- **Taxa de reanálise (RT 05 P05/2025, 5.2.5.1):** reprotocolar em até 30 dias da ciência depois
  da 1ª CIA isenta da primeira taxa de reanálise. Da 2ª CIA em diante, cobra-se sempre.
  ⏳ provisório — lido por resumo, conferir no PDF.
- **Base de tabelas:** a 6C estava sem a linha de Chuveiros Automáticos no JSON (corrigido). O
  sinal do erro foi uma **nota órfã, sem célula**.

## 9. Reanálise — lições das análises dos colegas (aprovadas em 20/12/2026)

Tiradas das reanálises de outro analista, de um CA dado sobre CIA nossa e do treino às cegas (CIA nossa × o que o
colega decidiu). A pré-análise da reanálise traz as conferências automáticas e o roteiro (`scripts/licoes_reanalise.py`).

- **Item que some nem sempre foi corrigido.** Saiu porque o RT baixou a população (nota de lotação), por laudo de
  inviabilidade ou por recurso deferido no meio. Conferir isso antes de dar como cumprido.
- **REITERO só com a mesma solução.** O RT trocou a solução e ela também não atende: exigência nova, com texto próprio.
- **Correção cria exigência.** Escada alargada para mais de 2,20 m passou a pedir corrimão intermediário
  (RT 11, 5.8.4.1, a e b: segmentos de 1,20 m a 1,80 m e lanços de no mínimo 1,10 m).
- **Largura por rota.** A quadra de cima saía por outra porta: a largura vale para cada rota de fuga, não só para a
  saída que o RT alterou (RT 11, 5.4.1.2 e 5.4.1.2.1).
- **População por compartimento** na camada de saída de emergência (RT de Implantação, 6.3.6.1.2.4, Nota 02): somar os
  rótulos e comparar com o campo 3. Com laudo que limita a população, distribuir o total limitado entre os
  compartimentos é critério do analista (aviso), não regra.
- **Compartimento novo** passa pelas medidas exigidas para a ocupação; cada exigência com o item da norma da medida.
- **Escopo:** a reanálise confere os itens da CIA (Portaria 010/2018, Art. 3º, § 2º; RT 05 P1.1, 6.4.4.2). Achado novo
  é aviso; notificar é decisão do analista, por autotutela (Art. 2º, § 2º).
- **Campo 4:** a medida pode continuar na lista com a marcação trocada (compartimentação Sim/Não): ler a marcação.
- **Forma não segura CA:** colegas aprovaram com resíduo de forma (quadro padrão de legenda, cota sobreposta) quando os
  itens técnicos estavam cumpridos.
- **Ressalva de dispensa na CIA** ("caso o sistema não permita, desconsiderar"): dado sem mudança na resposta = item
  dispensado pela própria CIA, não REITERO; o que restar de dúvida vai como aviso (A00009804AB001, lição 18).
- **JSON do SOL não é a tela do RT:** o campo existir no JSON (ex.: subsolo por ocupação subsidiária) não prova que o
  RT consegue editá-lo (lição 19).
- **Item de desenho** (linha de chamada, cor, fachada, sentido de abertura) sem mudança no texto da planta: "não dá
  para ver" + recorte, nunca REITERO só porque o texto não mudou (A00045247AB001, lição 20).
- **Ambiente citado na CIA:** procurar o nome na planta nova e olhar em volta, mesmo sem mudança de texto (lição 21).
- **Porta "mantida aberta" (Anexo D):** RT 11, 5.5.4.9 só para saída em comunicação direta com o exterior térreo (e,
  pela nota, acesso de ocupação autônoma em mista), fora de F-5, F-6, F-11, F-12, L e M-2; porta interna não cabe
  (lição 22).
- **Copa/refeitório em F-8:** população pelos assentos fixos desenhados, RT 11, Anexo A, Nota N ("será admitido o
  layout dos assentos fixos (permanente) apresentado em planta baixa") (lição 23).
- **Treino de 21/12 (A00036904AA002, A00017004AA001), lições 24 a 36:** extintor abaixo de 10-B é aviso (RT 14,
  5.4.1.1 e 5.4.3.2); "a legenda não indica" só depois de buscar na prancha inteira; quadro de áreas da planta x SOL
  com os dois números; um pedido por decisão; parágrafo de autotutela inteiro (a revisão da CIA acusa); ART e
  procuração pela mais recente; pergunta sem resposta volta ao analista antes de fechar; Acesso de Viaturas no campo 4
  não prova a via interna (RT 10/2024, 5.1.2, a: 6 m); termos dos itens buscados no texto inteiro; escala pela razão
  das distâncias entre rótulos (indício); item em "não dá para ver" deixa a conclusão indefinida, nunca CA.
- **Treino de 21/12 (A00010683AA002), lições 37 a 41:** população que mudou se refaz com a área da planta nova; valor abaixo
  do cálculo é achado (RT 11, 5.3 e Anexo A, Nota B: "mínimos aceitáveis"; a norma não fala em arredondar). Cozinha pela
  Nota H; depósito de acesso esporádico pode usar a Nota P (1/7 m² em F-6, F-11 e F-12). "Circ." que sumiu com a sala
  crescendo = circulação somada, cumprido. Diferença com o campo 3 = um item só, com a soma (dado de cada compartimento:
  RT de Implantação, 6.3.6.1.2.4, Nota 02). GLP sem "kg" no texto pode estar desenhado ("2 X P45" em linhas): sem ver a
  central, "não dá para ver", nunca REITERO. Símbolo ou legenda retirados em parte: perguntar se aceita o que sobrou.
- **Reanálise do A00048630AA001 (22/12), lições 42 a 45:** com laudo deferido, cada medida prometida se confere só onde ela
  se analisa: campo 4 e memorial; planta só para o que a coluna "A" da Tabela L.1 manda representar (RT 05 Parte 1.1,
  Anexo L). Detecção é da Tabela L.2: não se cobra em planta. Isolamento pelo Decreto 37.380/97 só cabe na existente
  regularizada entre 28/04/1997 e 26/12/2013 (RT 05 Parte 07, 5.5, c); a não regularizada segue a RT 04/2022. Distância
  vertical entre aberturas menor que 3,00 m (RT 04, 5.3.7): procurar aba, recuo ou projeção de 0,90 m em todas as
  fachadas (5.3.8); faltando fachada, pedir a que falta, sem dizer que a distância está errada. Isolamento contestado:
  avisar o analista de quais medidas voltam se ele cair.
- **Rodadas às cegas de 22/12, lições 46 a 67** (aprovadas em 23/12; o script está em `licoes_46_67.py`): item repetido na
  CIA tem uma decisão só. Exigência condicionada ("como foi alterada a norma"): se o RT desfez a premissa, está cumprida.
  Campo 3 maior que a soma da planta é só aviso (RT 11, Anexo A, Nota B: "mínimos aceitáveis"); múltiplo exato é rótulo
  repetido. Laudo que limita a população: conferir se o limite é do prédio ou de um ambiente; o do prédio vale igual no
  campo 3, no memorial e na planta (RT 05 Parte 07, 5.6.2 e Anexo C; RT de Implantação, 6.3.6.1.2.4, Nota 02), e não se pede
  para aumentar o campo 3. CNH, procuração ou resposta à notificação no campo de plantas não cumpre exigência de documento
  (RT de Implantação, 6.3.6.1.2). Camada de extintor, alarme ou saída só está cumprida com a distância cotada, na saída até
  local seguro (RT 11, 5.5.2.1). Placa S3 (RT 12/2021, Anexo B, 3) tem dois usos: seguir em frente e vão sem porta; com porta
  é S12 ou S14. **Edificações isoladas em PPCI único (lição 68):** o 6.3.3.1 só
  pede na implantação a relação, em vermelho, de todas as medidas de cada uma. A pré-análise compara essa relação com a tabela da
  edificação e com o campo 4. Medida que falta é pergunta (a nota pode dispensar); a mais é aviso. Área, ocupação e população vão na
  camada da saída (6.3.6.1.2.4, Nota 02): estando na planta baixa, não se exige na implantação nem se reitera.
- **Reanálise, lições 69 a 100 (A00022285AC001, A00050273AA001, A00035508AA002, A00041059AA002 e A00050425AB001, aprovadas em
  23/12/2026).** A pré-análise já traz os fatos (`licoes_69_100.py`); a decisão é do analista. **O que mudou:** prancha idêntica à
  anterior quer dizer que nada mudou no desenho (69); risco que entrou ou saiu do cadastro (71) e risco desenhado que não está nele
  (78); frase completa da planta, antes e depois (75 e 80); ART ou comprovante, se é o mesmo arquivo (97) e o dado que interessa (96);
  antes do REITERO, dizer o que mudou no desenho, mesmo com a justificativa igual (92). **Recurso entre as análises:** ver o resultado e
  de qual item tratou, antes de tudo (73). **População (RT 11, Anexo A, Tabela 1):** a Nota N (layout de assentos fixos) só vale para
  F-2, F-5 e F-8, contando os assentos desenhados (87); F-9 não tem essa nota (89); conferir também os vizinhos de reunião de público
  (88); laudo que limita um setor pede soma por setor (70). **Antecâmara do elevador:** o 5.12.3.2.3 da RT 11 dispensa só a ventilação;
  a antecâmara enclausurada do 5.12.3.2.2 continua (90). **Viaturas:** símbolo sem cota não cumpre; via de 6 m por 4,5 m de altura e
  portão ou pórtico, se houver, de 4 m por 4,5 m (RT 10/2024, 5.1.2 e 5.1.3) (95). **Não viraram regra:** porta de correr pelo 5.5.4.9
  (o caso teve recurso deferido) (77) e módulos fotovoltaicos só em nota (85): mostrar os fatos e perguntar. **ART divergente com explicação do RT na planta (101):** mostrar a
  explicação e perguntar se aceita ou quer a correção, sem REITERO automático (orientação CBMRS/CREA, 6.2, a: "esclarecida ou
  corrigida"). **Chuveiros e resfriamento em silo (102, RT 22/2023):** "sem açúcar e sem túnel" não encerra; conferir açúcar
  (B.20.1.1), túnel acima de 100 m ou sem cobertura total de hidrantes (B.20.2.1, a, e B.17.3.2), transportador de correia totalmente
  enclausurado (B.20.2.1, b) e secador sem abafamento possível (B.16.3). **Cadastro e planta no mesmo item (103, A00004190AC001):**
  "mantendo a mesma informação em planta baixa" é pedido separado; prancha idêntica é "planta não atualizada", com pergunta ao analista,
  sem REITERO automático. **Área de armazenamento de GLP, M-2 (104):** não é central; ler a classe e os kg de cada área na planta e
  comparar a soma com o cadastro (RT de Implantação, 7.3, b).
- **Lições 105 a 138 (aprovadas em 29/12/2026; `licoes_105_138.py`).** **Documento (105, 106, 122, 123):** só é "o mesmo" com arquivo igual ou
  data de emissão lida; número menor que o da CIA não prova, e sem prova é "não dá para ver", nunca REITERO. Na existente **regularizada** com
  mais de uma predominante, montar o quadro ocupação, atividade comprovada e data até 26/12/2013 (RT 05 Parte 07, 6.2.1.2.1); na não
  regularizada basta a existência. **Laudo (107 a 109):** compensatória de laudo deferido fora do campo 4 é pergunta ao analista (CIA ou CA);
  detecção não se cobra em planta, nem quando é compensatória de laudo deferido (decisão do Átila). **Silos (110, 111, 121):** somar todos e
  comparar com 50 t (RT 22, 2.3, a); a norma não dá densidade, e até 50 t a finalidade ainda conta. **Implantação e cortes (112 a 114, 130):**
  edificação sem planta baixa é item próprio, com a área; dos cortes, reiterar só os que faltam. **Detecção numa só unidade (116):** conferir a
  abrangência e o isolamento com as vizinhas (RT 18, 9.4). **População (117, 118, 133, 135, 137, A00045860AA001):** redução sem nota pede o
  critério; hall não está entre as exclusões do 5.3.4 da RT 11; copa mantida em D-2 vai para F-8; a soma da planta se compara com o campo 3
  sempre, mesmo que a CIA anterior não tenha apontado. **Desenho (119, 120, 124 a 129):** prancha nova não se compara com a planta geral;
  escala medida por cotas é indício. **Porta que perdeu o Anexo D (134):** conferir o sentido de abertura, exigência nova e não REITERO.
  **Subcampo da compartimentação (136):** falso não prova a marcação "Não". **Rota dividida na escada (138, A00045860AA001):** somar "até a
  escada" e "da escada até a saída"; só deixa de contar em escada enclausurada de verdade (RT 11, Tabela 3, Nota H, e 5.7).
- **Lições 139 a 193 (aprovadas em 29/12/2026; `licoes_139_193.py`).** Cada uma sai com contexto: quando vale, o caso de origem e quando
  **não** vale. Situação diferente da do processo: desconsiderar. Dois tipos:
  - **Modo de conferir** (vale para qualquer processo em que a situação aparecer): ler todos os itens de uma citação no plural e o texto do
    laudo e das notas (139, 152, 176, 189); documento e assinatura pelo próprio arquivo, sem nome na saída (141, 144, 145, 149, 150, 153, 161,
    162, 181, 182); recorte no lugar que a CIA cita, fora da legenda e do carimbo (146, 147, 151, 158, 164, 171, 184, 185, 187, 188, 190,
    191); camada, cota e distância lidas antes de propor REITERO (148, 154 a 157, 159, 160, 170, 172 a 174, 183, 186); e item "Outros" sem
    texto no PDF, que se confere no SOL (166).
  - **Aviso de caso** (mostra o fato e pergunta; nunca é exigência sozinho): porta recuada no corredor (143); cota que mudou com o desenho
    parado (142); extintor de risco específico com capacidade menor (165); porta de correr só com o número do item, sem o termo do Anexo D
    (167; RT 11, 5.5.4.9); medida que tinha item na CIA e sumiu da planta (168, 169); área do pavimento de maior população, fora o de
    descarga (175; RT 02, 4.30); estreitamento que o laudo não cita (177); lotação máxima como compensatória, cuja placa é exigida na
    instalação (178; RT 12, 5.4.2.3.1); quadro de áreas depois de trocar a determinante (179); rótulo mandado retirar que ficou no corte (180);
    subsolo com escada e sem área de resgate, dispensada na escada comum (192; RT 11, 5.7.1.3 e 5.7.7.1); 140 m por área técnica em pavimento
    com população (193; RT 11, Tabela 3, Nota F).
- **Lições 194 a 272 (aprovadas em 30/12/2026; `licoes_194_272.py` e `populacao_rotulos.py`).** 149 propostas, com as repetidas juntas. Mesmo
  formato: quando vale, caso de origem e quando **não** vale. Situação diferente da do processo: desconsiderar.
  - **Erro do robô corrigido na causa:** "mesmo texto" só depois de comparar as palavras (195); população soma só os compartimentos, com total,
    limite do laudo e quadro de saída à parte (196, 197); F8 lido como F-8 (200); item "Outros" vazio também no fim da CIA e na revisão final
    (201); compensatórias com o título em maiúsculas e rede seca como compensatória própria (202, 203); item com três dígitos (204); cotas de
    dois dígitos e de onde até onde vai cada uma (207, 208).
  - **Modo de conferir:** norma citada sem item ou com item de outro assunto (205, 206); documento, pelo campo do SOL e pelo próprio arquivo
    (219 a 224, 229); recorte no lugar citado, sem carimbo nem repetição (215 a 218); viatura na via pública ou no lote (225; RT 10, 5.1.2 e
    5.1.3); medidas em vermelho também nas camadas (227); carga de incêndio (228); Anexo D ligado só à porta ao lado (230); percurso por
    pavimento, compartimento e cor (232, 235, 241, 244, 250); hidrante, alarme e extintor numerados (234, 242, 256, 260); não representado:
    representou? atende? (246); transformador (251; IT 37); escada de silo (252, 257; RT 22, B.6.5.1); escala do carimbo (254); afastamento
    pela altura da parede (255); área de resgate por pavimento (258; RT 11, 5.7.1.3.1); exclusão de área (259).
  - **Aviso de caso** (mostra o fato e pergunta; nunca é exigência sozinho): viatura sem cota (226), termo do Anexo D em prancha (231), divisão
    da planta fora do SOL (233), norma invocada pelo RT (236), cota do GLP (238), correção que não bastou (239), distância entre acionadores
    (240), código da placa ou número de ordem (243), limite do laudo por compartimento (245), detalhamento da rampa (247), REITERO ou FACT
    (248), marcas "INVIABILIDADE n" (262 a 264), REITERO só da representação (265), aferição na escala errada (266, 267), esclarecimento do
    RT (270), medida que saiu do campo 4 (271) e menor largura na rota (272).
  - **Fora:** a lição da NBR 13714, até o PDF entrar na base.
  - **Leitura de imagem (221, 30/12/2026; `ocr_local.py`).** ART/RRT e procuração escaneadas são lidas pelo Tesseract do servidor, sem
    internet e sem gravar o texto. A saída é só "confere", "não confere" ou "ilegível": contratante, endereço, área e assinatura na ART;
    outorgante, outorgado, assinatura e identidades na procuração. "Não confere" exige duas leituras de acordo; o resto vira pergunta. Não
    decide o item nem substitui o validar.iti.gov.br. No PC sem o Tesseract, continua "abrir o arquivo". Instalar no Ubuntu:
    `apt install tesseract-ocr tesseract-ocr-por`.
