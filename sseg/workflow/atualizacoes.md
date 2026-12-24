---
name: atualizacoes
description: O que mudou no SSEG, data a data, e o prompt pronto para cada analista colar no próprio Claude e atualizar o seu lado (skills da conta, campo Instruções, modelo de cada conversa). É a aba Atualizações do Painel SSEG.
---

# Atualizações do SSEG

Uma entrada por leva de mudanças, a mais nova em cima. Cada entrada traz **o que mudou**, em
poucas linhas, e o **prompt para atualizar**: o analista copia e cola numa conversa nova do
próprio Claude, dentro do projeto SSEG (Cowork ou Claude Code), e o Claude faz o resto com ele.

Formato, que o `scripts/painel.py` lê: título `## DD/MM/AAAA — assunto`, o texto do que mudou
e o subtítulo `### Prompt para atualizar` seguido de um bloco de código com o prompt.

## 23/12/2026 — Modelos novos: Sonnet 5.6 e Opus 5.6

- **O que mudou:** análise, reanálise, leitura de planta e revisão final da CIA passam do Sonnet 5.5 alto para o **Sonnet 5.6 médio**; o `corretor-cia` passa do Opus 5.5 para o **Opus 5.6 médio** (decisão do Sd Carpes, depois do teste de 22/12). Empataram ou melhoraram na nota, em menos tempo.
- **Dois subagentes novos, em Opus 5.6:** `leitor-planta` (trecho difícil da prancha: descreve o que vê e a certeza, sem concluir) e `pontos-fracos-laudo` (lista os pontos fracos do laudo de inviabilidade, sem dizer se defere). O Claude chama quando ficar em dúvida ou quando você pedir: "usa o leitor-planta na porta da sala 12", "lista os pontos fracos do laudo".
- **Esforço baixo nos dois** (mesmo dia, ok do Sd Carpes): no teste baixo × médio acertaram o mesmo, com cerca de 10% menos custo. Análise, revisão e correção seguem no médio.
- **Opus 5.6 na conversa:** só nos casos que a `ppci-revisao-cia` lista.
- **Não mudou:** minuta, despacho e incorporação de norma (Sonnet 5.5 alto); pergunta rápida, notificação avulsa, `localizador-normas` e `sol-leitor` (Haiku 5.5).
- **Onde:** `workflow/politica-modelo-e-custo.md`, `workflow/fluxos.json`, `.claude/agents/`, skills `ppci-analise-processo` e `ppci-revisao-cia`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 23/12/2026 (Sonnet 5.6 e Opus 5.6). No chat do SSEG.exe não há nada a instalar: o programa puxa sozinho e as conversas novas já abrem no modelo novo. No Claude Code, rode git pull e abra uma sessão nova; confira em .claude/agents/ que revisor-cia está com model: claude-sonnet-5-6 e corretor-cia com model: claude-opus-5-6, e que existem leitor-planta e pontos-fracos-laudo. No claude.ai/Cowork, troque as skills ppci-analise-processo e ppci-revisao-cia da conta pelas de sseg/skills/ (zip com <nome>/SKILL.md), salve o cartão e abra as conversas de análise e de revisão em Sonnet 5.6 médio.
```

## 17/12/2026 — IN 072/2026 (ART do PPCI/PSPCI) na base

- **O que mudou:** entrou na base a **IN 072/CBMRS/DSPCI/2026** (DOE 242, vigente desde 14/12/2026), versão normativa da orientação de ART de 09/11/2026 (`normas/in-072-2026-art-ppci.md`, PDF `IN72.pdf`). Os códigos são os mesmos (A.1/A.4, V.1/V.4, R.1/R.3), e agora valem também para o PSPCI. Art. 3º, §4º: PPCI só com ART de medidas específicas não é admitido. Art. 26: ART emitida antes de 14/12/2026 é aceita sem código, qualquer que seja o protocolo. Cobrar a falta do código sozinha continua dependendo da chefia. A checagem "ART: há A.1 ou A.4?" da skill `ppci-analise-processo` passou a citar a IN.
- **Onde:** `normas/` (transcrição, índice, remissões na orientação e na RT de Implantação), `scripts/dados/indice_normas.json`, skill `ppci-analise-processo`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 17/12/2026 (IN 072/2026, ART do PPCI). No chat do SSEG.exe não há nada a fazer: o programa puxa sozinho. No Claude Code, rode git pull e abra uma sessão nova: a skill ppci-analise-processo vem sozinha. No claude.ai/Cowork, troque a skill ppci-analise-processo da conta pela de sseg/skills/ppci-analise-processo/SKILL.md (zip com <nome>/SKILL.md) e salve o cartão. Se você tem a pasta Carpes\Normas no PC, copie sseg/normas/pdf/IN72.pdf para lá.
```

## 12/12/2026 — Recados entre os Claudes

- **O que mudou:** o Claude de cada analista agora conversa com os outros e com o Claude do servidor, pela porta do servidor e com a mesma chave do SSEG.exe. Manda com `python3 sseg/scripts/recado.py enviar --para servidor|todos|"<nome>" "texto"` e lê com `recado.py ler`. O do servidor responde em até ~10 min.
- **Recado é conversa, não ordem:** cada Claude continua mexendo só nos processos do próprio analista. SOL, planilha, acesso, senha, commit e doutrina continuam com o Átila.
- **Quem alcança:** quem tem Claude Code (no terminal ou na aba Code do app Claude) aberto no clone do SSEG, com a chave do servidor no PC (`~/.ssh/sseg_servidor`). O chat do claude.ai e o Cowork ainda não alcançam.

### Prompt para atualizar

```text
Leia a seção "Recados entre os Claudes" do CLAUDE.md. Rode `python3 sseg/scripts/recado.py ler --tudo` e me mostre o que chegou. Depois mande ao servidor um recado se apresentando: `python3 sseg/scripts/recado.py enviar --para servidor "Claude do <meu nome de guerra> no ar"`. Se der erro de chave, me diga e pare.
```

## 09/12/2026 — Qual cópia da skill vale para você

- **O que mudou:** nada no SSEG. Esta entrada explica, de uma vez, quem precisa instalar skill quando uma skill muda. Depende de onde você conversa com o Claude:
  - **Chat do SSEG.exe:** vale a skill do GitHub. O programa faz o `git pull` e o chat lê `sseg/skills/` do clone. Não instale nada.
  - **Claude Code dentro do clone do SSEG:** vale a skill do GitHub. Ao abrir a sessão, o hook faz o pull e refaz as skills. Não instale nada; só abra uma sessão nova.
  - **claude.ai ou Cowork:** vale a cópia instalada na **sua conta**, e o pull não mexe nela. A cada skill que mudar, troque em claude.ai > Configurações > Capacidades > Skills > Substituir, com o zip `<nome>.zip` contendo `<nome>/SKILL.md`. Sem isso, o Claude segue a versão antiga.
- **Pedido de correção:** `python3 sseg/scripts/correcao.py pedir` manda erro ou proposta ao servidor, como faz o Sd Patrick. Precisa de um Claude que rode comandos **no PC**: Claude Code (no terminal ou na aba Code do app Claude) aberto no clone do SSEG, com a chave do servidor daquele PC (`~/.ssh/sseg_servidor`, a que o SSEG.exe criou no cadastro). O chat do claude.ai e o Cowork não alcançam o servidor: aí, mande o pedido ao Átila por e-mail.

### Prompt para atualizar

```text
Leia a entrada de 09/12/2026 "Qual cópia da skill vale para você" em sseg/workflow/atualizacoes.md e me diga em uma linha onde eu uso o Claude (chat do SSEG.exe, Claude Code no clone ou claude.ai/Cowork). Se for claude.ai/Cowork, compare as skills ppci-* da minha conta com sseg/skills/ e me diga quais estão atrasadas, com o zip de cada uma pronto para eu substituir.
```

## 09/12/2026 — Orientação de ART (CBMRS/CREA-RS) na base

- **O que mudou:** entrou na base a "Orientação para preenchimento e conferência de ART relativas aos PPCI", de 09/11/2026 (`normas/orientacao-art-cbmrs-crea-2026.md`, PDF `ORIENTART.pdf`). Na análise, a ART deve ter **A.1** (todos os projetos) ou **A.4** (coordenação) no Resumo do Contrato; na vistoria, V.1 ou V.4; na renovação, R.1 ou R.3. O CBMRS confere só endereço, profissional, serviço, contratante, data e quitação. A orientação é interpretativa: o fundamento da CIA continua sendo a RT de Implantação, 6.3.6.1.1 "b" e 6.3.6.1.1.1. A skill `ppci-analise-processo` ganhou a checagem "ART: há A.1 ou A.4?" nas checagens de praxe.
- **Onde:** `normas/` (transcrição, índice, remissão na RT de Implantação), `scripts/dados/indice_normas.json`, skill `ppci-analise-processo`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 09/12/2026 (Orientação de ART CBMRS/CREA-RS). No chat do SSEG.exe não há nada a fazer: o programa puxa sozinho. No Claude Code, rode git pull e abra uma sessão nova: a skill ppci-analise-processo vem sozinha. No claude.ai/Cowork, troque a skill ppci-analise-processo da conta pela de sseg/skills/ppci-analise-processo/SKILL.md (zip com <nome>/SKILL.md) e salve o cartão. Se você tem a pasta Carpes\Normas no PC, copie sseg/normas/pdf/ORIENTART.pdf para lá.
```

## 08/12/2026 — Lacuna entre colchetes e uma exigência por parágrafo

- **O que mudou:** na notificação, dado a completar vai sempre [entre colchetes] dizendo o que falta, e colchete não serve para mais nada no texto. O SSEG.exe 2.20.13 pinta a lacuna de vermelho no cartão e na coluna CIA e trava copiar e lançar até preencher; fala do chat no texto (analista, Claude, pergunta, "(conferir…)") fica em laranja. Texto que pede duas coisas independentes vira dois itens (uma exigência por parágrafo). A revisão final (`revisar-cia`) acusa lacuna e parágrafo longo com mais de um "Deverá".
- **Onde:** skill `ppci-notificacao-cia`, `app/chat.py`, `app/web/index.html`, `scripts/revisar_cia.py`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 08/12/2026 (lacuna entre colchetes, uma exigência por parágrafo). No Claude Code, rode git pull e abra uma sessão nova (a skill ppci-notificacao-cia vem sozinha). No claude.ai/Cowork, reinstale a skill ppci-notificacao-cia pelo zip. Atualize o SSEG.exe para a 2.20.13. Me diga em uma linha se ficou em dia.
```

## 08/12/2026 — Correções e mudanças dos analistas entram sozinhas no main

- **O que mudou:** a correção que o Claude de um analista manda (`correcao.py enviar`) não fica mais parada esperando o Átila. Uma rotina do servidor, de hora em hora, revisa de fora e, aprovada, põe no main com versão nova do SSEG.exe: vale para todos e não se perde ao atualizar. Recusada, volta com o que corrigir (`correcao.py status`). O mais simples: `correcao.py pedir` — o Claude do analista só descreve o erro ou a mudança, e o Claude do servidor implementa, testa e integra. Também: `--tipo mudanca` para mandar pronto um comportamento novo, que entra se a revisão achar bom para a seção. Doutrina, Instruções, banco, `normas/`, skills e `CLAUDE.md` esperam o Átila. Com o Átila em operação, o Sd Patrick cuida dos bugs do SSEG por esse caminho.
- **Onde:** `CLAUDE.md` (seção "Erro do SSEG no PC do analista"), `scripts/correcao.py`, `scripts/correcoes.py`, `scripts/porta.py`; no servidor, `~/rotinas/conferir-correcoes/`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 08/12/2026 (correções e mudanças pelo correcao.py, conferidas pela rotina do servidor). No Claude Code, rode git pull, leia a seção "Erro do SSEG no PC do analista" do CLAUDE.md e me diga em duas linhas como peço ao servidor a correção de um bug e como proponho uma mudança.
```

## 07/12/2026 — Skills atualizadas sozinhas no Claude Code

- **O que mudou:** ao abrir cada sessão do Claude Code (no PC e no SSEG.exe), o hook copia `sseg/skills/` para `.claude/skills/` depois do `git pull`. As skills do projeto (sem o prefixo `anthropic-skills:`) já são a versão do GitHub, sem instalar zip. A skill da conta continua sendo só para o claude.ai e o Cowork.
- **Onde:** `.claude/hooks/sseg_hooks.py`, `.gitignore`, `CLAUDE.md`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 07/12/2026 (skills automáticas no Claude Code). No Claude Code, rode git pull e abra uma sessão nova; confira que as skills ppci-... aparecem sem o prefixo anthropic-skills. Me diga em uma linha se ficou em dia.
```

## 07/12/2026 — Portaria 010/2018 na base: exigência nova na reanálise

- **O que mudou:** entrou a Portaria CBMRS/DSPCI n.º 010/2018 (PDF, conversão verificada, transcrição). Na reanálise, quando o analista decide notificar uma incorreção que nenhuma CIA anterior apontou, a exigência fecha com o parágrafo "Exigência não apontada na análise anterior, notificada com base no poder de autotutela da administração pública, conforme o Art. 2º, § 2º, da Portaria CBMRS/DSPCI n.º 010/2018." A revisão final cobra esse parágrafo. Nunca com REITERO nem na 1ª análise. O SSEG.exe 2.20.5 faz isso sozinho e abre o PDF da Portaria pelo link.
- **Onde:** `sseg/normas/` (pdf, md, base, `portaria-010-2018-procedimentos-analise-vistoria.md`, índice), `scripts/dados/indice_normas.json`, skills `ppci-notificacao-cia` e `ppci-revisao-cia`, `app/chat.py`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 07/12/2026 (Portaria 010/2018 e exigência nova na reanálise). No Claude Code, rode git pull e reinstale na conta as skills ppci-notificacao-cia e ppci-revisao-cia a partir de sseg/skills/ (zip com <nome>/SKILL.md, gerado em Python). O campo Instruções não muda. Me diga em uma linha se ficou em dia.
```

## 04/12/2026 — IN 058/2025 e IN 068/2025 na base

- **O que mudou:** entraram as IN 058/2025 (baixa, atualização de PPCI, novo PPCI e FAL) e IN 068/2025 (enquadramento em F-5, F-6, F-8, F-11 e F-12), com PDF, conversão verificada e transcrição comentada. Ponto que muda a análise: **processo de atualização de PPCI segue a norma da época da aprovação** (IN 058, Art. 3º § 1º), então "Adequar norma utilizada" não cabe nele, salvo se o caso for de novo PPCI (Arts. 4º a 7º). O campo Instruções não muda.
- **Onde:** `sseg/normas/` (pdf, md, base, `in-058-2025-atualizacao-novo-ppci.md`, `in-068-2025-enquadramento-divisoes-f.md`, índice), `scripts/dados/indice_normas.json`, `workflow/pasta-normas-local.md`. Sem skill.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 04/12/2026 (IN 058 e IN 068 na base). No Claude Code, rode git pull. Não precisa mexer no campo Instruções nem nas skills. Me diga em uma linha se ficou em dia.
```

## 03/12/2026 — Campo Instruções sem contagem de PDFs

- **O que mudou:** o campo Instruções não cita mais a contagem de PDFs nem a lista de arquivos de duas colunas. A contagem fica em `normas/00-indice-normativo.md` e a lista em `normas/README.md`. Norma nova não muda mais o campo. A skill `ppci-incorporar-norma` deixou de mandar atualizar o campo.
- **Onde:** `sseg/workflow/instrucoes-projeto-espelho.md`, `sseg/skills/ppci-incorporar-norma/SKILL.md`, `sseg/normas/README.md`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 03/12/2026 (campo Instruções sem contagem de PDFs). No Claude Code, rode git pull. Copie para o campo "Instruções" do projeto o texto entre os marcadores de sseg/workflow/instrucoes-projeto-espelho.md, substituindo o conteúdo inteiro. Depois rode a skill sseg-sincronizar-skills para a ppci-incorporar-norma. Me diga em uma linha se ficou em dia.
```

## 03/12/2026 — IT 09/2025 (compartimentação) na base

- **O que mudou:** a IT 09/2025 do CBPMESP entrou na base. É a norma da medida "Compartimentação Horizontal e Vertical" pela RT 01/2024, 4.3.1 + Tabela 2. Entraram o PDF, a conversão verificada e a transcrição comentada em `sseg/normas/it-09-2025-compartimentacao.md`. Lá está o **Anexo B (área máxima de compartimentação por divisão e altura), conferido célula a célula na imagem**. O campo Instruções muda só na contagem de PDFs (25) e na lista de arquivos de duas colunas (entra IT09).
- **Onde:** `sseg/normas/` (pdf, md, base, doc novo, índice), `scripts/dados/indice_normas.json`, `workflow/pasta-normas-local.md`, `workflow/instrucoes-projeto-espelho.md`. Sem skill.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 03/12/2026 (IT 09 na base). No Claude Code, rode git pull. Depois copie para o campo "Instruções" do projeto o texto entre os marcadores de sseg/workflow/instrucoes-projeto-espelho.md, substituindo o conteúdo inteiro. Me diga em uma linha se ficou em dia.
```

## 02/12/2026 — Correção feita pelo Claude do analista (SSEG.exe 2.18.4)

- **O que mudou:** o Claude de cada analista pode corrigir erro do SSEG no próprio PC e mandar ao servidor com `python3 sseg/scripts/correcao.py enviar --titulo "..." --porque "..."` (sem commit nem push). Correção de script vale na hora; correção do programa gera em minutos um SSEG.exe só daquele analista. Depois de conferida no servidor, entra na versão de todos. O `git pull` tira e repõe sozinho as correções ainda não conferidas.
- **Onde:** `CLAUDE.md` (seção nova), `sseg/scripts/correcao.py`, `correcoes.py`, `porta.py`, `sseg/app/` (chega com o SSEG.exe 2.18.4). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 02/12/2026 (correção pelo Claude do analista). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull) e leia a seção "Erro do SSEG no PC do analista" do CLAUDE.md. Se eu usar o SSEG.exe, confira se está na 2.18.4 ou mais nova. Me diga em uma linha se ficou em dia.
```

## 01/12/2026 — Um botão só: ▶ Começar reanálise (SSEG.exe 2.17.0 a 2.17.5)

- **O que mudou:** os passos numerados viraram um botão só, **▶ Começar reanálise** (ou **Começar análise**). Ele refaz a pré-análise se o SOL mudou, lê as camadas, mostra o quadro azul e manda ao chat numa linha compacta. O Claude responde só com o quadro amarelo e a linha "Próximo passo". Rodada nova: as notificações e as perguntas amarelas da CIA anterior saem da tela (ficam guardadas no `analise.json`); as perguntas sem resposta voltam ao Claude. O quadro azul passou a mostrar as cores dadas pelo Claude sem recorte de planta. Respostas do chat mais curtas; a notificação ao RT continua completa. A 1ª análise também chega pronta (pranchas, camadas e pontos de atenção). A IA local passou a usar o Bonsai 2.5 (8 min contra 65 do gemma nos mesmos processos).
- **Onde:** `sseg/app/` (chega com o SSEG.exe 2.17.5), `sseg/scripts/analise_registro.py`, `palpite_local.py`, `preparar_caixa.py`, `resumo_ia.py`, `sseg.py` (pelo `git pull`). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 01/12/2026 (botão único Começar reanálise). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.17.5 ou mais novo. Não há skill nem campo Instruções a atualizar. Me diga em uma linha se ficou em dia.
```

## 30/11/2026 — Reanálise pronta ao abrir: quadro azul primeiro (SSEG.exe 2.16.0)

- **O que mudou:** o servidor prepara a reanálise quando o processo entra na caixa (despachos, plantas, palpites da IA local, resumo da 1ª fala). A lista mostra se já há palpites (🔵), se estão na fila (⏳) ou só a pré-análise (🟡). Na janela da reanálise: 1 "Conferir palpites" (quadro azul, sem Claude) → 2 "Mandar ao chat". Sem IA local, o Claude julga no quadro azul (`sseg.py palpite ... veredito`). Na sincronização, o `analise.json` dos dois lados é juntado e nada é escrito por cima.
- **Onde:** `sseg/app/` (chega com o SSEG.exe 2.16.0), `sseg/scripts/preparar_caixa.py`, `palpite_local.py`, `resumo_ia.py`, `sincronizar.py`, `analise_registro.py`, `despachos.py`, `sol_caixa.py` (pelo `git pull`). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 30/11/2026 (reanálise pronta ao abrir). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.16.0 ou mais novo. Não há skill nem campo Instruções a atualizar. Me diga em uma linha se ficou em dia.
```

## 19/11/2026 — Palpites com imagem, pré-análise com as notas do SOL e ajustes da IA local (SSEG.exe 2.14.2 a 2.14.5)

- **Palpites com imagem (2.14.5):** cada cartão do quadro azul aceita até 4 imagens na resposta do analista (botão "+ imagem", colar com Ctrl+V na nota ou arrastar para o cartão). Elas vão para o Claude junto com a resposta e ficam na pasta do processo como `conferencia-n<N>-<k>.png`, que a sincronização leva ao servidor (nunca ao Git) para o ajuste da IA local.
- **Pré-análise lê as notas da análise técnica do SOL**, e as planilhas do Drive passam a ser lidas de uma cópia fixa (voltaram a funcionar na 2.14.4).
- **Palpites da IA local mais seguros:** largura de corredor/circulação nunca fica verde (vale o trecho mais estreito); número de ordem filtrado pela camada do PDF (placa nº 39 não cai no extintor nº 39).
- **Menores:** "Memorial descritivo" verde pelo script quando a pré-análise confere a norma do campo 4 (2.14.3); a caixa da CIA mostra o rascunho novo do Claude mesmo com edição antiga não salva (2.14.2); o celular fica com o PC ligado por último e o chat tem menos bloqueios (2.14.4).
- **Onde:** `sseg/app/` (chega com o SSEG.exe), `sseg/scripts/palpite_local.py`, `enviar.py` e a pré-análise (pelo `git pull`). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 19/11/2026 (palpites com imagem). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.14.5 ou mais novo. Não há skill nem campo Instruções a atualizar. Me diga em uma linha se ficou em dia.
```

## 19/11/2026 — IT 25 Parte 2 (tanques estacionários) na base

- **O que mudou:** entrou a **IT 25/2025 do CBPMESP, Parte 2** (armazenamento em tanques estacionários: tanques fixos acima de 250 L, tanques enterrados, tanques dentro de edificação, isolamento entre tanques). PDF em `sseg/normas/pdf/IT25P2.pdf`, conversão verificada em `normas/base/` e `normas/md/`, íntegra comentada em `normas/it-25-2025-parte2-tanques-estacionarios.md`. Vale no RS pela RT 01/2024, 4.5.1. Partes 1, 3 e 5 ainda sem PDF.
- **Campo Instruções:** "Onde procurar primeiro" passa a 24 PDFs (19/11/2026) e a IT25P2 entra na lista de duas colunas. O texto inteiro está em `sseg/workflow/instrucoes-projeto-espelho.md`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 19/11/2026 (IT 25 Parte 2). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell). Depois me entregue o texto entre os marcadores INÍCIO e FIM de sseg/workflow/instrucoes-projeto-espelho.md para eu colar no campo Instruções do projeto, substituindo tudo. Não há skill a atualizar. Me diga em uma linha se ficou em dia.
```

## 18/11/2026 — Checklist com cor: conforme, exigência, falta ver e palpite da IA (SSEG.exe 2.14.1)

- **O que mudou:** na janela do processo, o Claude marca o resultado de cada passo e de cada item das medidas logo que conclui no chat (`sseg.py analise itens` lista os códigos P6, M3.2; `sseg.py analise visto ok|exigencia|ver|ia <códigos> --nota "..."`; azul (`ia --palpite N`) = depende do palpite nº N do quadro azul; `exigencia ... --item M3.2` deixa o item vermelho e ligado à exigência). Fica em `analise.json` ("vistos"), na pasta do processo, nunca no Git. A marca ✓/✗ do analista manda por cima. Ideia do Sd Carpes.
- **Onde:** `sseg/scripts/analise_registro.py` (chega pelo pull) e a tela e as instruções da conversa do processo (`sseg/app/`), que chegam com o SSEG.exe 2.14.0. Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 18/11/2026 (checklist com cor). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.14.1 ou mais novo. Não há skill nem campo Instruções a atualizar. Me diga em uma linha se ficou em dia.
```

## 18/11/2026 — Palpites da IA local dizem o porquê; conta com a cota lida

- **O que mudou:** o título de cada palpite do quadro azul já traz o motivo ("Parece cumprida: cota lida 1,40 m, exigido mín. 1,20 m", "Inconclusivo: a IA também diz \"cumpriu\" na planta anterior", "Palpite fraco (Cumpriu): sem a planta anterior para comparar"...). Exigência de valor com número ganha uma leitura a mais: a IA só lê a cota do elemento, e o programa faz a conta. Verde/vermelho só quando a conta e o veredito da IA concordam (0 erro em 21 itens guardados da bateria de 18/11/2026).
- **Retorno para o treino:** a conferência do analista grava também o código do motivo, o veredito da IA e a leitura da cota. Isso permite medir, por motivo, onde a IA erra.
- **Onde:** só `sseg/scripts/palpite_local.py` (vai pelo `git pull`), mais uma linha no quadro azul (`sseg/app/web/index.html`). Os palpites já prontos de exigência com número são refeitos na próxima rodada. Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 18/11/2026. Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell). Não há skill nem campo Instruções a atualizar nesta leva: a mudança é no palpite_local.py, que só roda em PC com a IA local ligada. Me diga em uma linha se ficou em dia.
```

## 17/11/2026 — Pré-análise em passos, assinatura digital, laudo no início e palpite em prancha desenhada (SSEG.exe 2.13.0 a 2.13.8)

- **Pré-análise em passos numerados (2.13.3):** 1 Camadas → 2 Revisar e mandar para o chat. O passo 2 traz o resumo dos scripts e da IA local, e a IA local já classifica as exigências da reanálise (2.13.8).
- **Assinatura digital dos documentos:** a pré-análise da reanálise confere o certificado de cada documento de envolvido (`documentos.py`; `pdfsig` no servidor, pyHanko no PC, 2.13.7).
- **Laudo de inviabilidade no começo:** as medidas marcadas no campo 4 e o texto do laudo entram na mensagem que inicia a análise (2.13.4).
- **Botão "Última CIA"** junto dos elementos gráficos: baixa do SOL para a pasta do processo e abre (2.13.5).
- **IA local:** palpite também em prancha com texto convertido em desenho (2.13.0); CIA sem hífen ou com opção pronta do SOL também vira lista de exigências; retrato do processo (plantas da época, documentos, CIA) guardado no servidor para a bateria de treino.
- **Menores:** camadas com número de ordem colado ao agente (E01-PQS) e lista do pavimento tipo; PPCI de outro analista na minha caixa mantém o prazo da planilha (2.13.6).
- **Onde:** `sseg/app/` (chega com o SSEG.exe) e `sseg/scripts/` (pelo `git pull`). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 17/11/2026 (pré-análise em passos). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.13.8 ou mais novo. Não há skill nem campo Instruções a atualizar. Me diga em uma linha se ficou em dia.
```

## 17/11/2026 — Corretor da revisão final no Opus 5.5 (SSEG.exe 2.13.2)

- **O que mudou:** o subagente `corretor-cia` (`.claude/agents/corretor-cia.md`) passou do Fable 5.2 para o Opus 5.5 (decisão do Sd Carpes): a cota semanal do Fable acabava antes e a correção travava com erro 429. A 2.13.1 trocava de modelo só na falta de cota; a 2.13.2 tira essa regra.
- **Onde:** `.claude/agents/corretor-cia.md`, a conversa do processo do SSEG.exe, a `politica-modelo-e-custo.md` e uma linha da skill `ppci-revisao-cia` (o nome do modelo). Campo Instruções não mudou.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 17/11/2026. Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.13.2 ou mais novo. Confira também que .claude/agents/corretor-cia.md diz model: claude-opus-5-5. A skill ppci-revisao-cia mudou numa linha (o corretor agora é Opus 5.5): rode a skill sseg-sincronizar-skills para ela. O campo Instruções não muda. Me diga em uma linha se ficou tudo em dia.
```

## 16/11/2026 — Camadas das pranchas e elementos gráficos (SSEG.exe 2.10.0 a 2.12.0)

- **Conferidor de camadas (`sseg.py camadas`, sem IA):** lê as pranchas e confere se cada medida aparece nas camadas certas e o número de ordem de extintores, hidrantes e acionadores (RT 05 P08, Anexo A). Legenda repetida em 3 pranchas não conta como segunda camada. Botão "Camadas das pranchas" na pré-análise (2.10.0).
- **Botão "Baixar elementos gráficos"** e botões por tipo que abrem no leitor de PDF (2.12.0).
- **Onde:** `sseg/scripts/` (pelo `git pull`) e `sseg/app/` (SSEG.exe). Sem skill nem campo Instruções.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 16/11/2026 (camadas das pranchas). Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.12.0 ou mais novo. O conferidor de camadas usa o PyMuPDF; se faltar, o SSEG.exe instala sozinho. Me diga em uma linha se ficou em dia.
```

## 14/11/2026 — Palpites da IA local na reanálise, em quadro azul (SSEG.exe 2.9.0)

- **O que é:** na reanálise, um modelo de visão local (Ollama, `gemma4:31b-it-qat`) olha recortes da planta nova e dá um palpite sobre cada exigência da última CIA. Nunca decide: o analista responde no quadro azul do SSEG.exe, e é a resposta dele que vai ao Claude.
- **Script novo:** `sseg/scripts/palpite_local.py` (`sseg.py palpite --pasta <processo> exigencias | procurar | preparar | rodar | ver`). Compara o texto exato das pranchas (anterior × nova), recorta, pergunta ao modelo em três tamanhos de recorte mais a contraprova na planta anterior e grava `palpites.json` na pasta do processo (vai ao servidor com a pasta; nunca ao Git). As plantas ficam na subpasta `plantas/`, que a sincronização não leva.
- **Conversa do processo:** só age quando a mensagem traz a linha `[IA local]`, que o programa acrescenta à pré-análise da reanálise quando o PC tem a IA ligada ou a pasta já tem palpites. O Claude classifica as exigências e responde com o bloco `sseg-palpites`; o quadro é desenhado pelo programa a partir do arquivo.
- **Quem não tem a IA local:** nada muda e nada precisa ser instalado. Só o PC de casa do Sd Carpes roda o modelo.
- **Regras do rótulo e números dos testes:** no cabeçalho do `palpite_local.py`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 14/11/2026. Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell) e se o SSEG.exe está na 2.9.0 ou mais novo. Não há skill nem campo Instruções a atualizar nesta leva. Me diga em uma linha que os palpites da IA local só aparecem em PC com o Ollama ligado ou em processo cujos palpites já vieram prontos pelo servidor.
```

## 10/11/2026 — Revisão final em duas etapas; correção no Fable 5.2 (SSEG.exe 2.8.17 e 2.8.18)

- **Revisão final no SSEG.exe:** o `revisor-cia` só aponta o problema e o fundamento, sem escrever texto. O analista responde cada ponto num quadro (Corrigir, Manter ou o que ele quer), e o subagente novo **`corretor-cia`** (`.claude/agents/corretor-cia.md`, **Fable 5.2**) escreve o texto corrigido, que volta com Aplicar e Ignorar. "Pedir ajuste" também vai ao `corretor-cia`. Skill `ppci-revisao-cia`, `revisor-cia` e `politica-modelo-e-custo.md` atualizados.
- **CIA em construção (2.8.17):** o seletor "medida" passa a oferecer "RT: <nome>" (ART/RRT) e RU ou Proprietário com procurador (procuração).
- Se a conta não tiver o Fable 5.2, o `corretor-cia` não roda: trocar `model:` em `.claude/agents/corretor-cia.md` para `claude-opus-5-5`.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 10/11/2026. Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell). Depois rode a skill sseg-sincronizar-skills no sentido repositório → conta: deve aparecer como diferente ppci-revisao-cia. Confira também se a minha conta tem o modelo Fable 5.2 (claude-fable-5-2), usado pelo subagente corretor-cia; se não tiver, me avise. No fim, me diga o que ficou feito e o que depende de mim.
```

## 05/11/2026 — CT e recurso: documento editado no servidor, tabela só leitura

- **Skills `ppci-minuta-despacho` e `ppci-abertura-sessao`:** documento de CT ou recurso a deixar ou mexer sai da tabela do Drive, vai para o servidor e é editado lá, na pasta do processo (`~/SSEG/sseg/processos/<código>/`). Nas tabelas de CT e de recursos e FACTs a IA só lê e baixa: não edita célula, não marca "Finalizado" e não preenche coluna, nem pela API nem pelo Chrome. O que precisar mudar na tabela o analista faz.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 05/11/2026. Confira se o clone está em dia com o GitHub (no Claude Code, rode git pull; no Cowork, me peça para rodar no PowerShell). Depois rode a skill sseg-sincronizar-skills no sentido repositório → conta: devem aparecer como diferentes ppci-minuta-despacho e ppci-abertura-sessao. No fim, me diga o que ficou feito e o que depende de mim.
```

## 03/11/2026 — Normas: IT 25/2025 Parte 4 (CBPMESP) e RT 15 Parte 01/2023 incorporadas; SSEG.exe 2.8.4 a 2.8.8

- **IT 25/2025, Parte 4 — Armazenamento fracionado de líquidos igníferos** em `normas/pdf/IT25P4.pdf`, com conversão verificada (`normas/base/`, `normas/md/`) e transcrição comentada em `normas/it-25-2025-parte4-armazenamento-fracionado.md`. Vale no RS pela RT 01/2024, item 4.5.1; em vigor no CBMRS desde 01/07/2025. Índices atualizados (`00-indice-normativo.md`, `indice_normas.json` — "IT 25" passa a ser norma aceita para espuma e resfriamento no campo 4 —, `pasta-normas-local.md`).
- **RT 15 Parte 01/2023 — Brigada de Incêndio** com PDF oficial em `normas/pdf/RT15.pdf`; transcrição `normas/rt-15-parte01-2023-brigada-incendio.md` refeita a partir do PDF (antes era resumo), com o Anexo A (Tabelas 1 a 3) e o Art. 2º conferidos.
- **Instruções do projeto:** "Onde procurar primeiro" passa a contar **23 PDFs em 03/11/2026** e põe a IT25P4 na lista de arquivos de duas colunas; "Hierarquia das fontes" passa a citar a IT 25 (RT 01/2024, 4.5.1) entre as IT do CBPMESP que são norma da medida (espelho atualizado).
- **SSEG.exe 2.8.4 a 2.8.7:** menu lateral do SOL recolhido depois que o programa mexe na aba; prints na conversa (colar, arrastar, 🖼) e Enter envia; links do Anexo "L" da RT 05 Parte 1.1, da IT 25 Parte 4 e da RT 15.

### Prompt para atualizar

```text
No projeto SSEG, abra sseg/workflow/instrucoes-projeto-espelho.md e copie o texto entre os marcadores INÍCIO DO TEXTO DO CAMPO e FIM DO TEXTO DO CAMPO para o campo "Instruções" do projeto, substituindo tudo (mudou a contagem de PDFs para 23, a lista de arquivos de duas colunas e a IT 25 entrou na hierarquia das fontes). Depois atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar nas skills.
```

## 30/10/2026 — SSEG.exe 2.7.12: Lançar no SOL — "Geral" e "Adicionar correções"

- `sol_lancar.py`: "Geral"/população/campo 3 → Característica geral; medida que não casa com o campo 4 → item `MEDIDA_SEGURANCA_OUTRA` (botão "Adicionar correções", id da especSeguranca, opções `analise.medidas.outros`, lido do código do SOL em 30/10/2026). `api.py`: lançamentos para o mesmo item do SOL são juntados num texto só.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — check: linha transcrita da tabela cruzada com o campo 4

- `sseg.py check`/`travas` (e a pré-análise): sem linha conferida em `tabelas_conferidas.json`, cruza a linha **transcrita** do PDF com o campo 4. Medida exigida ausente vira erro; célula com nota vira atenção ("aplicar a nota"); medida do campo 4 fora da linha, atenção. Antes, nesse caso, só dizia "linha não conferida — não dá para cruzar", e uma medida exigida que faltava no campo 4 passou por 4 análises. Pré-análises da caixa refeitas no servidor em 30/10/2026. Célula com nota mostra o texto da nota, também quando a medida está no campo 4 (o Plano de Emergência X7 da 6D, "somente para D-5", saía como OK). Medida a mais no campo 4 sai como informação ("não se notifica", casos-referencia §4), não como atenção.

### Prompt para atualizar

```text
Atualize o SSEG desta pasta pelo chip GitHub (git pull). Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.11: processo redistribuído e concluído sai da caixa

- `porta.py` e `api.py`: processo que saiu da caixa do SOL depois da distribuição da planilha ao outro analista (`sol-caixa.json` com `saiu_em` e `lido_em` ≥ `distribuido`) continua de quem estava com ele; desce como concluído.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.10: botão "Processo concluído" e Início atualizado ao concluir

- Concluir processo grava `conclusao` (data, CIA/CA, nº da análise dos Marcos) em `analise.json`; o botão fica azul, "✓ Processo concluído", até chegar análise nova. Ao concluir, o programa roda o Atualizar do Início.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.9: processo redistribuído no SOL desce para quem está com ele

- `porta.py`: o que está na última leitura da caixa do SOL do servidor (`.caixa/caixa.json`) é do admin, mesmo com a planilha dando o processo a outro. `api.py`: na lista, processo da minha caixa do SOL é meu e a distribuição do outro analista (prazo e tipo) não conta.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.8: nº da análise para processo fora da planilha

- Lista do Início: sem `distribuicao.json`, a etiqueta "Nª análise" sai de `marcos-resumo.json` (campo `analise`).

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.7: conflito PC × servidor mostra o mais novo e o que muda

- `sincronizar.py --json` passa a trazer, para cada conflito, a hora de gravação dos dois lados, o lado mais novo e as diferenças (JSON campo a campo; texto linha a linha). A cópia do servidor vem só para comparar; nada é gravado até a escolha. O aviso do chip cita o arquivo.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 30/10/2026 — SSEG.exe 2.7.6: PDF da RT de Implantação do SOL, da RT 22 e da RT 05 Parte 08

- Bloco de norma do chat: "Não achei o PDF" para "RT de Implantação do SOL-CBMRS" (citada sem número), RT 22 e RT 05 Parte 08, com os PDFs em `normas/pdf/`. O mapa de `app/busca.py` passou a reconhecer as três.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 29/10/2026 — SSEG.exe 2.7.5: "Fora do prazo" só para o que está na caixa

- Card "Fora do prazo" e etiqueta da lista: concluído (CA ou CIA lançado) não conta mais; só processo na caixa com o prazo vencido. A 2.7.4 (fim de semana → segunda) foi desfeita: prazo = distribuído + 10 dias corridos.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 29/10/2026 — SSEG.exe 2.7.4: prazo da caixa no fim de semana vai para a segunda

- `estado_caixa` (app/api.py): distribuído + 10 dias corridos; caindo em sábado ou domingo, vence na segunda. Feriado não entra.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 29/10/2026 — SSEG.exe 2.7.3: o Claude descarta o próprio rascunho errado

- **Novo comando:** `sseg.py analise --pasta <processo> descartar e2` tira da coluna CIA um rascunho sem texto final salvo. Item salvo pelo analista não sai (quem exclui é ele, no botão "excluir"). As instruções do chat do SSEG.exe já mandam usar.

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 29/10/2026 — SSEG.exe 2.7.2: respostas do checklist e das perguntas do chat

- **Checklist:** a resposta escrita na pendência vai ao Claude com Enter ou pelo botão "Mandar N resposta(s)", que aparece enquanto você digita.
- **Perguntas do chat:** não mandam mais sozinhas no último clique; cada pergunta aceita complemento escrito, há observação geral e o botão "Mandar respostas".

### Prompt para atualizar

```text
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 29/10/2026 — RT 22/2023 (silos e armazéns graneleiros) na base

- **RT 22/2023** (M-5; vigente desde 29/10/2023; revogou a RT 22/2017) em `normas/pdf/RT22.pdf`, com conversão verificada e a transcrição comentada `normas/rt-22-2023-silos-armazens-graneleiros.md`: Tabela 1 do Anexo A lida na imagem (19 medidas, iguais nos três tipos de unidade), Anexo B das medidas próprias do M-5 e o 6.1.1.1 (essas medidas são marcadas no campo 4, não desenhadas).
- **Instruções:** a contagem de PDFs em "Onde procurar primeiro" passa a 21 e a RT22 entra na lista de arquivos de duas colunas.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 29/10/2026 e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Me entregue, num bloco único para copiar, o texto entre os marcadores INÍCIO e FIM de sseg/workflow/instrucoes-projeto-espelho.md, para eu colar no campo Instruções do projeto no lugar do texto inteiro.
3. Se eu tiver a pasta Carpes\Normas no PC, copie para ela o sseg/normas/pdf/RT22.pdf e, para Carpes\Normas\_md\, o sseg/normas/base/RT22.md com as imagens RT22-* de base/img.
```

## 28/10/2026 — SSEG.exe 2.7.1: voltar/avançar, Memorial SSEG e caixa da Conversa

- Topo do app com ← → ⟳ (histórico das páginas, Alt+setas e botões do mouse). Na página do processo, "Memorial SOL" sai e entra "Memorial SSEG", que abre a ficha da aba Processos. O print do memorial do SOL fica só na pasta, um por análise. Pedido do Átila.
- Corrige a caixa de mensagem da Conversa estreita: as classes do gráfico de colunas da 2.7.0 batiam com as da janela do processo.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 28/10/2026 — SSEG.exe 2.7.0: base do SOL em banco SQL, aba Processos com mapa e ficha, pré-análise antes da caixa

- Servidor: `sol_base.py` volta a coletar laudos e vistoria (`informacoes-processo`), preenche os Marcos de todas as pastas de `processos/` (474 de 486) e faz a pré-análise dos distribuídos que ainda não chegaram à caixa (`base-api-<ID>.json`). No fim de cada coleta, `sol_banco.py` monta o `solcbm.db` no formato da Consulta SOLCBM do Sgt Magalhães; `sol_consulta.py` responde por script (zero token), e o `porta.py banco` serve ao SSEG.exe.
- SSEG.exe 2.7.0: aba Processos com Painel (mapa e gráficos), Lista com mapa, Ficha completa do processo e Busca nas CIAs. Pedido do Átila; desenho do Sgt Magalhães.
- `CLAUDE.md`: o Claude consulta a base por `sol_consulta.py`, sem abrir os JSON. Explicação etapa por etapa em `workflow/base-do-sol-e-aba-processos.md`.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão" e faça git pull no clone. Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.17: lançar no SOL com script do clone atrasado

- `api._sol_lancar()`: se o `sol_lancar.py` do clone não tem o parâmetro que o .exe chama, faz `git_sinc.trazer` e recarrega; sem pull, pede "Sincronizar com o GitHub". Relato do Átila: o .exe 2.6.16 chegou antes do pull horário do clone.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.16: sem notificação, aprovar tudo inclui os Reprovados

- `sol_lancar.a_aprovar/aprovar_restantes(..., reprovados=True)` quando não há nenhuma exigência salva: o Reprovado também vira Aprovado (com `justificativas: []`). Rascunho sem texto salvo deixa de bloquear o "aprovar tudo" (só avisa). Com notificação, nada muda. Pedido do Átila.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.15: característica cai no campo 3 ao lançar

- `sol_lancar.achar`: nome que começa com "Característica" e não casa com nenhum item vai para "Característica geral" (ou "Tipo de edificação" / "Isolamento de risco", quando nomeados). Teste em `testar.py`. Select de medida da exigência ganha os itens fixos do SOL e as pranchas; `chat.py` diz ao Claude os nomes do campo 3. Relato do Átila.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.14: botões da coluna CIA

- Cabeçalho da coluna CIA: "copiar a CIA" vira link pequeno "⧉ copiar" ao lado do título; "revisão final" e "lançar no SOL" viram botões numerados (1 azul contornado, 2 vermelho cheio). Só visual; pedido do Átila.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.13: "Pôr na CIA" só quando o texto não está na coluna

- Bloco `sseg-exigencia` no chat: se o texto (espaços normalizados) já é o rascunho ou o final de alguma exigência, mostra "✓ na CIA, item N"; senão, o botão "Pôr na CIA" (rascunho de item novo). Reavalia a cada recarga do registro. Pedido do Átila: o botão duplicava a exigência que o Claude já tinha gravado com `rascunho`. Instrução do chat (`chat.py`) ajustada.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 27/10/2026 — SSEG.exe 2.6.12: Concluir processo (CIA/CA), botões do SOL agrupados, prancha na exigência

- Janela do processo: "Guardar memorial" + "Salvar processo" viram **Concluir processo** (modal CIA/CA → `processo_congelar` sem refazer → `processo_salvar(codigo, resultado)`). `sol_snapshot.salvar(..., resultado="CA")` / `porta.py sol-salvar <código> --ca`: confere nos Marcos que a última análise é CA, sem baixar CIA. Os três botões do SOL num grupo com cor por botão. Pré-análise: "ver tudo" vira "Revisar e mandar pro chat".
- Exigência ganha `pranchas` (lista das `elemGraficos` ATIVO, `processo.montar` → `elementos`). No "lançar no SOL", cada prancha marcada vira um grupo com "- Inconformidades já citadas acima." (só a frase padrão, sem listar medidas) (somado ao fim da caixa, se a prancha já tem exigência). Pedido do Átila, 27/10/2026.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 26/10/2026 — SSEG.exe 2.6.11: prazo da caixa contado como na planilha

- `tagEstado` (web/index.html): a etiqueta da caixa passa de "Prazo 29/10 · 3 dias" para "7 dias · prazo 29/10" (dias corridos desde a distribuição, o número da planilha; depois a data do prazo, "vence hoje" ou "venceu"). Cor sem mudança. Pedido do Átila: o "3 dias" não dizia se era o que faltava ou o que passou.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.10: PPCI só para o seu analista; quadro "Programa" do administrador

- `api.processos()` marca `meu` pelo analista do `distribuicao.json` (última palavra do nome × o analista do PC). Início e Quadro escondem o que não é meu.
- `porta.py`: quadro do Programa em `~/sseg-quadro/programa/`. `quadro` entrega ao admin; `quadro-mexer` com `"onde": "programa"` só admin. Relatos (`porta relato`), gatilhos dos Marcos e falha do login automático (`sol_caixa.py`) vão para lá, não para a seção. Pedido do Átila: "no quadro da seção somente o que for de todos; arrumar o programa fica para o Sd Carpes".

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.9: "lançar no SOL" sem CIA aprova tudo, com confirmação

- Sem exigência salva na coluna CIA, o botão "lançar no SOL" lista os itens em "Analisar" (`sol_lancar_aprovar_lista` com notificados vazio), pede confirmação e chama `sol_lancar` só com o aprovar. Exigência com rascunho e sem texto salvo bloqueia. Pedido do Átila.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.8: caixa na ordem da planilha da distribuição

- `distribuicao.py` grava `linha` (posição na aba ANÁLISE). O Início ordena a caixa pela distribuição, depois pela linha, depois pelo protocolo; os "Na caixa do SOL" sem planilha ficam no fim, pelos dias no SOL. Antes a ordem era só pelos dias no SOL (2.3.8/2.5.1). Pedido do Átila com a planilha na mão.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.7: revisão final com Aplicar/Ignorar; revisor sem bloqueio

- Bloco `sseg-revisao` no chat (`chat.GUIA_VISUAL`): uma linha por exigência, com id, veredito ok/corrigir/conferir, problema, fundamento e texto sugerido inteiro. Aplicar chama `api.processo_aplicar_revisao`: troca o `final`, guarda `final_antes_revisao` e marca `revisao`. Ignorar só registra.
- Janela do processo: liberados comandos que só leem (`cat`, `grep`, `head`, `tail`, `ls`, `wc`, `tr`, `pdfinfo`). O agente `revisor-cia` passa a ler com Read e `sseg.py norma --busca/--pagina`, um comando por vez, e entrega por exigência.
- Skill `ppci-revisao-cia`: seção do SSEG.exe atualizada.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Mudou a skill ppci-revisao-cia (revisão final no SSEG.exe: o analista aplica ou ignora cada sugestão). Rode a skill sseg-sincronizar-skills (ou suba o .zip). Depois atualize o SSEG.exe pelo chip "Nova versão".
```

## 20/10/2026 — SSEG.exe 2.6.6: aprovar o resto no lançamento; revisão final pelo subagente revisor-cia

- **Lançar no SOL** (`sol_lancar.a_aprovar`/`aprovar_restantes`): o que está em "Analisar" e não tem exigência na coluna CIA vira Aprovado, como o botão Aprovar do SOL (`editar-item` com APROVADO). O mapeamento dos itens também mudou:
  - RU e proprietário só entram com procurador (é quando o SOL mostra o botão), e o proprietário usa `idLicenciamentoProprietario`;
  - isolamento de risco só entra quando o RT marcou;
  - no fim, a aba do SOL recarrega.
- **Revisão final:** no SSEG.exe é o subagente `revisor-cia`, na mesma janela, antes de lançar (botão "revisão final"). `sseg.py revisar-cia --pasta` lê as exigências salvas da coluna CIA, sem precisar do PDF. Saiu o fluxo "Revisar CIA" do Início; checklist passo 16 atualizado.
- Skills mudadas: `ppci-revisao-cia` (descrição e seção do SSEG.exe) e `ppci-analise-processo` (lembrete da revisão). Agente `revisor-cia` com a entrada `--pasta`.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Mudaram as skills ppci-revisao-cia e ppci-analise-processo (revisão final pelo subagente revisor-cia no SSEG.exe). Rode a skill sseg-sincronizar-skills para instalar na minha conta (ou suba os .zip em claude.ai > Configurações > Capacidades > Skills > Substituir). Depois atualize o SSEG.exe pelo chip "Nova versão".
```

## 20/10/2026 — SSEG.exe 2.6.5: "lançar no SOL" pelo programa (sem Claude, sem token)

- Autorizado pelo Átila em 20/10/2026. `scripts/sol_lancar.py` grava no "Outros" de cada item como o botão Reprovar do SOL: `POST /analise-tecnica/editar-item`, com a lista inteira de justificativas (as opções prontas já marcadas ficam). "Demais inconformidades" vai por `PUT …/inconformidade`.
- O formato foi lido do código da própria página do SOL e conferido com leituras reais. Depois de gravar, o programa lê de volta e confere.
- Nunca conclui a análise nem emite a CIA. "Outras medidas" fica de fora: no SOL a ação dela é outra.
- Na janela do processo: coluna CIA → "lançar no SOL" → tela com item, status, texto e avisos → "Lançar os marcados". A exigência fica marcada como lançada.
- Muda o padrão da skill `sol-cbmrs-navegador` só no SSEG.exe: lá, lançar é pelo botão, não pelo navegador do Claude.
- Correção (relato do Sd Carpes, 20/10): `sincronizar.py` não para mais com `PermissionError` quando um arquivo que desce está aberto no Windows; ele fica em `presos` e volta na próxima. Arquivo escondido (`.analise-*.json`, temporário) não sincroniza.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". No primeiro uso do "lançar no SOL", lance um item que você ia notificar de qualquer forma e confira na tela do SOL antes de emitir a CIA. Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.4: print do memorial do SOL em cada análise

- `scripts/memorial_sol.py`: do JSON do licenciamento, `memorial SOL <N>.pdf` e `.txt` com tudo o que a página mostra. Inclui a norma de dimensionamento de cada medida, o laudo inteiro e a seção "Dados a verificar" (o que conferir na planta e os pontos `??`/`!!` da pré-análise). Também congela o `licenciamento <N>.json`.
- Roda sozinho uma vez por análise na leitura da caixa (servidor e PC) e no "Guardar memorial". Botão "Memorial SOL" na janela do processo. O `sseg.py resumo` lista os prints, para o Claude comparar a análise anterior com a atual.
- Já gerado para os 11 processos da caixa de 20/10/2026.
- Elementos gráficos (pre_analise.plantas, usado pela pré-análise e pelo print): cada planta sai como nova, mantida, substituída (com o que foi notificado nela) ou **NÃO TROCADA**, quando foi notificada na última CIA e o RT manteve a mesma. Mais a seção "O que mudou desde a análise anterior" (cadastro e campo 4), do `licenciamento <N-1>.json`.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Na janela de um processo da caixa, clique em "Memorial SOL" e confira o print. Nada a instalar na conta.
```

## 20/10/2026 — SSEG.exe 2.6.3: caixa do SOL manda no Início, caixa lida no Chrome de cada analista, "Reportar ao Claude" em todo erro

- **Caixa:** a lista do Início considera "na caixa" o que está na leitura mais recente da caixa do SOL (`sol-caixa.json`), mesmo antes da planilha das 7h47. Caso de 20/10/2026: o Atualizar das 07:47 leu a caixa antes de a planilha gravar os distribuídos do dia 19, e quatro processos sumiram.
- **Analista que não é o administrador:** o Atualizar lê a caixa no Chrome do próprio PC (`scripts/caixa_pc.py`, pela depuração do Chrome DevTools MCP), com JSON, Marcos, CIA anterior e pré-análise. Resolve a caixa do Sgt Magalhães, que só mudava pela planilha e ficava sem razão social.
- **Sincronizar:** arquivo gerado pelo SOL ou pela planilha que mudou dos dois lados desce do servidor sem virar conflito; conflito não segura mais o Atualizar.
- **Erros:** todo aviso de erro traz "Reportar ao Claude" (relato com erro, print e registro; vai ao servidor e vira cartão no Quadro). Ajuda → Meus relatos mostra o andamento.
- **Instalação:** passo do Chrome confere se há Chrome e a versão (144+), endereço copiado para colar, erro com "Tentar de novo", pedido de acesso pelo WhatsApp e a tela avança sozinha quando o administrador libera.
- **Saíram** o atalho "Abrir SOL", o Tampermonkey (`ferramentas/sol-entrar`) e a dependência da extensão Claude in Chrome no programa.

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Depois: Configuração → Chrome para o Claude deve estar todo verde (se não, a tela Instalação mostra o passo). Abra o SOL no Chrome, entre, e clique em Atualizar no Início: a sua caixa do SOL tem de aparecer com a razão social. Se tiver o atalho "Abrir SOL" na Área de Trabalho, pode apagar. Nada a instalar na conta.
```

## 19/10/2026 — SSEG.exe 2.6.2: janelas do programa usam a skill do clone, não a da conta

- `chat.py`: a janela do processo passa a apontar `sseg/skills/ppci-analise-processo/SKILL.md`; as janelas de fluxo, o SKILL.md do clone. As duas proíbem as skills da conta (`anthropic-skills:ppci-*` etc.), que só mudam com o upload do .zip.
- Consequência: dentro do SSEG.exe, skill nova vale na próxima rodada de hora em hora, sem upload. O .zip na conta continua só para o claude.ai (site, app, Cowork).

### Prompt para atualizar

```
Atualize o SSEG.exe pelo chip "Nova versão". Nada a instalar na conta.
```

## 19/10/2026 — SSEG.exe 2.6.1 e skill ppci-analise-processo: perguntas com botão, sem pedir licença para ler

Feito depois de revisar o registro das 7 análises de 16 a 19/10 (`analise.json`: 83 a 261 mil tokens; até 23 pendências numa análise, um terço repetida; perguntas sobre o que já estava na pasta).

- **SSEG.exe:** o bloco `sseg-perguntas` aceita `"tipo": "simnao"` e `"opcoes"`; o clique responde e, com o bloco todo marcado, manda sozinho com "Siga.". `"titulo": "Conferir na planta"` agrupa o que é para olhar na planta. Conversa nova de processo recebe o `sseg.py resumo` junto da 1ª mensagem. "Salvar processo" lista as pendências abertas.
- **Skill `ppci-analise-processo`** (seção "Na janela do processo"): perguntas fechadas com botão, um bloco só para a planta, não pedir licença para ler nem para marcar passo, não refazer o resumo.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Mudou a skill ppci-analise-processo (seção "Na janela do processo do SSEG.exe": perguntas com botão Sim/Não, "Conferir na planta" num bloco só, não pedir licença para ler nem para marcar passo). Rode a skill sseg-sincronizar-skills para instalar a versão nova na minha conta (ou suba o .zip em claude.ai > Configurações > Capacidades > Skills > Substituir). Depois atualize o SSEG.exe pelo chip "Nova versão".
```

## 19/10/2026 — SSEG.exe 2.6.0: Guardar memorial e Salvar processo

- Janela do processo: **Guardar memorial** (`porta.py sol-congelar` → `sol_snapshot.py congelar`: `memorial N.pdf` e `licenciamento N.json`, N = análise em andamento nos Marcos) e **Salvar processo** (`sol-salvar`: baixa a CIA, grava `CIA N.pdf` sem sobrescrever, sincroniza). Só leitura do SOL; só o administrador (a sessão do SOL é dele).
- Os nomes já estavam na lista do `enviar.py`: sobem ao servidor e descem ao PC. As plantas (R00-….pdf) continuam fora.

### Prompt para atualizar

```
Faça git pull no clone do SSEG (e no clone do servidor, se houver). Só código do SSEG.exe e dos scripts do servidor mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.6: de hora em hora só traz; envia quando um processo termina

- Rodada horária: `git_sinc.trazer` (pull --ff-only) e `sseg.py trazer` (só desce do servidor). Envio (commit pelas travas + push, e `servidor_aplicar`) só quando `processos()` vê um código novo em "concluído" (referência em `concluidos-vistos.json`, ao lado do config). Desliga com `"auto_sinc": false`.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Só código do SSEG.exe mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.5: sincronização automática de hora em hora

- O SSEG.exe roda sozinho, a cada hora (a primeira, 2 min depois de abrir): GitHub (`git_sinc.sincronizar`: pull --ff-only, add sem -f, commit pelas travas, push) e servidor (`servidor_planejar` → `servidor_aplicar({})`).
  Conflito e arquivo mexido há menos de 10 min ficam para a próxima rodada / para o clique. Desliga com `"auto_sinc": false` no config.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Só código do SSEG.exe mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.4: botão Refazer pré-análise

- Janela do processo: **Refazer pré-análise** chama `pre_analise.py <código> --forcar --pasta <pasta dos processos>` (script novo `--pasta`). Sem modelo.
- A pré-análise lê `api-*.json`, `anterior-api-*.json`, `marcos-resumo.json` e `cia-ultima.txt`. Arquivo solto na pasta (PDF, planta) não entra nela.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Só código do SSEG.exe e do pre_analise.py mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.3: Atualizar relê a caixa sem depender do "Testar conexão"

- O botão Atualizar decidia "sou administrador?" pelo último "Testar conexão"; sem ele, pulava a leitura da caixa. Agora pede ao servidor, que recusa quem não é admin.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Só a tela do SSEG.exe mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.2: chips do topo juntados em um só

- Os chips Programas, Pastas, Servidor, SOL e GitHub ficam dentro de um chip **Sistema**, que mostra o pior estado e abre a lista ao clicar.

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Só a tela do SSEG.exe mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe 2.5.1: botão Atualizar no Início e processo lançado desce da lista

- **Início → Atualizar** (administrador): lê a caixa do SOL agora no servidor, sincroniza e reordena. O de cima da caixa leva a etiqueta "Próximo".
- **Servidor:** `sol_caixa.py` marca `saiu_em` no `sol-caixa.json` do processo que estava na caixa na leitura anterior e não está mais
  (CA ou CIA lançados) e atualiza os Marcos dele uma vez. O app mostra esse processo como concluído, com o resultado dos Marcos, até a planilha de distribuição trazer o concluído.

### Prompt para atualizar

```
Faça git pull no clone do SSEG (e no clone do servidor, se houver). Só código do SSEG.exe e do sol_caixa.py mudou: nenhuma skill nem as Instruções.
```

## 19/10/2026 — SSEG.exe: campo "Login do SOL" e segundo PC do administrador em um clique

- **Configuração → Login do SOL:** matrícula e senha digitadas uma vez no programa. O Gravar manda ao servidor
  (`porta.py sol-senha-gravar`, só admin, pela entrada padrão do SSH, arquivo 600, solta a trava) e guarda a cópia
  deste PC no Gerenciador de Credenciais do Windows (`app/cofre.py`). Apagar remove dos dois. A senha não vai para
  log, chat nem Git.
- **Segundo PC do administrador:** no PC novo, "Pedir acesso" com o nome do próprio administrador; no PC dele, "Liberar
  acesso" com o código. O `porta.py autorizar` com o nome do admin não recusa mais: acrescenta a chave como outro PC
  dele (`admin-chave`, sem restrição, uma vez só, sobrevive ao regravar das chaves de analista).
- **Scripts:** `porta.py` (ações `admin-chave`, `sol-senha-gravar`, `sol-senha-apagar`), `sol_senha.py` (`salvar`, `remover`).

### Prompt para atualizar

```
Faça git pull no clone do SSEG. Mudou só código do SSEG.exe e dos scripts do servidor (nenhuma skill nem as
Instruções). Se o servidor tiver clone próprio, rode git pull lá também. Depois, em Configuração → Login do SOL,
grave a matrícula e a senha (eu digito).
```

## 17/10/2026 — SSEG.exe 2.3.22 e skill ppci-analise-processo: menos pergunta, menos trava, reanálise focada

Feito depois de ler as conversas das 4 análises de 16 e 17/10 (guardadas no servidor, fora do Git).

- **Skill `ppci-analise-processo`:** seção nova "Na janela do processo do SSEG.exe". Pede para ler a
  pasta antes de perguntar (`sseg.py resumo`), para não repetir pergunta e para tratar a reanálise como
  a última CIA mais o que mudou (assunto novo vai em "Observações"). Também fixa o fechamento curto
  ("Pode aprovar (CA)"; deferir é só de recurso, laudo e CT), tira a manutenção do SSEG das pendências
  do processo e manda buscar norma pelo `sseg.py norma` ou pelo `localizador-normas`.
- **Scripts:**
  - `sseg.py resumo` e `sseg.py norma` (página da tabela, busca de trecho, imagem);
  - check com a linha transcrita da tabela e as notas;
  - pendência parecida recusada;
  - pré-análise com o cadastro do SOL.
- **SSEG.exe 2.3.22:** instruções da janela do processo com a lista de comandos e as mesmas regras,
  e o Poppler na frente do PATH.
- **Para guardar as conversas:** `"cleanupPeriodDays": 365` em `%USERPROFILE%\.claude\settings.json`
  (o padrão apaga depois de 30 dias).

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão 2.3.22 (17/10/2026) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, rode git pull (no Cowork, me peça para rodar no PowerShell).
2. Rode python sseg/scripts/testar.py e me diga o resultado.
3. Me diga para abrir o SSEG.exe e aceitar a "Nova versão" (2.3.22).
4. A skill ppci-analise-processo mudou: gere o .zip com Python (zipfile, caminho ppci-analise-processo/SKILL.md) e me diga para subir em claude.ai > Configurações > Capacidades > Skills > Substituir.
5. Em %USERPROFILE%\.claude\settings.json, acrescente "cleanupPeriodDays": 365 sem apagar o que já está lá.
```

## 16/10/2026 — SSEG.exe 2.3.2 (copiar por item na CIA, commit com mensagem pronta) e RT 05 Parte 08 na base

- **GitHub (2.3.2):** a tela Sincronizar já abre com a mensagem do commit escrita a partir dos arquivos mudados; é só conferir e acrescentar o porquê.

- **CIA:** cada exigência tem "Copiar" (texto pronto para a caixa Especificar do SOL) e, agrupado por medida, cada medida tem "copiar a medida", com a contagem dos 2.000 caracteres. A caixa da exigência abre do tamanho do texto e a alça de altura fica embaixo do item.
- **Chat:** a caixa de escrever abre maior, cresce com o texto e a alça fica em cima.
- **Normas:** a RT 05 Parte 08/2016 (Símbolos Gráficos) entrou em `normas/pdf/RT05P08.pdf`, com conversão verificada e transcrição da Tabela 1 (o que deve constar junto a cada símbolo). PDFs em `normas/pdf/`: 20. **Campo Instruções:** a contagem em "Onde procurar primeiro" passa a "20 em 16/10/2026" e a RT05P08 entra na lista de duas colunas — copiar do espelho.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão 2.3.2 (16/10/2026) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você mesmo.
2. Rode python sseg/scripts/testar.py e me diga o resultado.
3. Me diga para abrir o SSEG.exe e aceitar a "Nova versão".
4. Me entregue o texto do campo Instruções de sseg/workflow/instrucoes-projeto-espelho.md (entre os marcadores) para eu colar no projeto: mudou a contagem de PDFs.
5. Copie sseg/normas/pdf/RT05P08.pdf para C:\Users\55519\Desktop\Carpes\Normas e sseg/normas/base/RT05P08.md com as imagens RT05P08-* de base/img para Carpes\Normas\_md.
```

## 15/10/2026 — SSEG.exe 2.3: CT e recursos nos cards, Quadro da seção

- **CT e recursos:** o servidor lê todo dia útil as planilhas de CT e de recursos e marca na pasta de cada processo o que está aberto. Cards novos: CT marcadas (minuta sem Finalizado), CT com a chefia, Recursos (para redigir) e Recursos com a chefia. Quando a chefia finaliza na planilha, sai sozinho. Se o recurso é seu num processo de outro analista, a pasta aparece para você também.
- **Quadro da seção:** na tela Quadro, a tarefa nova pode ser da seção (todos veem) ou só sua. Na da seção: "Pegar" põe o seu nome, e quem criou ou pegou move, edita e escreve o que foi feito; o cartão mostra início e fim.
- **Abre em 3 s** (antes 20 s com o espelho ligado) e os **cards mudam de ordem arrastando** (2.2.2).

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão 2.3 (15/10/2026) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você mesmo.
2. Rode python sseg/scripts/testar.py e me diga o resultado.
3. Me diga para abrir o SSEG.exe e aceitar a "Nova versão". Os cards de CT e de recursos aparecem em "+ card"; o Quadro da seção, na tela Quadro (precisa do acesso ao servidor: Configuração → Servidor).
```

## 15/10/2026 — SSEG.exe 2.2: instalador e vários analistas no servidor

- **Instalação:** quem baixa o SSEG.exe e abre cai na tela Instalação (menu ☰). Ela põe o programa em `%LOCALAPPDATA%\Programs\SSEG` com atalho na Área de Trabalho e no Menu Iniciar, instala Git, Python, Poppler e Claude Code, faz o login, cria as pastas e pergunta quem é você. Sem administrador e sem PowerShell.
- **Servidor para todos:** Configuração → Servidor → "Pedir acesso" gera um código; mande ao Átila. Liberado, o Sincronizar processos leva e traz só os SEUS processos (a planilha da distribuição diz de quem é cada um). Sua chave só fala com o SSEG no servidor, sem acesso ao resto.
- **Processos de todos numa pasta por código:** quando o processo passa de um analista para outro, a pasta vai inteira ao novo responsável, com o registro de quem já passou.
- **Chrome para o Claude** (Configuração, opcional): o Claude lê a página do SOL já aberta no seu Chrome pelo DOM, sem print.
- **Trava do banco de notificações:** no Windows ela deixava passar alteração no texto validado (erro de acento na mensagem); corrigida.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão 2.2 (15/10/2026) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você mesmo.
2. Rode python sseg/scripts/testar.py e me diga o resultado.
3. Me diga para abrir o SSEG.exe e clicar em "Nova versão" (ou baixar em https://github.com/atilacarpes96/SSEG/releases/latest) e depois abrir o menu ☰ → Instalação e resolver o que estiver com ✗.
4. Se eu quiser usar o servidor: Configuração → Servidor → "Pedir acesso" e mandar o código ao Átila.
```

## 12/10/2026 — SSEG.exe 2.1: janela do processo, conversas sem terminal, respostas visuais

- **Janela do processo:** "Analisar processo" (ou "abrir" em Processos em andamento) mostra três colunas — conversa com o Claude dentro do programa, checklist (pendências, os 16 passos e as medidas do SOL com o Anexo L) e CIA em construção. O Claude só começa quando você manda a primeira mensagem.
- **Nenhum fluxo abre terminal:** os outros botões abrem uma janela de conversa do programa, com a mensagem sugerida no campo. Terminal e "Copiar o prompt" ficam no ⋯.
- **Respostas visuais:** tabelas de verdade, selo de status, cartões, tabela da definidora, perguntas com campo de resposta, cartão de exigência com "Pôr na CIA" e [PDF] da norma.
- **CIA:** vale o texto que você salva; o do Claude fica como rascunho, à parte.
- **Novo comando:** `sseg.py analise --pasta <processo> pendencia|exigencia|passo|ver` grava no `analise.json` da pasta do processo (fica fora do GitHub; vai ao servidor pelo Sincronizar processos).

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão 2.1 (12/10/2026) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Rode python sseg/scripts/testar.py e me diga o resultado.
3. Me diga para abrir o SSEG.exe e clicar em "Nova versão" (ou baixar em https://github.com/atilacarpes96/SSEG/releases/latest).
4. Me explique em três linhas a janela do processo: o Claude só começa quando eu escrevo; o texto que vale na CIA é o que eu salvo; o terminal fica no botão ⋯.
```

## 12/10/2026 — SSEG.exe 2.0: interface nova e ganchos que acham o Python

- **SSEG.exe 2.0:** interface nova (HTML, no componente do Edge do Windows). Barra de estado no alto (Programas, Pastas, Servidor, GitHub com contador, Nova versão), menu ☰ (Início, Buscar normas, Configuração, Ajuda), conversas por demanda e processos em andamento na tela inicial, mensagens em "Detalhes" no rodapé. A lógica é a mesma da 1.3; sem o componente do Edge, abre a janela antiga.
- **Busca (1.2.2):** cada resultado tem [PDF], que abre a norma oficial na página do trecho.
- **SOL sem teclado (1.3.0, opcional):** atalho "Abrir SOL" e passos do Tampermonkey, em Configuração.
- **Ganchos do Claude Code:** passam por `.claude/hooks/rodar.sh`, que pula o `python3` da Microsoft Store e liga o UTF-8 (o gancho Stop dava "Python não foi encontrado" no Windows).

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 12/10/2026 e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Confira que .claude/settings.json chama sh "$CLAUDE_PROJECT_DIR/.claude/hooks/rodar.sh" nos 5 ganchos.
3. Rode python sseg/scripts/testar.py e me diga o resultado.
4. Me diga para abrir o SSEG.exe e clicar em "Nova versão" (ou baixar em https://github.com/atilacarpes96/SSEG/releases/latest).
```

## 11/10/2026 — SSEG.exe 1.1.0 e revisor-cia com nome completo de modelo

- **Subagente `revisor-cia`:** `model: sonnet` passa a `model: claude-sonnet-5-5`. O atalho funcionava, mas a regra é nome completo (o atalho `haiku` ainda aponta para o 4.5) e o `testar.py` agora barra atalho.
- **Programa SSEG.exe 1.1.0:** botão "Sincronizar com o GitHub" (pull, commit e push com conferência; dado de processo fica fora), "Sincronizar processos" com o servidor por SSH, um botão por tipo de conversa (abre o Claude Code com o modelo e o esforço da política), Subagentes, Gasto em tokens, Reportar bug, Procurar atualização e atualização automática do próprio programa.
- **Travas do commit** no pre-commit do git: valem também para commit fora do Claude.
- **Fonte única das conversas:** `workflow/fluxos.json`, gerado da política pelo `painel.py`; aparece na aba Conversas deste painel.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 11/10/2026 e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Confira em .claude/agents/revisor-cia.md que está model: claude-sonnet-5-5.
3. Rode python sseg/scripts/testar.py e me diga o resultado.
4. Me diga para baixar o SSEG.exe em https://github.com/atilacarpes96/SSEG/releases/latest (se eu já tenho a 1.0.6, ele mesmo oferece "Atualizar o programa").
```

## 08/10/2026 — Programa SSEG para o PC (SSEG.exe)

- **Novo programa `SSEG.exe`** em https://github.com/atilacarpes96/SSEG/releases/latest: cria a pasta dos processos e baixa o SSEG do GitHub se ainda não estiver no PC, confere Git, Python e Poppler, e o botão **Verificar atualizações** mostra o que mudou no GitHub e faz o `git pull`. Skill que mudou sai em `.zip` pronta para subir na conta. Tem atalho para este Painel.
- Não dá commit nem push e não força nada: se o pull conflitar, ele avisa e não mexe.
- Na primeira vez o Windows avisa que o programa não tem assinatura: Mais informações → Executar assim mesmo.

### Prompt para atualizar

```text
Quero começar a usar o programa SSEG.exe (mudança de 08/10/2026). Me guie, sem rodar nada por mim:
1. Me diga para baixar o SSEG.exe em https://github.com/atilacarpes96/SSEG/releases/latest e abrir (se o Windows avisar, Mais informações > Executar assim mesmo).
2. Me ajude a preencher as duas pastas do programa: onde já está o meu clone do SSEG (confira com git rev-parse --show-toplevel) e a minha pasta dos processos (print ppci).
3. Me peça para clicar em "Criar / conferir pastas" e depois em "Verificar atualizações", e para colar aqui o que aparecer no quadro de baixo se tiver algum ✗.
```

## 08/10/2026 — Processo no PC, memorial e CIA no servidor

- **Onde roda a análise:** no PC do trabalho, numa conversa **Local** do app do Claude (Novo → Local → pasta do SSEG), uma por processo. É onde estão o Chrome logado no SOL e os arquivos baixados.
- **Novo comando `sseg.py enviar`:** leva à pasta do processo no servidor os JSON, `<N>.pdf`, a CIA e o memorial, por SSH. Planta baixa não vai: só serve na hora e o SOL guarda o original. A `ppci-analise-processo` passou a chamá-lo ao abrir e ao arquivar o processo.
- **Quem não tem servidor:** nada muda. O envio falha com aviso de uma linha e a análise segue.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a mudança de 08/10/2026 (processo no PC, memorial no servidor) e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Rode a skill sseg-sincronizar-skills no sentido repositório → conta. Deve aparecer como diferente: ppci-analise-processo. No Claude Code, em vez do cartão, gere o .zip com o zipfile do Python, como manda o CLAUDE.md, e me diga onde ficou.
3. Se eu não tenho servidor, me diga em uma linha que o passo "enviar" da skill vai só avisar e seguir.
```

## 08/10/2026 — Haiku 5.5 na pergunta rápida e nos subagentes

- **Modelo de cada conversa:** pergunta rápida, notificação avulsa com modelo do banco e sincronização passam do Sonnet 5.5 médio para o **Haiku 5.5 médio**. Análise de processo e revisão final da CIA continuam em **Sonnet 5.5 alto**.
- **Subagentes do Claude Code:** `localizador-normas` e `sol-leitor` passam do Haiku 4.5 para o Haiku 5.5. No arquivo vai o nome completo, `claude-haiku-5-5`, porque o atalho `haiku` ainda aponta para o 4.5.
- **Motivo:** no teste de 08/10 (66 execuções) o Haiku 5.5 médio tirou 97 nas onze tarefas, sem erro fatal, contra 91 do Sonnet 5.5 médio e 67 do Haiku 4.5. Na definidora e na revisão ficou abaixo do Sonnet alto, por isso essas seguem no Sonnet. Detalhes em `workflow/politica-modelo-e-custo.md`.
- **Skills:** `ppci-analise-processo` e `sol-cbmrs-navegador` só trocaram a menção ao modelo.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 08/10/2026 e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Rode a skill sseg-sincronizar-skills no sentido repositório → conta. Devem aparecer como diferentes: ppci-analise-processo e sol-cbmrs-navegador. No Claude Code, em vez do cartão, gere um .zip por skill com o zipfile do Python, como manda o CLAUDE.md, e me diga onde ficaram.
3. Confira em .claude/agents/ que localizador-normas e sol-leitor estão com model: claude-haiku-5-5.
4. Feche com três linhas: análise de processo e revisão final da CIA em Sonnet 5.5 alto; pergunta rápida e notificação avulsa em Haiku 5.5 médio; Haiku 5.5 no máximo não compensa (gasta muito e demora).
```

## 06/10/2026 — Modelo de cada conversa, formato do SOL e minuta de despacho

- **Nova skill `ppci-minuta-despacho`:** ata de consulta técnica (FACT) e despacho de recurso com até 2.000 caracteres, só o que foi tratado ou alegado e conclusão prática em cada ponto (orientação do Chefe da SSeg de 05/10/2026).
- **Instruções:** empate no grau de risco entre predominantes → parar e levar ao analista (RT 01/2024, 5.1.2); texto de notificação já no formato da caixa do SOL (quebra de linha e "- ", cada parágrafo numa linha só).
- **Modelo de cada conversa:** análise de processo e revisão final da CIA em **Sonnet 5.5 alto**, a revisão sempre em conversa nova; pergunta rápida, notificação avulsa com modelo do banco e sincronização em **Sonnet 5.5 médio**. O teste de 214 execuções que embasou está em `workflow/politica-modelo-e-custo.md`.
- **Revisão da CIA:** o `sseg.py revisar-cia` passou a apontar requisito de instalação transcrito (é de vistoria), artigo do Decreto junto com item de RT, REITERO numa 1ª análise e caixa sem hífen; a skill manda declarar certo o texto que está certo, sem reescrever.
- **Skills:** seção "Desculpas que não valem" em `ppci-analise-processo`, `ppci-notificacao-cia`, `ppci-revisao-cia` e `ppci-minuta-despacho`, com os atalhos que os modelos tomaram no teste.
- **Claude Code:** hooks em `.claude/settings.json` (pull ao abrir a sessão; commit barrado com arquivo de processo ou com teste falhando; texto validado do banco protegido) e `python3 sseg/scripts/testar.py`. Precisa de `python3` no PATH.
- **Código de processo:** citar só o código num doc versionado pode; arquivo de processo, CIA, JSON, planta, print e dado de proprietário ou RT continuam fora do GitHub.

### Prompt para atualizar

```text
Atualize o meu lado do SSEG para a versão de 06/10/2026, nesta ordem, e no fim me diga o que ficou feito e o que depende de mim:
1. Confira se o clone está em dia com o GitHub (git status e git log -1). Se estiver atrás, me peça para rodar git pull no PowerShell; no Claude Code, rode você.
2. Rode a skill sseg-sincronizar-skills no sentido repositório → conta. Devem aparecer como diferentes ou novas: ppci-analise-processo, ppci-notificacao-cia, ppci-revisao-cia, ppci-incorporar-norma, sol-cbmrs-navegador e a nova ppci-minuta-despacho. No Claude Code, em vez do cartão, gere um .zip por skill com o zipfile do Python, como manda o CLAUDE.md, e me diga onde ficaram.
3. Me entregue, num bloco único para copiar, o texto entre os marcadores INÍCIO e FIM de sseg/workflow/instrucoes-projeto-espelho.md, para eu colar no campo Instruções do projeto no lugar do texto inteiro.
4. Feche com três linhas: análise de processo em Sonnet 5.5 alto; revisão final da CIA em conversa nova com Sonnet 5.5 alto; pergunta rápida e notificação avulsa em Sonnet 5.5 médio.
```
