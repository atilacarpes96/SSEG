---
name: preparo-reanalise-e-quadro-azul
description: Como o Claude prepara reanálises no servidor antes ou depois da distribuição (consulta de licenciamento, IA local, quadro azul, vereditos) e as lições de operação que já custaram retrabalho
sources: [claude-code]
---

# Preparo de reanálise e quadro azul — operação

O que o código faz está no cabeçalho de `scripts/palpite_local.py` e `scripts/preparar_caixa.py` e nas entradas de
`atualizacoes.md`. Aqui fica **como operar**, com o que se aprendeu fazendo (06/12/2026).

## Preparar antes de cair na caixa

- Processo que ainda não foi distribuído pode ser preparado pela **consulta de licenciamento** (`sol_caixa.buscar(aba,
  "%s/%s" % (sc.LICENCIAMENTO, ident))`), sem esperar a caixa de análise. Quando a distribuição sai, a pasta já está
  pronta no SSEG.exe.
- Situação dos processos do analista: cruzar `distribuicao.json` com a situação no SOL (só leitura).
- Depois de preparar: `pre_analise.pre_analisar(cod, forcar=True)` e sincronizar. O PC do quartel recebe pelo botão
  "Sincronizar" do SSEG.exe quando o SSH não responde.

## IA local (quadro azul)

- `preparar_caixa.py` e `palpite_local.py rodar` só usam a IA local se **`SSEG_OLLAMA`** estiver exportado:
  `export SSEG_OLLAMA=$(head -1 ~/sseg-acesso/ollama.txt)`. Sem isso o log diz "IA local não está ligada" mesmo com
  o PC de casa ligado. Conferir antes: `curl -s -o /dev/null -w "%{http_code}" $SSEG_OLLAMA/api/tags` → 200.
- **Termo de busca:** termo de várias palavras ("SAÍDA 05") casa em vários lugares da prancha e o `preparar` recusa
  ("o termo aparece em N lugares"). Usar um token único da cota ou do texto ("220X210") e `termo_antes` com o valor
  da planta anterior ("200X210").
- Depois da rodada, o Claude revisa cada palpite e grava o veredito (`palpite_local.py --pasta <p> veredito <n>
  verde|ambar|vermelho "<título>" "<explicação>"`) e regenera o resumo (`resumo_ia.gravar(pasta)`). Palpite que a IA
  deu "cumpriu" sem prova legível no recorte fica âmbar, não verde.
- **Conferir ONDE a IA olhou, não só o que ela disse.** No A00020975AA002 a exigência era da fachada principal e o
  termo "ABERTURAS" levou o recorte à fachada fundos; o dossiê saiu "cumpriu (alta)" sobre o desenho errado. Para
  refazer: achar um token único dentro do desenho certo (ver `plantas/*.bbox.json` ou `procurar`) e rodar `preparar`
  com novo `termo`/`prancha`/`esperado` dizendo qual vista olhar. Desde 06/12/2026 o `preparar` descarta a rodada
  velha quando termo ou prancha mudam (antes o veredito do Claude fazia a rodada velha sobreviver).
- **Vista certa (desde 06/12/2026, automático).** Exigência que nomeia vista (fachada principal/fundos/direita,
  corte AA, térreo, cobertura, mezanino, Nº pavimento) só aceita o termo dentro do desenho daquela vista: o título
  (letra maior que a mediana, começando por PLANTA/FACHADA/CORTE…) logo abaixo do ponto. Termo fora da vista vira
  recorte do próprio desenho (convenção: título embaixo, à esquerda). Todo recorte diz em que vista caiu nos fatos;
  recorte em outra vista nunca sai verde.
- **Duas vistas juntas.** Exigência de divergência ("fachada diverge da planta baixa"): na curadoria,
  `"comparar_com": "<título da outra vista>"` manda as duas imagens para a IA e para o dossiê. Prancha com título
  em desenho (A00007675AB001): `comparar_com` aceita um texto único da outra vista ("LOJA 102"). Quando a convenção do
  título erra a caixa (planta girada, título dentro do desenho), passar `"caixa_vista"` e/ou `"comparar_caixa"`
  `[x0, y0, x1, y1]` em pontos do PDF (tirar de `plantas/*.bbox.json` ou de um render em baixa resolução).
  Exemplo do A00020975AA002 nº 13: `"comparar_com": "PLANTA BAIXA COMERCIAL TÉRREO", "comparar_caixa": [144,690,1420,1110]`.
- **Lições da IA local.** Corrigir termo/prancha/vista/caixa de item que já rodou, ou dar veredito diferente do
  palpite dela, grava sozinho em `processos/ia-local-licoes.jsonl` (fora do Git). `palpite_local.py --pasta <p>
  licoes` resume o que mais se corrige. É o banco de casos para medir a próxima mudança de recorte ou prompt.
  O dossiê refaz sozinho quando o recorte muda.
- Estado de cada processo: `palpite_local.py --pasta <p> situacao`.

## Pré-análise da CIA anterior

- O fecho da CIA vem recuado no PDF ("O PPCI deverá ser encaminhado...", cidade e data, "Autenticação Digital") e
  virava "notificado na CIA, sem elemento com esse nome". Corrigido em `pre_analise.notificados_cia()` com teste
  (commit 380ff13). Se aparecer de novo um elemento estranho na pré-análise, olhar primeiro o fim do texto da CIA.

## Planilha "Distribuição Análise"

- Processo distribuído fora da rotina (ex.: chefia de férias distribuindo para o Átila) vai na aba ANÁLISE como
  linha nova, no formato das linhas de cima: A licenciamento, B metragem (número), C ocupação, D análise/reanálise
  (ANÁLISE, 2º, 3º…), E protocolo (marco "Encaminhamento para análise técnica"), G distribuição (marco
  "Distribuição de análise técnica"), H nome completo do analista. **F e I são fórmula** — não escrever. J e K
  ficam para a conclusão. Metragem e ocupação: as do projeto atual no SOL.
- Escrita pelo conector Google Sheets (ligado em 06/12/2026). Só com pedido do Átila; sempre reler depois.
