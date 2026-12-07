# Portaria CBMRS/DSPCI n.º 010/2018 — Procedimentos de análise e vistoria do PPCI completo

Transcrita do PDF oficial em **07/12/2026** (`PORTARIA10.pdf`, 18 p., coluna única; PDF trazido pelo Átila para
`Carpes\Normas\portaria 10.pdf`). Ver [[00-indice-normativo]], [[rt-05-parte01-1-2016-ppci-completo]] e
[[rt-implantacao-sol-cbmrs]].

## Identificação

| Campo | Dado |
|---|---|
| Norma | **Portaria CBMRS/DSPCI n.º 010/2018** |
| Ementa | "Estabelece procedimentos para aplicação da Resolução Técnica CBMRS n.º 05, Parte 1.1 – Processo de segurança contra incêndio: Plano de Prevenção e Proteção Contra Incêndio na forma completa" |
| Assinada | 08/10/2018 — Cel QOEM Cleber Valinodo Pereira, Comandante-Geral do CBMRS |
| Publicada | **DOE n.º 197, de 16/10/2018** |
| Vigência | **na data da publicação** (Art. 15) — 16/10/2018 |
| Revoga | a **Portaria n.º 004, de 08/11/2016** (Art. 14) |
| Hierarquia | Portaria do próprio CBMRS — abaixo das RTs; procedimento interno de análise e vistoria |

⚠️ **Escrita na era SISBOM-MSCI.** Fala em **NCA** (Notificação de Correção de Análise), NCV, MDASCI e upload no
SISBOM. No SOL o documento equivalente à NCA é a **CIA**. Não há no projeto norma que revogue a Portaria
(conferido nos PDFs de `normas/pdf/` em 07/12/2026), mas a listagem oficial de portarias não foi conferida.

## O que regula

| Art. | Assunto |
|---|---|
| 1º | Protocolo de análise do PPCI completo: só conferência de existência de documentos (alíneas a–l) |
| 2º | **Análise do PPCI completo**: ART/RRT (I), procuração (II), taxa (III), comprovante de existência (IV), laudo de inviabilidade (V), MDASCI (VI), plantas e cortes (VII); §§ 1º a 7º |
| 3º | **Protocolo de reanálise**; § 2º: reanálise confere só os itens apontados na NCA |
| 4º | Aprovação na análise (Oficial do Corpo Técnico) |
| 5º a 8º | Vistoria e revistoria; Art. 6º, § 5º: mesma regra de autotutela para a NCV |
| 9º | Renovação do APPCI; § 3º: mesma regra de autotutela |
| 10 | Vistoria extraordinária |
| 11 e 12 | MAAC e FAL (protocolista) |
| 13 | Ciência dos documentos (eletrônica: leitura digital ou 30 dias da emissão) |
| Anexos | A — Relatório de Análise; B — Relatório de Vistoria; C — Recibo de Entrega de Documentos |

## Art. 2º, § 2º — incorreção não apontada na análise anterior (texto conferido no PDF, pág. 3)

> "§ 2º Todas as incorreções constatadas deverão ser apontadas na NCA. As incorreções não apontadas na primeira
> análise realizada deverão ser objeto de nova notificação, com base no poder de autotutela da administração
> pública, sem prejuízo à apuração do erro administrativo do analista que deixou de realizar a notificação,
> conforme a RTCBMRS n.º 05 – Parte 1.1/2016, e suas alterações."

## Art. 3º, § 2º — escopo da reanálise (texto conferido no PDF, pág. 4)

> "§ 2º A reanálise do PPCI na forma completa deverá ser realizada, preferencialmente, pelo servidor que efetuar a
> primeira análise, devendo ser conferidos novamente somente os itens apontados na NCA."

Combina com a **RT 05 Parte 1.1/2016, item 6.4.4.2** ("Na reanálise, serão verificados somente os itens apontados
na NCA…").

## Aplicação na reanálise

- **Regra geral:** reanálise confere o que a CIA anterior apontou (Art. 3º, § 2º; RT 05 P1.1, 6.4.4.2). Achado novo
  é exceção: o SSEG avisa e o analista decide.
- **Se o analista decidir notificar a incorreção nova**, o fundamento do *procedimento* é o **Art. 2º, § 2º**:
  incorreção não apontada antes **deve** ser notificada (obrigação, não faculdade), pelo poder de autotutela. Isso
  ampara o analista contra o recurso "não foi apontado na análise anterior".
- **A exigência em si continua com o seu próprio fundamento** (a RT da medida). A Portaria não cria exigência
  técnica; ela só legitima notificar agora o que deveria ter sido notificado antes.
- Observação padrão, em parágrafo próprio no fim da notificação (texto do SSEG, não validado pela chefia):

  > Exigência não apontada na análise anterior, notificada com base no poder de autotutela da administração
  > pública, conforme o Art. 2º, § 2º, da Portaria CBMRS/DSPCI n.º 010/2018.

- **Não usar** com REITERO (exigência já notificada) nem na 1ª análise.
- **Armadilha:** o texto fala em "primeira análise realizada". Na 3ª análise em diante, o item novo também não foi
  apontado na primeira análise — a regra vale igual.
- **Citação errada já ocorrida:** a regra foi lembrada como "art. 1º, inciso VII". O inciso VII é do **Art. 2º** e
  trata da análise das plantas; a regra da incorreção não apontada é o **Art. 2º, § 2º**.

## Notas sobre a conversão

`normas_converter.py` + `normas_verificador.py`: V1–V3, V5 e V6 sem divergência; V4 acusa 2 parágrafos nas linhas
pontilhadas do formulário do Anexo A (Relatório de Análise), sem conteúdo normativo — falha conferida, registrada em
`base/verificacao.json`.
