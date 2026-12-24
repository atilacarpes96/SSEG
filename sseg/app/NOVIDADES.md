# Novidades do SSEG.exe

Cada versão tem uma seção `## <versão>`. O GitHub copia a seção da versão que está saindo para a
página da release (passo "Notas da release" do `.github/workflows/sseg-app.yml`). Escrever para o
analista: o que muda na tela e no dia a dia, sem nome de função.

## 2.20.21

- **A janela "Como funciona" não abre mais sozinha.** Quem precisar clica em "? Como funciona", que continua no título de cada tela.

## 2.20.20

- **Aviso de citação ao salvar a exigência.** O programa confere se o item citado existe na norma e se a versão vale para a data de protocolo. Só avisa na exigência: não trava salvar, copiar nem lançar, e não gasta cota. NBR não é conferida.
- **Imagem na resposta do Claude.** Quando ajuda a entender, ele mostra até 3 imagens: página ou figura da norma e trecho da planta do processo. Clique para ampliar. Prancha inteira e carimbo não aparecem.
- **"O caso" com F-6:** havendo F-6 predominante, a tabela usada é a da F-6, mesmo com outra marcada como definidora no memorial. Vale também na pré-análise e na revisão final.
- "O caso" mostra a altura ascendente, que também pode ser corrigida, e diz qual das duas alturas definiu a coluna. Dois CNAEs da mesma divisão não aparecem mais como empate.
- Os pontos novos da pré-análise aparecem mesmo quando a leitura das pranchas falha.
- "Conferir plantas" (em teste, só para o Sd Carpes): o quadro diz quais pranchas não baixaram do SOL e, por isso, não foram olhadas.

## 2.20.19

- "Conferir plantas" (em teste, só para o Sd Carpes): o quadro "Achados da planta" mostra quanto a conferência gastou em % da cota (5 horas e semana), e o botão "Conferir o resto" mostra a estimativa antes do clique.

## 2.20.18

- "Conferir plantas" (em teste, só para o Sd Carpes): botão "Conferir o resto", com o custo e o tempo estimados, manda ao Claude só os recortes que ele ainda não viu. Os achados novos se somam aos antigos sem perder as marcas, e prancha nova faz ele olhar só ela.

## 2.20.17

- "Conferir plantas" (em teste, só para o Sd Carpes): planta que o Claude já olhou não é paga de novo. O botão só volta quando entra prancha nova ou quando a conferência falha.

## 2.20.16

- "Achados da planta" (em teste, só para o Sd Carpes): o quadro não pisca mais nem recarrega os recortes a cada marca no checklist.

## 2.20.15

- **Em teste, só para o Sd Carpes e só na reanálise:** botão "Conferir plantas". Outro Claude olha recortes das pranchas enquanto o analista trabalha e devolve os "Achados da planta", com recorte e grau de certeza, para marcar "Procede" ou "Não procede". Nada vai para a CIA sozinho. Para os demais, nada muda nesta versão.

## 2.20.14

- **A pré-análise agora sai com as pranchas lidas.** Ao clicar em "Começar análise" ou "Começar reanálise", o programa primeiro baixa as pranchas do SOL e depois refaz a pré-análise. Antes ela saía sem as pranchas, e as conferências de planta da reanálise (população, portas que mudaram, quadro de áreas, isolamento) ficavam de fora.
- **Lição nova chega ao processo aberto.** Se entrou lição nova depois da pré-análise, ela é refeita ao começar. A tela avisa o motivo.

## 2.20.13

- **Lacuna da notificação em vermelho até ser preenchida.** Trecho [entre colchetes] (ex.: "[confirmar a ocupação da lavanderia: D-1]"), "____", "XX m²" ou "???" no texto fica destacado em vermelho no cartão do chat e na coluna CIA, com o aviso "Falta preencher". Copiar o item, copiar a medida, copiar a CIA e Lançar no SOL ficam travados até preencher. A linha fechada da coluna CIA mostra "✎ preencher".
- **Fala do chat no texto em laranja.** Menção ao analista ou ao Claude, pergunta ("80 cm?") ou "(conferir …)" dentro do texto da notificação ganha aviso para conferir se deve ir ao RT (não trava).
- **Uma exigência por parágrafo.** O Claude passa a separar em dois itens o texto que pede duas coisas independentes, e a revisão final aponta parágrafo longo com mais de um "Deverá" e lacuna esquecida.

## 2.20.12

- **Dispensa de anterior a 1997 como as notas**: no campo 4 do checklist, "⚑ dispensa? · não está no campo 4" fica sublinhado, e o texto da RT 05 Parte 07, item 5.4 "c" aparece ao deixar o mouse em cima, no mesmo balão das notas. A tabela não estica mais para o lado.

## 2.20.11

- **Observação da dispensa (anterior a 1997) quebra a linha** no campo 4 do checklist, em vez de esticar a tabela para o lado.

## 2.20.10

- **Hidrantes e chuveiros de prédio anterior a 1997 em amarelo.** Em existente regularizada com construção anterior a 1997 (e sem F-6), a falta de hidrantes/mangotinhos ou chuveiros no campo 4 deixa de aparecer em vermelho: fica "⚑ dispensa? · não está no campo 4", com a observação da RT 05 Parte 07, item 5.4 "c" e o que conferir (regularizada até 28/04/1997 e sem o sistema instalado).
- **Quadro do laudo com o Sonnet.** No teste, o Haiku trocou medida e deixou compensatória sem dono; o quadro automático passou para o Sonnet.

## 2.20.9

- **Quadro do laudo de inviabilidade já pronto no checklist.** Quando o laudo vem em texto corrido, o servidor monta o quadro (medida · o que é inviável · compensatória) sozinho na preparação da caixa, com trechos copiados do laudo e conferidos palavra por palavra no texto. Linha com ⚠ tem trecho que não bateu igual com o laudo: conferir no laudo. O botão "montar o quadro" continua para quando o quadro ainda não estiver pronto.

## 2.20.8

- **Ajuste de cartão mais claro na conversa.** O pedido aparece numa linha ("✎ Ajuste no cartão: …"), sem a instrução inteira que vai ao Claude (abre se clicar). A resposta traz o botão "Ver o texto novo", que rola até o cartão e o destaca. Se o texto já estava na CIA, avisa que a coluna CIA só muda ao clicar "Salvar na CIA".

## 2.20.7

- **Nº da análise certo na página do processo.** Reanálise que ainda não ganhou linha nova na planilha aparecia como "1ª análise" ao lado do código (A00046913AA002). Agora conta as CIAs que o SOL já tem e mostra "2ª análise", como a lista do Início.

## 2.20.6

- **Fim do aviso "Failed to remove temporary directory" ao atualizar.** O PDF aberto pelo SSEG (Foxit) iniciava o serviço de IA do Foxit, que prendia um arquivo da pasta temporária do programa. Agora o leitor abre sem essa ligação, e as pastas que sobraram das vezes anteriores são apagadas sozinhas.

## 2.20.5

- **Exigência nova na reanálise ganha amparo legal**: quando você decide notificar algo que nenhuma CIA anterior apontou, o Claude fecha o texto com "Exigência não apontada na análise anterior, notificada com base no poder de autotutela da administração pública, conforme o Art. 2º, § 2º, da Portaria CBMRS/DSPCI n.º 010/2018." A revisão final aponta quando falta.
- **A Portaria 010/2018 abre pelo link**, como as RTs. "Art. 2º, § 2º, da Portaria…" abre o PDF no artigo (o § no meio não troca mais a norma do link).

## 2.20.4

- **Item de norma no "Conferir na planta" vira link**: "item 5.4.1.3.1 da RT 12/2021" na pergunta abre o PDF na página, como no texto da conversa. O Claude passa a escrever a norma ao lado do item nessas perguntas.

## 2.20.3

- **Riscos específicos na lista do item da exigência**: os riscos do processo (GLP, líquidos inflamáveis, caldeiras…) e o isolamento de risco, quando marcado, aparecem com o nome do SOL.
- **A prancha se marca sozinha** quando o texto da exigência fala em planta baixa, corte, implantação, planta de situação/localização ou fachada ("marcada pelo texto"). Desmarcando, vale a sua marcação.

## 2.20.2

- **Definidora com depósito "J-1 a J-4" agora mostra a coluna do J**: o SOL não diz a divisão exata do depósito, só o grau de risco. O quadro lê pelo risco (alto → J-4, médio → J-3, baixo → J-2) e avisa para conferir a carga de incêndio antes de contar.
- **Reabrir o processo refaz o quadro "O caso"**: antes ele ficava guardado enquanto o programa estava aberto, e uma correção que chegava pelo GitHub só aparecia fechando o programa.

## 2.20.1

- **Campo 4 × tabela mostra a norma citada em cada medida**, com a conferência que a pré-análise já fazia: a norma citada contra o índice, pela data de protocolo. ✓ bate; ! versão diferente ou nenhuma citada, com o motivo embaixo e o botão "conferir norma" (o Claude confere a vigência e, se proceder, redige o "Adequar norma utilizada").
- **Medidas a mais no campo 4 viram linhas do quadro**, com a norma citada conferida do mesmo jeito (a falta delas não se notifica, mas a norma errada sim).
- **Modelo do banco no chat voltou a funcionar no programa**: o SSEG.exe não levava uma parte do Python (difflib) que a comparação usava, e aparecia "falta o banco_modelo.py". A anotação "✅ conferido…" do banco não entra mais como texto do modelo.

## 2.20.0

- **Checklist novo: "O caso" em quadros.** Logo abaixo das pendências, montado pelo programa a partir da pré-análise, sem gastar Claude:
  - **Linha do tempo**: protocolo, CIAs, aprovação e recursos, com a RT 01 e a norma de hidrantes que valem pela data de protocolo.
  - **Por que esta tabela**: situação, área e altura levam à tabela e à coluna, com a mesma rota da pré-análise. Corrija a área ou a altura ali mesmo e a rota é refeita na hora; nada é gravado, e "voltar ao declarado" desfaz.
  - **Campo 4 × tabela**: cada medida da linha com ✓ no campo 4, ✗ falta ou ⚑ nota (o texto aparece ao passar o mouse). Na que falta, "notificar" pede a notificação ao Claude. Medida a mais no campo 4 aparece embaixo, como "não se notifica".
  - **Ocupação definidora**: as predominantes com o grau de risco. Se houver empate, as tabelas das hipóteses lado a lado, com as medidas que mudam em destaque. Em cada célula com nota, marque ✓ (a nota vale para o caso, a medida conta) ou ✗ (não conta): a contagem do critério (b) sai das suas marcações, e "Registrar como definidora" grava a decisão no registro do processo.
  - **Laudo de inviabilidade** deferido em quadro prático: medida · o que é inviável · compensatória a conferir em planta e no campo 4. Laudo com rótulos ("INVIABILIDADE 1 >>> / COMPENSATÓRIA 1 >>>") é partido pelo programa; laudo em texto corrido tem o botão "montar o quadro" (o Claude monta uma vez, com trechos do laudo, e o quadro fica gravado no processo). Continua o aviso quando laudo e campo 4 não batem.
- **Fluxo por fase**, com barra de progresso; a fase concluída fica recolhida. As medidas ganharam a contagem de itens vistos.
- **Notificação tirada do banco mostra o que mudou.** Quando o Claude parte de um modelo validado, o programa põe o texto do banco ao lado do texto final: verde é o que foi acrescentado, riscado é o que saiu. Embaixo vem o mesmo cartão editável, com "Pôr na CIA".
- **"Pedir ao Claude" no cartão da notificação**: escreva o ajuste ali mesmo e a resposta troca o texto no próprio cartão (marcado "ajustado pelo Claude a seu pedido"), em vez de abrir outro. Quem salva na CIA continua sendo você.
- **"Notificações parecidas já lançadas no SOL"**: o Claude pode trazer, das CIAs já emitidas (base do SOL, todos os analistas), notificações reais sobre o mesmo assunto, primeiro as da mesma divisão, cada uma com "usar como base".
- **Minuta de CT ou de recurso** com cada ponto e a sua conclusão (ponto sem conclusão em vermelho), texto editável e contador de 2000.
- **Passo a passo** (fiscalização, atualização de PPCI) com o fundamento de cada passo, e **vigência pela data de protocolo** desenhada numa linha do tempo.

## 2.19.0

- **Tabela de exigências desenhada no chat.** Quando o Claude mostra a tabela de uma divisão (Tabela 5 ou 6X, do Decreto ou da RT 05 Parte 07), o programa desenha a coluna do caso como na norma: medida por medida, exigida, exigida com nota ou não exigida, com a contagem em cima. As células saem da transcrição conferida, nunca do Claude.
- **Nota ao passar o mouse.** Na célula "Exigida · nota 4", passe o mouse para ler o texto da nota. A nota decide se a medida entra na contagem, e aplicá-la continua sendo do analista. Embaixo da tabela, as notas gerais e o botão PDF da tabela.
- **Notificação do Claude corrigível no próprio chat.** O cartão de notificação ganhou o botão **Editar**: corrija a medida, o fundamento e o texto ali mesmo. Se o texto já está na coluna CIA, **Salvar na CIA** troca o texto final daquele item; se ainda não está, **Pôr na CIA** leva a versão corrigida como texto final (sem corrigir, vai como rascunho, como antes). "texto original" volta ao que o Claude escreveu.

## 2.18.7

- **Reanálise começa numa conversa limpa.** Ao clicar em "▶ Começar reanálise", a conversa da rodada anterior sai da janela e uma linha marca onde começa a desta. Nada se perde: a conversa antiga fica guardada na pasta do processo.
- **Hora em cada mensagem.** Passe o mouse sobre uma mensagem do chat para ver o dia e a hora em que ela foi enviada ou recebida.

## 2.18.6

- **A caixa de um analista não aparece mais no Início do outro.** Quando um analista atualizava a caixa no PC dele, os processos dele apareciam como "Na caixa do SOL" na lista do administrador. Agora cada leitura da caixa leva o nome de quem leu, e cada um vê só a própria caixa.
- **Para quem não é o administrador, saem o chip "SOL" do topo e o cartão "Login do SOL".** Os dois mostravam a sessão do SOL do servidor, que é a do administrador. Você entra no SOL no seu Chrome, como sempre.
- **O botão "Conferir" da Instalação não fica mais travado** com o erro "Cannot set properties of null".

## 2.18.5

- **Concluir processo funciona para todos os analistas.** Quem não é o administrador recebia "só o administrador do servidor" ao concluir. Agora o programa guarda o memorial e baixa a CIA (ou confere o CA) na aba do SOL em que você entrou, no seu Chrome, e sobe tudo ao servidor, igual à leitura da caixa.

## 2.18.4

- **Correção feita pelo seu Claude chega primeiro para você.** Quando o Claude do seu PC corrige um erro do programa e manda a correção ao servidor, em alguns minutos sai um SSEG.exe só seu com ela: o programa oferece "Atualizar o programa" como sempre. Depois de conferida no servidor, a correção entra na versão de todos e o seu programa volta para a versão geral na próxima atualização.

## 2.18.3

- **Lançar no SOL funciona mesmo sem ter clicado em Atualizar antes.** Quem ainda não tinha a caixa do SOL lida no PC recebia "Não sei o id da análise deste processo no SOL". Agora o programa lê a caixa sozinho, na aba do SOL em que você entrou, e segue com o lançamento. Se o processo não estiver na sua caixa do SOL, ele avisa, porque o SOL só deixa lançar na análise distribuída para você.

## 2.18.2

- **Notificações: a contagem agora bate com a planilha de distribuição.** No topo aparecem as análises concluídas (CIA + CA, como os "analisados" da planilha), separadas em 1ª análise e reanálises, e quantas foram aprovadas e quantas reprovadas. Antes só apareciam as CIAs, que são só as reprovadas.
- "Só a 1ª análise" passa a seguir a ordem das análises no processo (antes seguia a ordem das CIAs).
- Lista de analistas com o nome sempre em maiúsculas, quem analisou no último ano primeiro.

## 2.18.1

- **Notificações: filtro pelas normas da época.** "Normas da época (pelo protocolo)" separa os processos pela data em que foram protocolados para a 1ª análise, que é o que decide a norma aplicável. "Normas de hoje" deixa só os processos que já caem em todas as normas vigentes (protocolo desde 05/11/2025). Há também "Sob a RT 01/2024" (desde 01/01/2025), "Sob a RT 01/2022" (até 31/12/2024) e os marcos das IT 2025 e da IN 066.
- **Filtro "Norma citada":** conta só as notificações que citam a norma no texto (RT 11, RT 14, NBR 13714, RT SOL…), com o número de citações ao lado.

## 2.18.0

- **Nova aba Processos > Notificações: o que o setor mais notifica.** Todas as CIAs da base (mais de 10 mil, desde 2020) contadas por medida. Clicando numa medida aparecem os itens: a opção pronta do SOL ou, no "Outros", o assunto do texto (largura das saídas, escada, distância a percorrer…), com a % das CIAs que trazem cada um e exemplos de texto.
- Gráficos de pizza mostram onde caem as notificações (cadastro, medidas, elementos gráficos, envolvidos) e as CIAs por grupo de ocupação. Há ainda os 15 itens mais notificados e uma tabela por ocupação, com a média de notificações por CIA e as medidas que mais caem.
- Filtros: período, só 1ª análise ou só reanálises, analista (você ou o setor inteiro) e ocupação. A contagem é feita pelo servidor, sem IA.

## 2.17.6

- **O palpite da IA local volta a aparecer no quadro azul.** Embaixo do palpite de cada exigência de planta vem uma linha tracejada, "IA local (4 passos)", com o que ela achou (cumpriu, não cumpriu ou não sei), a confiança e o porquê. Em "o que ela leu na prancha" aparece o que ela transcreveu de cada trecho. Ela não muda a cor do cartão nem o julgamento do Claude: serve para ver como a IA local se sai. Tua conferência fica gravada ao lado e serve de gabarito para ela.
- O servidor prepara esse palpite sozinho nas reanálises da caixa (8h, 12h e 16h). Leva cerca de 1 minuto por exigência e roda depois da preparação normal.

## 2.17.5

- **Claude mais curto no chat.** As respostas vêm enxutas, para serem lidas inteiras: só o que muda a decisão, o fundamento em uma linha, sem introdução nem repetição. Se quiser mais, é só pedir. O texto da notificação para o RT continua completo e bem explicado.

## 2.17.4

- **Rodada nova, tela limpa.** Ao clicar em ▶ Começar reanálise, as notificações e as perguntas amarelas da rodada anterior (gravadas até o dia da última CIA) saem da tela. Não se apagam: ficam guardadas no registro do processo (analise.json). O que você escreveu depois da CIA, já nesta rodada, fica. Um aviso diz quantas saíram.
- **Pergunta importante não se perde.** As perguntas amarelas antigas que ficaram sem resposta vão junto ao Claude no "Começar"; ele repergunta, no amarelo novo, só as que ainda valem.

## 2.17.3

- **Rodada nova, coluna CIA limpa.** Ao clicar em ▶ Começar reanálise, as notificações escritas até o dia da última CIA saem da coluna "CIA em construção". Elas já estão na CIA emitida e não se apagam: ficam guardadas no registro do processo (analise.json). As que você escreveu depois da CIA, já nesta rodada, continuam na coluna. Um aviso diz quantas saíram.

## 2.17.2

- **Começar reanálise sem o paredão de texto.** O que o programa manda ao Claude (pré-análise, resumo, camadas) aparece como uma linha só, "▶ Começar a reanálise (enviado pelo programa · ver)". O texto inteiro só abre se clicar.
- **Na tela fica só o que é para interagir:** o quadro azul (palpites) e, logo abaixo, o quadro amarelo do Claude com o que conferir na planta. O Claude não escreve mais a abertura em texto corrido; termina só com a linha "Próximo passo".

## 2.17.1

- **Quadro azul mostra as cores dadas pelo Claude.** Exigência que o Claude julgou sem recorte de planta (remissiva, campo 4, cadastro, laudo) caía na linha cinza "Sem palpite (não foi preparada)", e o resumo dizia "4 cumpriu, 2 conferir" sem mostrar nada. Agora cada uma ganha o seu cartão, com a cor, o porquê e os botões da tua conferência.

## 2.17.0

- **Um botão só para começar: ▶ Começar reanálise** (ou **▶ Começar análise**, na 1ª). Ele faz a ordem inteira sozinho: refaz a pré-análise se o SOL mudou, lê as camadas das pranchas, mostra o quadro azul se já houver palpites e manda ao chat numa mensagem só. Acabou o "1 Conferir palpites → 2 Mandar ao chat".
- **O chat entrega na ordem certa.** Com palpites prontos, o quadro azul aparece primeiro e o Claude vai direto às perguntas amarelas do que sobrou. Sem palpites, o Claude começa pelas perguntas amarelas e deixa o julgamento das exigências para depois das tuas respostas.
- **Toda resposta do Claude termina com "Próximo passo: …"**, dizendo o que fazer agora na tela (responder o amarelo, marcar o azul, redigir uma exigência).
- A 1ª análise também chega pronta: o servidor baixa as pranchas, lê as camadas e já deixa as perguntas de atenção no quadro amarelo.
- "Camadas das pranchas", "Ver palpites" e "Ver pré-análise" continuam como links abaixo do botão, só para olhar.

## 2.16.0

- **A reanálise chega pronta.** Quando o processo entra na tua caixa, o servidor já baixa os despachos (recurso, inviabilidade, CT), as plantas da CIA anterior e as novas, e manda a IA local do PC de casa dar a cor de cada exigência. Com o PC de casa desligado, tenta de novo na leitura seguinte da caixa (8h, 12h e 16h).
- **Etiqueta na lista de processos.** 🔵 "Palpites 5✓ 3? 0✗": o quadro azul está pronto, comece por ele. ⏳ "Palpites na fila": tem os fatos, falta cor em algum item. 🟡 "Só pré-análise": a IA local não rodou, e o Claude dá a cor no chat.
- **Botões da reanálise na ordem do trabalho:** 1 "Conferir palpites" mostra o quadro azul sem chamar o Claude (sem gastar uso) → 2 "Mandar ao chat" leva só o que sobrou. O "Camadas das pranchas" virou link logo abaixo. Ao abrir uma reanálise com palpites prontos e o chat vazio, o quadro azul já aparece.
- **Primeira fala do chat resumida:** o que houve desde a última CIA (recurso, laudo, CT), o placar do quadro azul e os itens a conferir; depois o quadro azul. O amarelo fica para o que não é exigência da CIA ou para o que depende da tua leitura da planta.
- **Sem IA local, o Claude dá a cor no quadro azul**, em vez de transformar cada exigência em pergunta amarela. O cartão diz "Julgado por Claude".
- **Nada se perde na sincronização:** quando a análise muda no PC e no servidor, os dois lados se juntam (rascunhos, pendências), e o que foi apagado de propósito não volta.

## 2.15.2

- **Medida com mais de 2.000 caracteres.** No "Lançar no SOL", quando as exigências de uma medida passam do limite da caixa, as que têm prancha marcada ("erro na prancha") vão para a caixa da prancha, a maior primeiro, até a medida caber. A medida ganha a linha "Demais inconformidades desta medida lançadas em <prancha>", e a prancha mostra no lançamento quais itens recebeu. Caixa que continua acima de 2.000 vem desmarcada e com o botão "Pedir ao Claude para enxugar".
- **Enxugar com o Claude.** Na coluna CIA, a medida acima de 2.000 mostra o que vai para cada prancha no lançamento e o link "enxugar com o Claude": ele reescreve as exigências mais curtas, sem tirar fundamento nem o fato, e o texto volta como rascunho no mesmo item para você conferir e salvar.

## 2.15.1

- **Imagem em todos os campos que vão ao Claude.** Nos quadros amarelos (perguntas, "conferir na planta", observações), nas respostas das pendências, no pedido de alteração da revisão final e na caixa de cada exigência da CIA: Ctrl+V com um print ou arrastar a imagem para o campo. A miniatura aparece embaixo, o texto ganha a marca `[imagem: …]` e o Claude abre a imagem para entender o que você pediu. A imagem fica na pasta do processo (não sobe ao servidor nem ao GitHub), e a marca nunca vai para o texto copiado ou lançado no SOL.

## 2.15.0

- **A IA local lê a planta quando o texto virou desenho.** Há projetista que manda o PDF com as letras convertidas em traço: aí o "Camadas das pranchas" não consegue ler área, população, ocupação, largura nem distância, e só dizia "conferir na planta". Agora, no PC com a IA local ligada, o quadro mostra o botão **◆ IA local · Ler com a IA local**.
- **Como funciona:** o programa acende só a camada da saída de emergência de cada planta baixa, recorta onde ela desenha e manda a imagem à IA, que só **transcreve** o que lê (não julga nada). O script confere o texto transcrito com as mesmas regras de sempre: o que a Nota 02 pede (largura, ocupação, área e população) e a distância da Nota 01. O resultado aparece num quadro azul, à parte, como palpite: confira na planta.
- **Tempo:** perto de 1 minuto por pedaço de imagem; uma planta pequena é um pedaço, uma grande até uns 6. Fica guardado: abrir de novo é na hora.
- **No PC sem a IA**, o quadro só avisa que o texto virou desenho e que o PC com a IA pode ler.

## 2.14.5

- **Resposta dos palpites com imagem.** Em cada exigência do quadro azul da IA local, junte um print ou recorte para mostrar o que ficou errado: botão "+ imagem", Ctrl+V no campo de texto ou arrastar a imagem para o cartão (até 4 por exigência; o × tira). Em "Mandar respostas" as imagens vão ao chat junto com a sua conferência e ficam gravadas na pasta do processo; no "Sincronizar processos" sobem ao servidor, onde servem para corrigir a IA local. Ao reabrir o processo, as imagens já mandadas aparecem de novo no cartão.

## 2.14.4

- **Celular com dois PCs abertos:** o PC em que você ligou o espelho por último fica com o celular, e o outro solta o túnel sozinho ("Celular passou para o SSEG.exe de …"). Acabou o "a porta 8765 do servidor está presa a outro PC" repetindo a cada 20 s. Para trazer o celular de volta a um PC: desligue e ligue o espelho nele.
- **Menos comandos bloqueados no chat:** os scripts do SSEG chamados pelo caminho completo do clone (`python C:/.../SSEG/sseg/scripts/sseg.py resumo`) passam sem pedir; o conector de documentos do claude.ai, que não serve à análise, deixa de ser oferecido ao Claude desta janela.

## 2.14.3

- **"Memorial descritivo" já vem verde quando a pré-análise conferiu.** Se a medida está no campo 4 e a norma citada bate com o índice na data de protocolo, o item "Memorial descritivo" da medida fica verde sozinho, com a etiqueta "script" (passe o mouse para ver a norma). Vale para Iluminação, Sinalização, Brigada e as outras que na L.2 são "só memorial". O seu ✓/✗ continua mandando.
- **Fica sem marca e continua com você:** medida com laudo de inviabilidade (o memorial inclui as compensatórias), norma que não bate (!!) e processo sem a data de protocolo na pré-análise.

## 2.14.2

- **A caixa da CIA não esconde mais o rascunho novo do Claude.** Quando você mexia na caixa de um item sem salvar e depois pedia ao Claude para trocar o texto, a caixa continuava com o texto antigo, embora o chat mostrasse "✓ na CIA". Agora o texto novo aparece na caixa. A sua edição não salva fica logo acima, em "sua edição não salva", com os botões "voltar a minha edição" e "descartar".
- **Edição não salva presa a um processo só.** Texto digitado e não salvo no item 1 (ou numa pendência) de um processo não aparece mais no item 1 de outro processo aberto depois.

## 2.14.1

- **Azul no checklist para o que depende de um palpite da IA local.** Na reanálise, o item cuja conferência está num palpite do quadro azul fica com faixa e etiqueta azuis ("◆ palpite da IA nº 2"). Quando você responde o palpite, o Claude troca para verde ou vermelho.

## 2.14.0

- **Checklist com cor: o que foi batido no chat já aparece como conforme, exigência ou falta ver.** Na janela do processo, cada passo do fluxo e cada item das medidas ganha uma faixa e uma etiqueta: verde (conforme), vermelha (vira exigência) ou amarela (falta ver). Quem marca é o Claude, logo que conclui o item na conversa, com o porquê (passe o mouse na etiqueta). Exigência que ele grava ligada a um item deixa o item vermelho e diz qual é (e3, e4…) na coluna CIA.
- **O seu ✓/✗ continua mandando.** Se você marcar igual, a etiqueta do Claude some; se marcar diferente, ela fica com "≠" para você ver a divergência. No resumo de cada medida, as bolinhas contam o que só o Claude marcou.
- **Palpites da IA local com o porquê no título** ("Parece cumprida: cota lida 1,4 m, exigido mín. 1,2 m"; "Inconclusivo: a IA também diz cumpriu na planta anterior") e uma linha a mais no "o que a IA disse que leu": a conta do programa com a cota que a IA leu.

## 2.13.9

- **Palpite mais cauteloso quando quem classificou foi a IA local.** Medido em 18/11/2026 nas reanálises da caixa: a IA local acertou todas as exigências de documento e de cadastro, mas confundiu "valor escrito", "desenho" e "tinha de passar a existir" em metade das exigências de planta. Enquanto isso não melhora, o palpite dessas exigências sai no máximo como "fraco", nunca verde ou vermelho.
- **Melhor escolha do lugar na planta:** palavra comum da exigência ("mesma", "camada", "cada"…) não serve mais de ponto do recorte, e a palavra em MAIÚSCULAS na exigência (o nome do ambiente, como "MOEGA") vem primeiro.

## 2.13.8

- **A IA local classifica sozinha as exigências da reanálise.** Antes, quem dizia onde olhar em cada planta era o Claude, na conversa. Agora, no PC com a IA local, o programa faz tudo em segundo plano: a IA lê a CIA, diz o tipo de cada exigência e a palavra da planta onde ela se confere, e o programa confere se a palavra existe mesmo na prancha. O quadro azul mostra "A IA local está lendo as exigências…" enquanto isso. O Claude só apresenta o quadro.
- **Resumo dos scripts e da IA local junto da pré-análise** (resumo-ia.md na pasta do processo). Documento de envolvido que diverge do SOL, carimbo de assinatura sem certificado e achado das camadas vão ao chat no passo 2; o Claude transforma em pergunta amarela. Os palpites das exigências ficam no quadro azul.

## 2.13.7

- **Certificado digital dos documentos também no PC.** A conferência das assinaturas dos documentos dos envolvidos (ART/RRT, procurações) lia o certificado só no servidor, porque o Poppler do Windows vem sem o programa que faz isso (pdfsig). Agora o PC usa o pyHanko, que o instalador põe no Python junto com o PyMuPDF. Nos 20 documentos da caixa de 17/11/2026 o resultado foi igual ao do servidor: quem assinou, quando, se o arquivo foi mexido depois e se é só carimbo impresso de "assinado com gov.br", sem certificado.

## 2.13.6

- **PPCI de outro analista que caiu na sua caixa agora tem o prazo da planilha.** Quando a linha da planilha ainda está aberta (sem conclusão), é a mesma análise que só mudou de mãos: vale a data de distribuição dela, e o vencimento sai igual ao da planilha. Antes o prazo ficava em branco e só aparecia "N dias no SOL", que conta outra coisa.
- Se a linha da planilha já está concluída, ela é da análise anterior do outro analista e continua sem contar. O prazo aparece quando a planilha trouxer a linha nova.

## 2.13.5

- **Botão "Última CIA" junto dos elementos gráficos.** Na reanálise, ao lado de Planta baixa, Implantação e Corte, aparece "Baixar Última CIA (data)": baixa do SOL, pela aba em que você já entrou, o PDF da CIA anterior para a pasta do processo e abre no leitor de PDF. Depois o botão vira "Última CIA (data)" e só abre. O texto fica ao lado (cia-ultima.txt), e o Claude e os palpites leem dali.
- Primeira análise não tem o botão.

## 2.13.4

- **O laudo de inviabilidade vai junto quando você inicia a análise.** O passo 2 ("Revisar e mandar pro chat") leva, além da pré-análise, as medidas do campo 4 marcadas com inviabilidade (total ou parcial) e o texto do laudo que está no SOL, com o lembrete de que a compensatória tem de estar no campo 4 e em planta e de que o que o laudo dispensa não vira exigência. Antes, o Claude só via o laudo se lembrasse de procurar.
- A janela do passo 2 avisa o que vai junto: "a pré-análise, o laudo de inviabilidade (N medida(s) marcada(s)), as camadas…". Processo sem laudo não muda nada.

## 2.13.3

- **Pré-análise em passos numerados**, no mesmo desenho do "1 Revisão final / 2 Lançar no SOL" da CIA: **1 Camadas das pranchas** (script: baixa as pranchas e confere as camadas) → **2 Revisar e mandar pro chat**. Uma frase embaixo diz por onde começar.
- **Uma mensagem só ao chat.** Se o passo 1 foi feito, o passo 2 leva junto a pré-análise e as camadas (o botão 1 mostra "✓ N achado(s)"); na reanálise, leva também o pedido dos palpites da IA local, como antes. Ao fechar as camadas, o botão principal já é "Continuar: 2. Revisar e mandar pro chat".
- "Refazer pré-análise" e "Pedir os palpites de novo" ficam como links menores, embaixo dos passos.

## 2.13.2

- **O corretor da revisão final passa a usar o Opus 5.5.** O Fable 5.2 saiu (decisão do Átila, 17/11/2026): a cota dele acabava antes e travava a correção. A regra da 2.13.1 de trocar de modelo quando o Fable ficava sem cota deixou de ser necessária e saiu.

## 2.13.1

- **A correção da revisão final não trava mais quando o Fable 5.2 fica sem cota.** O corretor das exigências usa o Fable 5.2, o modelo mais forte. Quando a cota semanal dele acaba ("out of usage credits"), o Claude chama o corretor de novo com o Opus 5.5 e avisa numa linha que o texto saiu do Opus. Antes, a correção parava e pedia para recarregar créditos.

## 2.13.0

- **Palpites da IA local também em prancha com o texto convertido em desenho.** Quando o PDF da prancha não tem texto (cada letra virou traço, como no corte que só mostra "1215" desenhado), não havia onde apontar o recorte e a exigência ficava sem palpite. Agora, em exigência de valor ("altura descendente de 12,15 m"), a IA local lê as cotas da prancha uma a uma, duas vezes cada, e o programa procura o valor: 12,15 m, 12.15 e 1215 (em centímetros) contam como o mesmo número.
- **O palpite sai no máximo como fraco**, porque o método é novo. Achou o valor na planta nova e não na anterior: "Palpite fraco: Cumpriu", com o recorte das duas. Achou nas duas: inconclusivo (o valor já estava lá). Não achou: inconclusivo, nunca "não cumpriu", porque a cota pode ter ficado fora do filtro.
- **Na primeira vez demora** (uns 7 segundos por cota, e um corte tem perto de 100), mas a leitura fica guardada ao lado da prancha: outra exigência na mesma prancha não lê de novo.

## 2.12.0

- **Botão "Baixar elementos gráficos"** na faixa de cima do processo, ao lado de "Memorial SSEG". É um script, sem IA, e serve a qualquer PC. Ele traz do SOL, pela aba em que você já entrou, os elementos gráficos **ativos** do processo (na reanálise, só os que ainda não estão na pasta) e guarda na pasta do processo, subpasta `plantas`.
- **O arquivo fica com o nome que aparece no SOL**, no lugar do nome sem sentido que o botão de baixar do SOL dá: "Planta baixa - Pavilhão (2678394).pdf", "Corte AA (2667635).pdf". O número no fim é o do arquivo no SOL.
- **Depois de baixar, aparecem os botões Planta baixa, Implantação e Corte.** Cada um abre as pranchas daquele tipo no leitor de PDF do computador; com mais de uma planta baixa, abre todas. Fechou sem querer? É só clicar de novo: a prancha continua na pasta.
- **A mesma pasta serve às Camadas das pranchas e aos Palpites da IA local**, que não baixam de novo o que já está lá. As pranchas baixadas antes desta versão passam para o nome do SOL sozinhas.

## 2.11.0

- **Selo em cada botão dizendo quem faz o trabalho:** cinza **⚙ script** (roda aqui no PC, sem IA), azul **◆ IA local** (a IA do seu PC, que dá palpite) e laranja **✳ Claude** (vai para o chat). A legenda fica no bloco da pré-análise. Está nos botões da pré-análise, nos de mandar respostas e pedir ao Claude, na revisão final, no "Lançar no SOL" e no quadro azul dos palpites.
- **"Camadas das pranchas" confere também o número de ordem** de extintores, hidrantes e mangotinhos e acionadores de alarme (RT 05 Parte 08, Anexo A: "Junto ao símbolo, deverá ser informado o número de ordem"), só nas plantas baixas: número repetido, buraco na sequência, camada com texto mas sem número, e número que ficou fora da camada da medida.
- **Menos alarme falso nas camadas:** a coluna de legenda que se repete igual em todas as pranchas não conta mais como "a mesma medida em duas camadas".

## 2.10.0

- **Botão "Camadas das pranchas"** no bloco da pré-análise, em qualquer análise (primeira ou reanálise). O programa baixa do SOL as pranchas que faltam, pela aba em que você já entrou, e lê do próprio PDF o nome de cada camada, a cor dos traços e o texto que está dentro dela. Depois cruza com o campo 4. Não usa IA: o que aparece é o que está gravado no PDF.
- **O que ele aponta:** medida do campo 4 sem camada própria (e onde está o texto dela), a mesma medida espalhada em várias camadas, texto de uma medida na camada de outra, camada da saída sem ocupação, área ou população (Nota 02 do 6.3.6.1.2.4 da RTISOL), medida que só se confere no memorial desenhada em planta sem laudo, planta baixa sem camadas e prancha com o texto convertido em desenho (aí ele diz para conferir na planta, em vez de acusar falta).
- **Achados e observações.** Num teste com 40 primeiras análises, ele achou o problema de camada em 19 das 20 CIAs que cobraram camada. O que saiu quase igual nas CIAs que não cobraram (falta do texto "DMP", cor, viaturas e isolamento sem camada) fica separado, como observação.
- **São fatos, não exigência.** "Mandar ao Claude" leva o resultado para a conversa; o Claude escolhe o modelo do banco e confere o item antes de propor a notificação, e quem decide é você.
- **O instalador passa a instalar o PyMuPDF** (20 MB, no Python do PC), que é o que lê as camadas do PDF. Se faltar, o botão tenta instalar uma vez.

## 2.9.0

- **Quadro azul: palpites da IA local na reanálise.** Num PC com a IA local ligada (Ollama com o modelo de visão; hoje só o PC de casa do Sd Carpes), ao mandar a pré-análise de uma reanálise ao Claude o programa baixa as plantas pela aba do SOL em que você já entrou, o Claude classifica cada exigência da última CIA e a IA local olha o recorte da planta nova. O resultado aparece num quadro azul, diferente do amarelo das perguntas do Claude: a exigência, o que mudou no texto da prancha (comparação exata, sem IA), o palpite com o grau de confiança e os recortes da planta anterior e da nova lado a lado (clique para ampliar).
- **É palpite, não decisão.** Em cada exigência você marca Cumpriu, Não cumpriu, Em parte ou Não dá para ver, e pode escrever o que a IA errou. É a sua resposta que vai ao Claude e fica gravada ao lado do palpite, para corrigir a IA depois. O palpite só sai como firme em exigência de texto com valor (cota, distância, código), quando a resposta fica igual em três tamanhos de recorte e a IA diz "não cumpriu" na planta que recebeu a CIA. Em desenho sai como fraco; quando a IA não distingue o antes do depois, sai como inconclusivo; quando falha ou está desligada, fica sem palpite.
- **Nos outros PCs nada muda.** Sem a IA local ligada e sem palpites prontos na pasta, a pré-análise vai ao Claude como sempre. Os palpites feitos num PC viajam com a pasta do processo pelo servidor e aparecem no outro; as plantas não viajam: cada PC baixa do SOL para a subpasta "plantas" do processo, que não sai dele.
- **Botão "Palpites da IA local"** no bloco da pré-análise do checklist, para pedir o quadro fora da primeira mensagem.

## 2.8.19

- **As caixas de escrever dos quadros amarelos crescem com o texto.** No "Conferir na planta" e nas outras perguntas do Claude, no "+ escrever" de cada pergunta, na observação para o Claude e no quadro da revisão final, a caixa começa com uma linha e vai aumentando conforme você escreve, para dar para ler tudo antes de mandar. Enter continua mandando as respostas; para quebrar a linha, Shift+Enter.

## 2.8.18

- **Revisão final em duas etapas: você responde antes da correção.** O botão de revisão final mostra primeiro, num quadro amarelo como o "Conferir na planta", o que o revisor achou em cada exigência, com o fundamento e o texto atual. Em cada ponto você clica Corrigir, Manter ou Outro… e, se quiser, escreve o que quer. Depois clica "Mandar para correção". Só então o texto novo é escrito, pelo modelo mais forte (Fable 5.2), e volta no cartão de sempre com Aplicar, Ignorar, Editar e Pedir ajuste. O que você mandou manter fica registrado e não vai ao Claude. "Pedir ajuste" também passa pelo Fable 5.2.
- **CIA em construção: dá para escolher o RT e a procuração no campo "medida".** O seletor passa a mostrar os itens da seção 1 do SOL com o nome que aparece lá: "RT: <nome>" para ART/RRT, e "RU: <nome>" ou "Proprietário: <nome>" quando há procurador (é onde se notifica a procuração). No lançamento, a exigência vai direto para esse item, mesmo com o nome mudando de processo para processo. Sem o JSON do SOL na pasta, aparece "Responsável Técnico", que o lançador liga ao RT quando há um só.

## 2.8.16

- **PDF na conversa.** O botão de print (🖼) virou 📎 e aceita PDF além de print: clique e escolha, arraste o arquivo para o campo ou cole com Ctrl+V. O Claude lê o texto e vê as páginas (memorial, laudo, ART, planta, CT de outro processo). Até 3 PDFs e 24 MB por mensagem. Na janela de um processo, uma cópia fica na pasta dele ("anexo <nome>.pdf"), para o Claude reler depois sem você anexar de novo.

## 2.8.15

- **Mais espaço na tela, pensado para o Full HD do serviço.** A barra de baixo (versão, Detalhes, última mensagem e uso) subiu para a barra de cima, e a barra de cima ficou mais baixa. A caixa da conversa divide a altura com os botões, em vez de deixar um vazio em cima deles. Títulos das colunas e a faixa do processo ficaram mais baixos, e os cards da CIA ficaram mais compactos: "✓ salvo" e a contagem de caracteres foram para a linha de cima de cada card. No celular o rodapé continua embaixo.

## 2.8.14

- **O 🎤 não abre mais a barra de voz do Windows.** Quando o microfone não conseguia gravar ou o PC estava sem servidor, o programa abria a digitação por voz do Windows, que ficava parada na frente da tela e não escrevia no campo. Agora o 🎤 só avisa no registro o que falta (servidor ou permissão do microfone). Gravar e transcrever pelo servidor continua igual.
- **O 🎤 usa um microfone de verdade.** Quando o padrão do Windows era um microfone virtual (como o da Steam, que só grava silêncio), o 🎤 gravava nada e não escrevia. Agora ele pula os virtuais se houver um microfone real ligado e mostra no registro em qual microfone está gravando.

## 2.8.13

- **Dá para parar e continuar a conversa do processo depois, em qualquer PC.** No mesmo PC já era assim: fechar o processo ou o programa e abrir de novo traz a conversa na tela e o Claude lembra (2.8.11). Agora também em outro PC: a conversa salva (`conversa.jsonl`) vem pelo servidor, aparece na janela e o Claude recebe o que foi conversado antes junto da primeira mensagem, para continuar a pendência de onde parou. Os prints não vão junto, só o texto. Se a conversa continuou nos dois PCs antes de sincronizar, a sincronização junta as mensagens dos dois lados pela hora.

## 2.8.12

- **Reanálise aparece com o número certo.** Processo que voltou à caixa para a 2ª (3ª…) análise aparecia como "1ª análise" enquanto a planilha de distribuição ainda tinha só a linha da análise anterior (casos A00026160AA002 e A00049406AA001, 04/11/2026). Agora, processo que a planilha dá como concluído e que voltou à caixa do SOL aparece com o número da análise seguinte; quando a linha nova entra na planilha, ela volta a mandar.

## 2.8.11

- **Revisão final não fica mais pendurada.** O subagente revisor-cia ia para o segundo plano: a resposta saía só "já está rodando" e o bloco da revisão podia nunca aparecer (caso de 04/11/2026). Agora a revisão pede o subagente em primeiro plano; e, se algum subagente ainda estiver rodando quando a resposta fechar, a conversa continua em "Esperando o subagente … terminar" até o resultado chegar.
- **Texto de subagente não aparece mais como resposta do Claude.** O que o subagente escrevia para o Claude (ex.: o resultado cru de uma busca) saía na conversa misturado; agora só as ferramentas dele aparecem, discretas.
- **A conversa de cada processo fica salva** em `conversa.jsonl`, na pasta do processo: volta na janela depois de fechar o programa e sobe ao servidor com a pasta (para o Claude do servidor poder ver uma resposta estranha). Os prints não vão no arquivo, só quantos foram.

## 2.8.10

- **🎤 no PC grava e o servidor transcreve.** A digitação por voz do Windows (2.8.2) abria o painel azul, mas o texto não entrava no campo da janela. Agora: clique no 🎤 (fica vermelho, ■), fale, clique de novo. O áudio vai ao servidor, que transcreve com o Whisper (o mesmo do transcritor), e o texto entra no fim do campo em uns 10 s. Confira e envie. Até 5 minutos por gravação.
- Na primeira vez o programa pode pedir para permitir o microfone. Se o Windows bloquear (Configurações → Privacidade → Microfone → "Permitir que aplicativos da área de trabalho acessem o microfone"), ou se este PC não tiver servidor configurado, o botão volta a abrir a digitação por voz do Windows.

## 2.8.9

- **Reanálise concluída no mesmo dia entra na meta da semana.** Processo que voltou para outra análise, foi distribuído e concluído antes da planilha de distribuição do dia seguinte ficava com a data da análise anterior (ex.: CIA de julho) e não contava na meta nem aparecia no filtro "Meta da semana". Agora vale a saída da caixa que o SOL registrou, com o resultado dos Marcos. No dia seguinte a planilha traz a linha nova e manda como antes.

## 2.8.8

- **Links da RT 15 (Brigada de Incêndio)**, que entrou na pasta de normas: "item 5.6.4 da RT 15, Parte 01/2023", "Tabela 3 da RT 15" abrem o PDF na página. Citação da Parte 01/2022 abre a de 2023 com o aviso de versão.
- **RT nova abre pelo link sem precisar de versão nova do programa**, desde que o PDF entre na pasta de normas com o nome padrão (RTnn.pdf): o link procura o arquivo na pasta do SSEG.

## 2.8.7

- **Links da IT 25 Parte 4** (armazenamento fracionado de líquidos inflamáveis e combustíveis, que entrou na pasta de normas). "Item 47.7.3.2 da IT 25", "Tabela 4.5 da IT 25/2025", "IT 25 – CBPMESP, Parte 4" viram link e abrem o PDF na página do item. Como a numeração continua entre as Partes da IT 25, item 33 a 49 ou Tabela 4.x abre a Parte 4 mesmo sem dizer a Parte; item ou Parte que não é a 4 aparece como "sem PDF", para não abrir o arquivo errado.
- **Tabela com letra no número** ("Tabela 4.A1", "Tabela 4.B2") também abre na página da tabela.

## 2.8.6

- **Links do Anexo "L" da RT 05 Parte 1.1/2016.** "Tabela L.1", "Tabela L.2", "Tabela L.3" e "Anexo "L"" viram link e abrem o PDF da RT 05 Parte 1.1 na página da tabela (L.1 e L.2 nas págs. 44–46, L.3 na 48), não mais na lista de tabelas do começo. Vale também para as formas que o banco usa: "RTCBMRS nº 05, Parte 1.1 de 2016" (com vírgula e "de 2016") e "RT 05 P1.1/2016".
- **Tabela abre no título dela.** O link de tabela (de qualquer RT) passa a preferir a linha do título ("Tabela 1 – ...", "Tabela 4: ..."); antes podia abrir numa menção no meio do texto (a Tabela 1 da RT 11 abria na pág. 4 em vez da 30).

## 2.8.5

- **Prints na conversa.** Cole um print no campo da mensagem (Ctrl+V), arraste a imagem para ele ou clique no 🖼 (no celular, abre as fotos). O print aparece em miniatura em cima do campo (o × tira) e vai junto com a mensagem: o Claude vê a imagem, então dá para mostrar a tela em vez de descrever ("o que é esse campo?", "esse texto está certo?"). Até 8 por mensagem; dá para mandar só o print, sem texto. Na conversa, clicar na miniatura abre o print inteiro.
- **Enter envia a mensagem, Shift+Enter quebra a linha**, como no Claude Code. Ctrl+Enter continua valendo. No celular o Enter segue quebrando a linha (o teclado não tem Shift+Enter); lá quem envia é o botão.

## 2.8.4

- **Menu lateral do SOL fechado depois que o programa mexe na aba.** Toda vez que o SOL carrega uma tela nova, ele abre o menu da esquerda (Licenciamento, Central de atendimento…), que ocupa 280 px da largura. Agora, quando o programa leva a aba ao processo ("SOL: análise", "SOL: licenciamento") ou recarrega a tela depois de lançar no SOL, ele recolhe o menu no ☰. Para abrir de novo, é só clicar no ☰ do SOL. Se o F5 for seu, o SOL ainda abre o menu: o programa só fecha o que ele mesmo abriu.

## 2.8.3

- **"Itens citados" da coluna CIA sem repetição.** O mesmo item citado de dois jeitos ("5.6.2.5 da RTCBMRS nº 11, parte 1" no texto e "RT 11/2016, item 5.6.2.5" no fundamento) agora vira um link só, com o rótulo que tem o ano. Anos diferentes da mesma RT (RT 01/2022 e RT 01/2024) continuam separados, porque são versões diferentes.

## 2.8.2

- **O 🎤 volta a funcionar no PC.** O navegador embutido no programa (WebView2, da Microsoft) não faz reconhecimento de voz: o botão aparecia, mas não escrevia nada. Agora ele abre a digitação por voz do próprio Windows (a mesma do Win+H) no campo da mensagem: fale, o texto vai entrando no campo, confira e envie. Na primeira vez o Windows pode pedir para ligar a digitação por voz ou o reconhecimento de fala online (Configurações → Privacidade → Fala). Para português, o idioma do Windows (ou o do teclado) precisa estar em português do Brasil. No celular nada muda: continua o reconhecimento do Safari.

## 2.8.1

- **Revisão final: dá para explicar ou pedir alteração no texto proposto.** Cada item a decidir tem agora um campo embaixo: escreva o que quer mudar ou por que o texto atual está certo ("manter a Nota 02", "tirar a parte da planta", "o RT já justificou no memorial") e clique em "Pedir ajuste" (ou Ctrl+Enter). O Claude da conversa refaz a proposta só daquela exigência, conferindo no PDF qualquer item novo, e ela volta como um cartão novo, com Aplicar e Ignorar. Se o pedido contrariar a norma, ele diz por quê.
- **"Editar" no texto sugerido.** Corrija uma palavra direto no cartão e clique em Aplicar: vai o texto editado, com a contagem dos 2.000 caracteres.
- **Itens citados viram link também nos cartões da revisão final, da exigência e no fundamento** (antes só no texto corrido da conversa). Na coluna CIA, onde o texto fica numa caixa editável, aparece embaixo de cada exigência a linha "Itens citados", com um link por item, refeita enquanto você digita.
- "item 6.3.6.1.2, alínea b, da RT de Implantação" agora vira link: a alínea no meio não separa mais o item da norma.

## 2.8.0

- **Todo item de norma citado na conversa vira link para o PDF oficial.** "Item 5.2.2 da RT 01/2024", "RT 11/2016, item 5.4.2", "Tabela 2 da RT 01/2024", "Art. 5º do Decreto 51.803/2014": clique e o PDF abre na página em que o item começa (fora do sumário). Passando o mouse, aparece o começo do texto do item e a página. Item citado sem a norma ao lado ("conforme o item 4.8") usa a última norma citada na resposta; norma entre parênteses não conta. Número solto, sem "item" e longe da norma, não vira link. O texto copiado para o SOL continua sem link.
- **O link avisa o que falta na pasta de normas.** Sublinhado cinza: a norma não está em normas/pdf (ex.: RT 13, IT 08), vale incorporar. Sublinhado ondulado laranja: o texto cita outra versão (RT 01/2022) e o PDF da pasta é a de 2024; confira qual vale pela data de protocolo.
- **As três colunas do processo têm largura ajustável.** Arraste a borda entre Conversa, Checklist e CIA; duplo clique na borda volta ao padrão. O checklist tem "◂ minimizar": vira uma tira fina, e a conversa e a CIA ficam com o espaço (a borda entre elas continua ajustável). Clique na tira para trazer o checklist de volta. A largura e o checklist minimizado ficam salvos no PC. No celular nada muda: continuam as abas.

## 2.7.12

- **Lançar no SOL acha a "Característica geral" para a exigência do campo 3.** Exigência agrupada como "Geral" (população, dados do campo 3) não casava com nenhum item e pedia para escolher na lista; agora vai sozinha para "Característica geral".
- **Medida exigida que não está no campo 4 vai para "Adicionar correções".** É o botão abaixo da tabela de medidas, com a opção "Outros", como você faz à mão. Antes o programa não achava item para ela. Duas ou mais medidas nessa situação entram juntas no mesmo "Outros", uma depois da outra (antes a segunda apagaria a primeira). O "Adicionar correções" nunca é marcado como Aprovado no "aprovar o resto".

## 2.7.11

- **Processo de outro analista que você concluiu agora sai da caixa no Início.** Na 2.7.9 ele passava a ser seu só enquanto estava na caixa do SOL; ao concluir, voltava a valer o nome da planilha, o servidor parava de mandar a atualização e o processo ficava parado como "Na caixa do SOL". Agora ele continua seu e desce como concluído ("CA 30/10").

## 2.7.10

- **Depois de concluir, o botão vira "✓ Processo concluído", em azul.** Fica assim enquanto o processo estiver nessa análise; se ele voltar numa análise nova, o botão volta a "Concluir processo". Passando o mouse, mostra CIA ou CA e quando foi concluído.
- **O Início se atualiza sozinho ao concluir:** relê a caixa do SOL, sincroniza com o servidor e reordena a lista, como o botão Atualizar. Ao voltar, o processo concluído já saiu da caixa.

## 2.7.9

- **PPCI de outro analista que o SOL passou para a sua caixa agora desce e aparece na lista.** Antes valia o nome da planilha de distribuição: o processo redistribuído (por exemplo, com o analista fora) ficava no servidor, já com a pré-análise, mas não chegava ao seu PC. Agora a caixa do SOL manda: ele desce, aparece como seu, com o número da análise tirado dos Marcos e sem o prazo da distribuição do outro analista.

## 2.7.8

- **Processo que caiu na sua caixa sem estar na planilha de distribuição** (por exemplo, de um analista que está fora) agora mostra na lista se é 1ª, 2ª ou 3ª análise, tirado dos Marcos do SOL. Antes a etiqueta ficava em branco.

## 2.7.7

- **Arquivo que mudou no PC e no servidor agora diz qual é o mais novo e o que muda.** O aviso do chip já traz o nome do arquivo. Na tela do chip Servidor, cada arquivo em conflito mostra a hora em que foi gravado de cada lado, marca a opção "(mais novo)" e lista as diferenças: no JSON, o campo que mudou (por exemplo, a exigência e2 com um texto no PC e outro no servidor, ou uma pendência que só existe de um lado); no texto, as linhas que só estão de um lado. Nada é trocado até você escolher.

## 2.7.6

- **O botão do PDF agora acha a RT de Implantação do SOL-CBMRS.** Quando o Claude citava "RT de Implantação do SOL", que não tem número, aparecia "Não achei o PDF… em normas/pdf" mesmo com o PDF lá. Agora abre o `RTISOL.pdf` na página do item. A RT 22 (silos) e a RT 05 Parte 08 (simbologia) também passaram a abrir.

## 2.7.5

- **Concluído não conta mais como "fora do prazo".** Processo com CA ou CIA lançado saiu das mãos do CBM e não tem prazo correndo: o card "Fora do prazo" agora mostra só o que está na sua caixa com o prazo vencido, e a etiqueta do concluído fica só "CA 26/10" ou "CIA 26/10", sem o vermelho.
- Desfeito o ajuste da 2.7.4 (prazo do fim de semana empurrado para a segunda): o prazo volta a ser a distribuição + 10 dias corridos, como na planilha.

## 2.7.4

- **Prazo que cai no fim de semana passa para a segunda.** O prazo continua sendo a distribuição + 10 dias corridos, mas quando esse dia é sábado ou domingo ele vence na segunda-feira. Os três processos distribuídos em 15/10 e concluídos na segunda, 26/10, apareciam "fora do prazo" porque o prazo tinha caído no domingo, 25/10; agora contam no prazo. Feriado ainda não entra na conta.

## 2.7.3

- **O Claude agora tira da coluna CIA o rascunho que ele mesmo errou.** Quando um item gravado por ele deixa de valer (por exemplo, uma medida que não é exigida), ele descarta o item em vez de pedir para você ignorar. Item com texto final salvo por você ele não apaga: nesse caso, ele pede para você clicar em "excluir".

## 2.7.2

- **Resposta no checklist agora vai para o Claude.** Escreva na caixa da pendência e aperte Enter, ou use o botão "Mandar N resposta(s) ao Claude", que aparece assim que você digita. Antes o botão só surgia depois de recarregar a página, e a resposta ficava parada.
- **Perguntas do chat ("Conferir na planta") não vão mais sozinhas.** Clique nas opções, escreva um complemento em qualquer pergunta ("+ escrever"; a opção "Outro…" já abre a caixa) ou uma observação geral, e aperte "Mandar respostas" ou Enter. Dá para mandar só as que você souber.

## 2.7.1

- **Voltar, avançar e recarregar no topo**, como no navegador: as setas ← → levam à página em que você estava antes (Início, Processos, a ficha de um processo, a página de um processo…) e ⟳ lê a página de novo. Também funcionam Alt+← / Alt+→ e os botões laterais do mouse. O "← Início" da página do processo virou "← Voltar".
- **Botão "Memorial SSEG"** na página do processo, no lugar do "Memorial SOL": abre a ficha do processo na aba Processos, com tudo o que a base do servidor tem, sem entrar no SOL.
- O print do memorial do SOL continua na pasta do processo, um por análise ("memorial SOL 1.pdf", "memorial SOL 2.pdf"…), guardado pelo "Concluir processo". Serve para ver o que o RT mudou entre uma análise e outra.
- **Corrige a caixa de mensagem da Conversa**, que tinha ficado estreita e no meio da coluna desde a 2.7.0. Voltou a ocupar a largura da coluna, e a alça de cima volta a mudar a altura.

## 2.7.0

- **Aba Processos nova, no desenho da Consulta SOLCBM do Sgt Magalhães.** Quatro vistas no topo da aba:
  - **Painel:** quantos processos e CIAs a base tem, o mapa de todas as edificações (cor pela situação) e gráficos por situação, grupo de ocupação, município e ano. Clique numa barra e a lista abre filtrada.
  - **Lista:** a de sempre, agora com o mapa em cima, que segue os filtros (o botão "mapa" mostra ou esconde).
  - **Ficha do processo:** clique em qualquer linha ou ponto do mapa. Mostra tudo o que o SOL tem do processo sem precisar abrir a pasta: edificação e ocupações, medidas do campo 4, envolvidos com contato, análises, recursos e vistoria, inconformidades das plantas, o texto de cada CIA (com "copiar"), a linha do tempo dos Marcos, boletos e laudos.
  - **Busca nas CIAs:** procura um trecho em todas as CIAs já emitidas (sem ligar para acento) e mostra o parágrafo onde aparece. Clique no código e a ficha abre naquela CIA, com o trecho marcado.
- Painel, ficha e busca vêm do servidor a cada clique (1 a 2 segundos). Sem servidor ligado ao PC, só a lista funciona.
- **Pré-análise antes da caixa.** Processo distribuído para você que ainda não chegou à caixa do SOL já ganha a pré-análise, feita com os dados da base do servidor. Quando ele chega à caixa, a pré-análise é refeita com o JSON novo.

## 2.6.17

- **Corrige o erro "a_aprovar() takes 2 positional arguments" no lançar no SOL.** Acontecia quando o programa atualizava antes dos scripts da pasta do SSEG no PC. Agora, se os scripts estão atrasados, o programa busca a versão nova no GitHub na hora e segue.

## 2.6.16

- **Sem notificação, "lançar no SOL" aprova tudo mesmo.**
  - Rascunho ou achado sem texto salvo não trava mais: aparece só um aviso em vermelho de que fica de fora.
  - Item que está Reprovado no SOL também vira Aprovado (a lista mostra "Reprovado → Aprovado"). Antes ele ficava como estava, e o CA não saía.
  - Continua pedindo confirmação, e o CA continua sendo emitido por você, no SOL.

## 2.6.15

- **Notificação de características vai sozinha para o campo 3.** No "lançar no SOL", a exigência com medida "Característica - …" (como "Característica - Ocupação: Depósitos…") já vem marcada para "Característica geral"; se o nome falar em tipo de edificação ou isolamento, vai para esse item. Antes ficava sem item, e era preciso escolher na lista.
- A lista de medidas da exigência passou a ter também "Característica geral", "Tipo de edificação", as pranchas e "Demais inconformidades".

## 2.6.14

- **Coluna CIA com as etapas à vista.** "① Revisão final" (azul, contornado) e "② Lançar no SOL" (vermelho, cheio) viraram botões de verdade, numerados na ordem em que se usa. O "copiar a CIA" ficou pequeno e cinza, ao lado do título, como "⧉ copiar".

## 2.6.13

- **Sem notificação duplicada pelo chat.** Quando o Claude já gravou o rascunho na coluna CIA, o cartão no chat mostra "✓ na CIA, item N" no lugar do botão "Pôr na CIA". O botão só aparece se o texto ainda não está na coluna.

## 2.6.12

- **Cabeçalho do processo mais enxuto.** "Licenciamento no SOL", "Análise técnica no SOL" e "Memorial SOL" ficam juntos num grupo só, cada um com a sua cor (azul, laranja, roxo).
- **"Concluir processo" no lugar de "Guardar memorial" e "Salvar processo".** Depois de emitir no SOL, clique, marque **CIA** ou **CA** e confirme. O programa guarda o memorial desta análise (se ainda não estava guardado), baixa a CIA (no CA só confere que saiu) e salva no servidor e na pasta dos prints. Pendências abertas aparecem na mesma janela, com a opção de marcar como resolvidas.
- **Pré-análise: botão "Revisar e mandar pro chat"**, mais visível, no lugar do "ver tudo".
- **Prancha onde está o erro.** Cada exigência tem a linha "erro na prancha:" com as pranchas ativas do SOL. Marcada a prancha, o "lançar no SOL" reprova também essa prancha, com "- Inconformidades já citadas acima.", para o RT achar onde corrigir. Se a prancha já tem exigência própria, a linha vai no fim da caixa dela. Aparece na janela de lançamento antes de confirmar, como as outras.

## 2.6.11

- **Prazo contado como na planilha.** No Início, a etiqueta da caixa mostra os dias desde a distribuição, o mesmo número da planilha, e depois a data do prazo: "7 dias · prazo 29/10". Antes aparecia "Prazo 29/10 · 3 dias", e não dava para saber se os 3 dias eram os que faltavam ou os que tinham passado. A cor continua a mesma: verde, laranja quando faltam 2 dias ou menos, vermelho depois de vencer ("12 dias · venceu 29/10").

## 2.6.10

- **Cada um vê só os seus PPCI.** O Início e o Quadro mostram só os processos que a planilha da distribuição atribui a você. Pasta de processo de outro analista que tenha ficado no seu PC não aparece mais. Processo fora da planilha continua aparecendo.
- **Quadro da seção só com o que é de todos.** Os cartões automáticos de arrumar o programa saíram de lá e foram para o novo quadro **"Programa"**, que só o administrador vê e mexe (etiqueta roxa "programa"). São eles: "Relato de…" (Reportar ao Claude), avisos do script dos Marcos e login automático do SOL que falhou.
- Ao criar uma tarefa no Quadro, a escolha é "Seção (todos)", "Só meu" ou, para o administrador, "Programa (arrumar o SSEG)".

## 2.6.9

- **"Lançar no SOL" sem CIA aprova tudo, com confirmação.** Quando o processo não tem nenhuma exigência na coluna CIA (caso de CA), o botão mostra a lista dos itens que estão em "Analisar" no SOL e pergunta "Tem certeza?".
  - Em **Sim, aprovar**, todos ficam Aprovados, o programa confere e a tela do SOL se atualiza.
  - Item já Reprovado fica como está.
  - Exigência com rascunho, mas sem texto salvo, impede o "aprovar tudo" até você salvar ou excluir.
  - O CA continua sendo emitido por você, no SOL.

## 2.6.8

- **A caixa do Início segue a ordem da planilha da distribuição.**
  - Em cima, o que foi distribuído primeiro, ou seja, o que vence antes. No mesmo dia de distribuição, vale a ordem das linhas da planilha.
  - A etiqueta **Próximo** fica no primeiro dessa ordem.
  - O que a planilha ainda não trouxe ("Na caixa do SOL") fica no fim da caixa.
  - Antes a ordem era pelos dias em análise no SOL, que misturava os prazos.

## 2.6.7

- **Revisão final com Aplicar ou Ignorar.** O botão "revisão final" chama o subagente revisor-cia. A resposta vem num quadro, uma exigência por linha:
  - as que conferem aparecem juntas, com ✓;
  - as que pedem correção ou conferência mostram o problema, o fundamento (com o botão PDF), o **texto sugerido** e o texto atual;
  - **Aplicar** troca o texto final daquela exigência na coluna CIA e guarda o anterior; **Ignorar** deixa como está;
  - se a exigência já tinha sido lançada no SOL, o aviso pede para lançar de novo.
- **O revisor não fica mais barrado.** Ele lê os arquivos e as normas pelo caminho que a janela aceita, e a janela passou a liberar comandos que só leem (`cat`, `grep`, `head`, `pdfinfo`…). Antes, os comandos de leitura dele eram bloqueados ("5 comandos foram bloqueados") e a conferência no PDF da norma ficava incompleta.

## 2.6.6

- **Lançar no SOL aprova o resto.** Na tela de lançamento, a caixa "Marcar como Aprovado o que não tem exigência e não está Reprovado" vem marcada. Ela mostra quais itens vão virar Aprovado: RT, característica, ocupações, medidas, elementos gráficos e, quando há procurador, RU e proprietário.
  - Item com exigência na coluna CIA nunca é aprovado, mesmo desmarcado ou se o lançamento dele falhar.
  - Se alguma exigência estiver sem o item do SOL escolhido, o programa pede para escolher antes de aprovar o resto.
- **A tela do SOL se atualiza sozinha** depois do lançamento. Não precisa mais de F5.
- **Correção:** o proprietário com procurador agora vai para o item certo no SOL. O id dele é outro, e o programa usava o errado.
- **Revisão final pelo subagente.** Botão "revisão final" na coluna CIA: o subagente revisor-cia (Sonnet 5.5) lê as exigências salvas de fora, sem o raciocínio da conversa, aqui mesmo e antes de lançar. Correção sugerida volta como rascunho no mesmo item. Saiu o botão grande "Revisar CIA" do Início; o passo 16 do checklist passou a dizer isso.

## 2.6.5

- **Lançar no SOL pelo programa, sem copiar e colar e sem gastar token.** Na janela do processo, coluna CIA, botão **"lançar no SOL"**:
  - junta as exigências salvas de cada medida (como o "copiar a medida") e mostra, para cada uma, o item do SOL para onde vai, o status atual lá, a contagem dos 2.000 caracteres e o texto;
  - avisa quando o item está **Aprovado** (lançar muda para Reprovado) e quando o "Outros" **já tem texto**, que será substituído (dá para ver o que está lá);
  - elemento gráfico com nome estranho no SOL ("plantabaixac"): escolha o item na lista;
  - você marca o que vai e clica em **Lançar os marcados**. O programa grava no campo "Outros", lê de volta e confere se ficou igual;
  - "Demais inconformidades" também vai.
- **A CIA não é emitida pelo programa.** Concluir e emitir continua sendo você, no SOL.
- A exigência lançada ganha "✓ lançado no SOL em …". Se você mudar o texto depois, aparece "mudou depois de lançado: lance de novo".
- Quem lança é o próprio programa, pela aba do SOL em que você entrou (com o seu login), não o Claude.
- **Correção (relato de 20/10):** a sincronização parava inteira com "Acesso negado" quando um arquivo que ia descer estava aberto no PC (por exemplo, o print do memorial aberto no leitor de PDF). Agora os outros arquivos descem; o aberto fica como está, com o aviso "feche o arquivo", e vem na próxima sincronização. O arquivo temporário da janela do processo também não sobe mais ao servidor.

## 2.6.4

- **Print do memorial do SOL, sozinho, em cada análise.** Quando o processo cai na caixa, o programa guarda `memorial SOL <N>.pdf` com tudo o que a página do licenciamento mostra:
  - envolvidos, localização e características (áreas, pavimentos, alturas, população, característica construtiva);
  - ocupações com carga de incêndio e grau de risco, e as áreas do memorial;
  - **cada medida com a norma usada no dimensionamento**, inviabilidade, compartimentação e status;
  - o laudo de inviabilidade inteiro, riscos específicos, elementos gráficos (inclusive os substituídos) e taxas;
  - no fim, **"Dados a verificar"**: o que conferir na planta e os pontos que a pré-análise marcou.
- Junto ficam o `licenciamento <N>.json` (a fonte do print, para comparar uma análise com a outra) e um `.txt` que o Claude lê.
- **Botão "Memorial SOL"** na janela do processo: abre o print da análise. Se a pasta ainda não tiver, ele gera na hora.
- **Guardar memorial** passa a guardar também o print.

## 2.6.3

- **A lista do Início segue a caixa do SOL, não só a planilha.** O que está na sua caixa do SOL aparece como "na caixa" mesmo antes de a planilha da distribuição trazer (ela entra uma vez por dia, às 7h47). Enquanto a planilha não chega, a etiqueta diz "Na caixa do SOL", sem prazo. Foi o que fez sumir da lista, na manhã de 20/10, quatro processos distribuídos na véspera.
- **Atualizar lê a caixa de qualquer analista.** Quem não é o administrador tem a caixa lida no próprio Chrome, na aba do SOL em que já entrou (a mesma ligação que o Claude usa). A razão social não fica mais "—" e o processo novo já chega com o JSON do SOL, os Marcos, a CIA anterior e a pré-análise. Se o SOL não estiver aberto, o Atualizar diz isso e oferece abrir.
- **Conflito não trava mais o Atualizar.** Arquivo que vem do SOL ou da planilha (caixa, Marcos, JSON, CIA anterior, pré-análise) e mudou dos dois lados fica com a versão do servidor, sem perguntar. O que sobrar de conflito aparece depois, com o resto já atualizado.
- **Todo erro tem o botão "Reportar ao Claude".** Um clique abre o relato com o erro e o print da janela; "Enviar" manda ao servidor com o registro do programa, e o relato entra no Quadro da seção. Em Ajuda → **Meus relatos** dá para ver o andamento. Sem servidor (começo da instalação), o relato fica numa pasta e o texto vai copiado para mandar pelo WhatsApp.
- **Instalação mais fácil.**
  - O passo do Chrome confere antes se há Chrome e se ele é novo o bastante. Chrome antigo: o botão abre "Sobre o Google Chrome" para atualizar.
  - O endereço chrome://inspect aparece na tela e já vai copiado: se o Chrome não abrir a página, é só colar.
  - Passo que dá erro mostra o motivo, "Tentar de novo" e "Reportar ao Claude" ali mesmo.
  - Pedido de acesso ao servidor: botão "Mandar pelo WhatsApp" com a mensagem pronta. A tela percebe sozinha quando o administrador libera.
- **Saíram o atalho "Abrir SOL" e o Tampermonkey.** O Chrome ligado ao Claude faz o que eles faziam; nenhuma extensão é necessária. O atalho que já estiver na Área de Trabalho pode ir para a lixeira.

## 2.6.2

- **Dentro do programa, a skill é sempre a do GitHub.** As janelas do processo e dos fluxos mandam o Claude ler a skill no clone (que se atualiza sozinho), nunca a cópia instalada na sua conta. Para quem só usa o SSEG.exe, skill nova não precisa mais de upload do .zip; ele continua valendo só para o Claude pelo site, app ou Cowork.

## 2.6.1

- **Perguntas do Claude com botões.** Quando dá, a pergunta vem com **Sim / Não** (ou Ok / Não, CA / CIA). Você só clica: quando todas do bloco estão marcadas, a resposta vai sozinha e o Claude continua, sem digitar nem mandar.
- **"Conferir na planta" numa lista só.** O que é para você olhar na planta chega num bloco, um item por linha, em vez de uma pergunta por vez.
- **O Claude não pede mais licença para ler** (pasta, SOL, PDF de CIA ou de norma) nem para marcar passo: faz direto. Pergunta só o que é decisão sua ou o que só a planta mostra.
- **Conversa nova já começa sabendo o que a pasta tem.** O programa manda o resumo da pasta junto da primeira mensagem (você não vê): menos chamadas e nada de perguntar a data de protocolo que já está nos Marcos.
- **Salvar processo avisa das pendências abertas**: resolva todas de uma vez, salve assim ou volte.

## 2.6.0

- **Dois botões novos na janela do processo, para o fim da análise.**
  - **Guardar memorial** (antes de lançar a CIA): guarda o memorial como está no SOL agora (`memorial N.pdf`) e o JSON do licenciamento no mesmo instante (`licenciamento N.json`), no servidor e neste PC. É o que vai servir de comparação quando o RT entregar o projeto corrigido. Só lê o SOL.
  - **Salvar processo** (depois de emitir a CIA no SOL): baixa a CIA (`CIA N.pdf`), avisa se não há memorial guardado daquela análise e sincroniza com o servidor e com a pasta dos prints. Nunca sobrescreve uma CIA que você já guardou.
- Falta ainda o botão de **lançar a notificação no SOL** (preencher e parar antes de emitir): vem em outra versão.

## 2.5.7

- **Chat não sai mais com "O Claude Code saiu (código 1)".** Um processo analisado em outro PC guarda uma conversa que não existe neste;
  o chat tentava retomá-la a cada mensagem e falhava, sem ajuda do "tenta de novo". Agora avisa e começa uma conversa nova
  (análise, pendências e passos salvos continuam; só a memória da conversa antiga não vem).

## 2.5.6

- **De hora em hora o programa só traz; o envio é quando um processo termina.** A rodada horária traz as atualizações do GitHub e os arquivos novos do servidor.
  Quando um processo termina (CA ou CIA lançados, ou marcado como concluído), o programa envia sozinho: commit e push no GitHub (com as travas de sempre) e subida dos
  processos ao servidor. Sem janela; só o ponto do chip **Sistema** pulsa de leve. Se algo parar, o motivo fica no texto do chip.
- A primeira rodada horária vem 2 minutos depois de abrir o programa. Para desligar tudo: `"auto_sinc": false` no arquivo de configuração.

## 2.5.5

- (substituída pela 2.5.6) Sincronização automática de hora em hora, com envio junto.

## 2.5.4

- **Botão "Refazer pré-análise" na janela do processo.** Roda o script de pré-análise agora, neste PC, sem Claude (menos de um segundo) e atualiza a tela.
  Serve depois de pôr arquivos na pasta ou quando o aviso diz que o JSON do SOL mudou. Quando o processo ainda não tem pré-análise, o botão a cria.

## 2.5.3

- **Atualizar lê a caixa mesmo quando o programa ainda não sabe que você é administrador.** Antes, num PC onde o "Testar conexão" não tinha rodado,
  o botão só sincronizava e não relia a caixa do SOL; os lançados ficavam no topo.

## 2.5.2

- **Os chips do topo viraram um só.** O chip **Sistema** mostra o pior estado dos cinco (Programas, Pastas, Servidor, SOL e GitHub), com o número de pendências.
  Clique nele para abrir a lista e, em cada item, para abrir a janela de sempre. "Nova versão" continua à parte, porque pede uma ação sua.

## 2.5.1

- **Botão Atualizar no Início.** Lançou CA ou CIA no SOL? Clique em Atualizar: o programa lê a caixa do SOL de novo no servidor, baixa o que mudou
  e reordena a lista. Os processos lançados descem para depois da caixa, com o resultado (CA ou CIA), e o de cima ganha a etiqueta
  **Próximo**, o que tem mais dias em análise no SOL. Antes, o processo lançado ficava no topo até a próxima leitura automática.

## 2.5.0

- **Login do SOL pelo programa.** Em Configuração há um campo novo, "Login do SOL": você digita a matrícula e a senha uma vez e o
  programa grava nos dois lugares (neste PC, no cofre do Windows, e no servidor, para ele entrar sozinho quando a sessão cair).
  Também dá para trocar e apagar ali. A senha não passa pelo chat nem pelo GitHub.
- **Segundo computador do administrador.** No PC novo, "Pedir acesso" com o seu nome; no PC principal, "Liberar acesso" com o código.
  Antes o servidor recusava o nome do administrador.
- Saiu o ponto vermelho ao lado do nome SSEG no topo.
- **Instalação guiada, passo a passo.** A tela Instalação mostra uma barra de progresso e o passo de agora em destaque:
  - o programa faz sozinho o que dá (programa, Git, Python, Poppler, Node.js, Claude Code, pastas e a ligação do Chrome ao Claude), em sequência, com um clique;
  - depois de reabrir pelo instalador, ele continua sozinho;
  - o que depende de você (entrar no Claude, escolher seu nome, ligar a depuração do Chrome, servidor) aparece um de cada vez, com a instrução, e a tela avança sozinha quando você termina.
- **Node.js entra na instalação.** Antes ficava de fora e travava o "Chrome para o Claude"; agora é instalado e o `npx` já funciona sem reabrir o programa.
- **"SOL no servidor" sem conexão.** Quando o PC ainda não foi autorizado no servidor, a janela diz "Sem conexão com o servidor" em vez de "sem senha gravada".

## 2.4.0

- **Visual novo, sóbrio e atual.**
  - Fundo cinza-claro neutro, cartões brancos e texto escuro.
  - O vermelho do CBM fica só como destaque: marca, botão principal e item ativo do menu.
  - Títulos e cabeçalhos de tabela em letra normal, sem maiúsculas vermelhas.
  - Topo com linha fina; menu com o item ativo em destaque suave.
  - Cards da semana com um ponto de cor e o número grande.
  - Campos e botões arredondados; a linha da tabela realça com o mouse.
  - Modo escuro com a paleta nova.
- **Tabelas mais limpas.**
  - Razão social e endereço em letra menor, até 2 linhas, com o nome inteiro no mouse.
  - Cidade escrita normalmente ("Santa Cruz do Sul").
  - A etiqueta "4ª análise" não quebra mais para baixo do código.
  - Na aba Processos, clique no código para abrir no SOL. A tabela cabe na tela sem rolar para o lado.
- **Nome de guerra.** A última análise mostra "Sgt Brito" em vez do nome completo do SOL, também no filtro
  de analista e na cópia para planilha. Quem não é da seção continua com o nome completo.
- Explicações do topo de cada tela mais curtas.

## 2.3.23

- **Aba Processos com busca de verdade.** O "Mais filtros" abre, e os filtros se somam:
  - cidade, bairro e situação da edificação;
  - ocupação: grupo (J), divisão (J-3) ou CNAE em texto, com a opção de olhar só a predominante;
  - faixas de área, altura e população, e período de protocolo;
  - resultado da última análise (CA, CIA, sem análise) e o analista que a fez;
  - número de análises, responsável técnico, com recurso, mudou de situação e só os que têm pasta neste PC.

  A busca de texto passa a achar também nome fantasia, CNPJ, endereço, bairro e RT. Clique no título de
  uma coluna para ordenar. Ocupação e área viraram colunas. "Copiar para planilha" leva a lista filtrada
  inteira para colar no Google Planilhas ou no Excel. Os filtros ficam guardados neste PC.
- **Pré-análise de reanálise** (no servidor, sem trocar o programa):
  - vem primeiro o que interessa: as plantas novas e as substituídas, com o que foi notificado em cada uma;
  - a partir de agora, também o que mudou no cadastro e no campo 4 desde a análise anterior;
  - as conferências do processo inteiro ficam como observação.

  A 1ª análise continua com a conferência completa.
- **Correção no servidor:** quando um processo voltava à caixa para outra análise, ficava o JSON do SOL da
  análise anterior. Agora ele é baixado de novo, e o anterior fica guardado para a comparação.

## 2.3.22

Mudanças a partir da leitura das 4 análises de 16 e 17/10 (conversas guardadas no servidor):

- **O Claude da janela do processo pergunta menos e trava menos.** Ele recebe a lista dos comandos
  prontos, sem precisar rodar "--help" antes de cada um. Também é orientado a olhar primeiro o que a
  pasta já tem e a não improvisar comandos que pedem aprovação (era o que parava a janela).
- **Sem pergunta repetida:** a mesma dúvida, com outras palavras, não vira pendência de novo. A
  resposta vai para a que já existia.
- **Pré-análise com o cadastro do SOL:** ocupações (CNAE, carga, risco), área, alturas, pavimentos,
  população, riscos específicos e as plantas desta análise.
- **Tabela de exigências pronta no check:** a linha da tabela transcrita do PDF, célula a célula, com
  o texto das notas. Quando precisa ver a tabela, o Claude gera a imagem da página certa sozinho, sem
  sujar a pasta do processo e com o texto das normas com acento.
- **Reanálise:** o Claude confere a última CIA e o que mudou; assunto novo vai em "Observações", sem
  pergunta. A conclusão sai curta ("Pode aprovar (CA)"), e "deferir" fica só para recurso, laudo e CT.

## 2.3.21

- **Cor do prazo pelos dias na caixa:** verde até o 7º dia (o comum), laranja do 8º ao 10º e vermelho
  depois do 10º.

## 2.3.20

- **Prazo mais claro no Início.** "Na caixa · faltam 8" (8 dias, não 8 processos) virou
  "Prazo 25/10 · 8 dias". O prazo é o da seção: distribuído + 10 dias corridos. Os "dias no SOL" são
  contados pelo próprio SOL, por isso são outro número. O card diz "prazo mais próximo".

## 2.3.19

- **Número da análise na página do processo**, ao lado do código, como no Início. Vem da planilha de
  distribuição; quando o processo não está nela, vem dos Marcos do SOL. Nas duas telas aparece por
  extenso: "1ª análise", "2ª análise" (antes o Início mostrava "ANÁLISE", "2º").

## 2.3.18

- **Aba nova "Processos"**, com todos os processos do SOL da região (uns 6,8 mil). Dá para buscar por
  código, razão social, cidade ou analista, e filtrar por situação. Cada linha mostra a última análise
  (data, resultado e quem fez) e a data de protocolo. O botão "SOL" leva a aba do SOL em que você já
  entrou até o licenciamento.
- **"Mudaram de situação"**: os processos que mudaram desde a coleta anterior, por exemplo um
  notificado que voltou para análise.
- **Início só com os vivos.** Processo com alvará, extinto ou rascunho no SOL sai da lista (a não ser
  que esteja na sua caixa). Ele continua na aba Processos, e o aviso no título leva até lá.
- A base vem do servidor, que lê o SOL às 8h20, 12h20 e 16h20 nos dias úteis e confere tudo de novo
  a cada duas semanas.

## 2.3.17

- **Botões "SOL: análise" e "SOL: licenciamento" sem login de novo.** Antes abriam aba nova, e aba
  nova do SOL sempre pede login. Agora o programa leva a aba do SOL em que você já entrou direto
  para o processo. Na primeira vez o Chrome pergunta "Permitir": clique. Sem aba do SOL logada (ou
  sem a depuração remota ligada no Chrome), abre em aba nova, como antes, e avisa.
- **Chip "SOL" no topo:** mostra se o servidor está logado no SOL e até que horas, se o login
  automático está travado e quando a caixa foi lida. Clicando: o detalhe e, para o administrador,
  "Ler a caixa agora".
- **Mouse em cima de qualquer chip** mostra primeiro o que ele é e, embaixo, o estado de agora.
- No servidor (sem trocar o programa): as CIAs anteriores dos processos da caixa chegam baixadas e a
  pré-análise traz a última CIA; quando a sessão do SOL cai, o servidor entra sozinho de novo.

## 2.3.16

- O quadro "Pré-análise documental (script)" encolhe numa linha depois de "Mandar ao Claude" e
  reabre com um clique; volta aberto se a pré-análise for refeita. "recolher" encolhe sem mandar.
- O Claude não pede mais a imagem da tabela: quando a contagem de medidas for necessária, ele mesmo
  gera a imagem da página do PDF.
