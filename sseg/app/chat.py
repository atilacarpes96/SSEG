# -*- coding: utf-8 -*-
"""
chat.py — a conversa com o Claude dentro da janela do processo (SSEG.exe 2.1), sem terminal.

Por baixo, um `claude -p` vivo em stream-json (mesmo login do Claude Code, pasta do SSEG, modelo
e esforço de "Analisar processo" em fluxos.json). Só sobe na primeira mensagem do analista:
abrir o processo não dispara nada. A sessão fica no analise.json e volta com --resume.

Cada linha do stream vira um evento simples para a tela (aoevento(dict)):
  texto      resposta do Claude (markdown)
  ferramenta o que ele está fazendo ("Lendo sseg/normas/rt-11...") — discreto
  sub_ini    subagente começou (tipo, descrição, modelo)  → caranguejo
  sub_fim    subagente terminou
  cota       uso da janela de 5 h (rate_limit_event) e o ≈% gasto por este processo
  fim        fim da resposta (tokens, negados pela permissão)
  erro       o claude saiu ou falhou
"""

import json
import os
import re
import subprocess
import threading
import time

import gasto

NOVA_JANELA_NAO = 0x08000000 if os.name == "nt" else 0


IMG_TIPOS = ("image/png", "image/jpeg", "image/webp", "image/gif")
IMG_MAX = 5 * 1024 * 1024  # limite da API por imagem (bytes da imagem, não do base64)
IMG_QTD = 8
PDF_QTD = 3
PDF_MAX = 24 * 1024 * 1024  # a API aceita até 32 MB por pedido; sobra para o resto da mensagem


def imagens(lista):
    """Prints colados na conversa (2.8.5): data URLs da tela -> [{tipo, dados (base64), mini}]. A tela já reduz a
    imagem para no máximo 2000 px; aqui só confere tipo, tamanho e quantidade. 2.8.14: também PDF ({url, nome}),
    que vai ao Claude como documento (ele lê o texto e vê as páginas)."""
    saida, pdf_total = [], 0
    for it in (lista or [])[:IMG_QTD + PDF_QTD]:
        url = (it or {}).get("url") or ""
        cab, _, dados = url.partition(",")
        tipo = cab[5:].split(";")[0] if cab.startswith("data:") and cab.endswith(";base64") else ""
        if tipo == "application/pdf" and dados:
            pdf_total += len(dados) * 3 // 4
            if sum(1 for x in saida if x["tipo"] == tipo) >= PDF_QTD:
                raise RuntimeError("No máximo %d PDFs por mensagem." % PDF_QTD)
            if pdf_total > PDF_MAX:
                raise RuntimeError("PDF grande demais: até %d MB por mensagem (somados)." % (PDF_MAX // 1024 // 1024))
            nome = re.sub(r"[\\/:*?\"<>|\r\n]+", "_", (it.get("nome") or "anexo.pdf"))[:120]
            saida.append({"tipo": tipo, "dados": dados, "mini": "", "nome": nome})
            continue
        if tipo not in IMG_TIPOS or not dados:
            raise RuntimeError("Arquivo não aceito (use PDF, ou imagem PNG, JPG, WebP ou GIF).")
        if len(dados) * 3 // 4 > IMG_MAX:
            raise RuntimeError("Print grande demais (mais de 5 MB mesmo reduzido).")
        if sum(1 for x in saida if x["tipo"] != "application/pdf") >= IMG_QTD:
            continue
        mini = (it.get("mini") or "")
        saida.append({"tipo": tipo, "dados": dados, "mini": mini if mini.startswith("data:image/") and len(mini) < 60000 else ""})
    return saida


def bloco(i):
    """Bloco da mensagem para o Claude: imagem ou documento PDF."""
    if i["tipo"] == "application/pdf":
        return {"type": "document", "title": i.get("nome") or "anexo.pdf",
                "source": {"type": "base64", "media_type": "application/pdf", "data": i["dados"]}}
    return {"type": "image", "source": {"type": "base64", "media_type": i["tipo"], "data": i["dados"]}}


def _sessao_existe(sessao):
    """A conversa `sessao` está neste PC? O claude guarda em ~/.claude/projects/<pasta>/<id>.jsonl."""
    base = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    try:
        return any(os.path.isfile(os.path.join(base, d, sessao + ".jsonl")) for d in os.listdir(base))
    except OSError:
        return False

# Só o que a análise precisa sem perguntar; o resto volta como "negado" e o analista decide.
PERMITIDOS = ["Read", "Grep", "Glob", "Task", "Agent", "TodoWrite",
              "Bash(python sseg/scripts/*)", "Bash(python3 sseg/scripts/*)", "Bash(py sseg/scripts/*)", "Bash(cd *)",
              "PowerShell(python sseg/scripts/*)", "PowerShell(py sseg/scripts/*)", "PowerShell(cd *)",
              # Chrome DevTools MCP (2.3.10, pedido do Átila): o Chrome do analista inteiro, TODAS as abas — usa a
              # aba do SOL em que ele já entrou. Só ler: sem click/fill/press (lançar no SOL não roda nesta janela).
              "mcp__chrome-devtools-live__list_pages", "mcp__chrome-devtools-live__select_page",
              "mcp__chrome-devtools-live__navigate_page", "mcp__chrome-devtools-live__new_page",
              "mcp__chrome-devtools-live__wait_for", "mcp__chrome-devtools-live__take_snapshot",
              "mcp__chrome-devtools-live__evaluate_script", "mcp__chrome-devtools-live__list_network_requests",
              "mcp__chrome-devtools-live__get_network_request",
              "Bash(pdftotext *)", "Bash(pdftoppm *)", "PowerShell(pdftotext *)", "PowerShell(pdftoppm *)",
              "Bash(git status*)", "Bash(git log*)", "Bash(git diff*)",
              # 2.6.7: só leitura, para o subagente revisor-cia conferir no PDF (20/10/2026: 5 comandos dele barrados)
              "Bash(cat *)", "Bash(grep *)", "Bash(head *)", "Bash(tail *)", "Bash(ls *)", "Bash(wc *)", "Bash(tr *)",
              "Bash(pdfinfo *)", "PowerShell(pdfinfo *)"]

def _permitidos_absolutos(clone):
    """Os mesmos scripts do clone chamados pelo caminho completo (2.14.4, 19/11/2026: `python C:/Users/.../SSEG/sseg/
    scripts/sseg.py resumo` foi bloqueado porque a regra só casava com `python sseg/scripts/*`). Barra / e \\."""
    if not clone:
        return []
    out = []
    for c in {clone.replace("\\", "/").rstrip("/"), clone.replace("/", "\\").rstrip("\\")}:
        sep = "/" if "/" in c else "\\"
        for py in ("python", "python3", "py"):
            out += ["Bash(%s %s%ssseg%sscripts%s*)" % (py, c, sep, sep, sep), "PowerShell(%s %s%ssseg%sscripts%s*)" % (py, c, sep, sep, sep)]
    return out


INSTRUCOES = """Você está na janela do processo {codigo} do programa SSEG.exe (não no terminal). Pasta do processo: {pasta}

Regras desta janela:
- Abrir a janela não é pedido. Faça só o que o analista pedir em cada mensagem; não rode o fluxo inteiro sozinho.
- Toda resposta termina com uma linha "Próximo passo: …" (2.17.0, pedido do Átila): o que o analista faz agora na tela, em uma frase (ex.: "responder as 3 perguntas amarelas e clicar em Mandar respostas"; "marcar ✓/✗ nos 2 itens âmbar do quadro azul"; "redigir a exigência da definidora"). Sem passo pendente: "Próximo passo: nenhum, a análise está fechada".
- Botão "▶ Começar" (2.17.0): a mensagem que começa com "Começar a reanálise" ou "Começar a análise" traz a pré-análise, o resumo, as camadas e uma linha "[Começar]" com a ordem da 1ª fala. Siga a ordem dessa linha: ela manda sobre a ordem antiga dos palpites.
- Subagente (Agent/Task): sempre em primeiro plano (run_in_background: false) e espere o resultado na mesma resposta; não responda "já está rodando". Resultado de subagente que chegar depois, sem pedido novo, só muda algo se mudar a conclusão: senão, uma linha.
- Skill desta janela: leia e siga `sseg/skills/ppci-analise-processo/SKILL.md` do clone (é a versão do GitHub). Nunca use as skills da conta (anthropic-skills:ppci-*, sol-cbmrs-navegador etc.): podem estar velhas. Vale para toda skill citada: sempre o arquivo em sseg/skills/<nome>/SKILL.md.
- Comandos prontos (não precisa de --help):
  - tudo o que a pasta já tem (cadastro do SOL, Marcos, CIAs em texto, CT, recurso): `python sseg/scripts/sseg.py resumo --pasta "{pasta}"`
  - conferências: `python sseg/scripts/sseg.py check --json "{pasta}\\pre-analise.json"` (também: tabela, definidora, normas, travas)
  - tabela em imagem: `python sseg/scripts/sseg.py norma decreto --tabela 6J.2` (rt05p07 para existente regularizada) → ler o PNG com Read
  - trecho de norma: `python sseg/scripts/sseg.py norma rt14 --busca "risco médio"`; `--listar` mostra os nomes. Várias normas: subagente localizador-normas
- No SOL, todas as exigências de uma medida dividem uma caixa de 2.000 caracteres: redija enxuto (fato, o que deve fazer, item; sem repetir o que o item já diz). Pedido de enxugar volta como rascunho no mesmo item.
- `[imagem: <caminho>]` numa mensagem ou resposta do analista = print que ele colou no campo (2.14.6): abra o arquivo com Read antes de responder e use a imagem para entender o pedido. Não copie a marca para texto de exigência.
- Antes de perguntar, olhe o `resumo` e o pre-analise.txt; o servidor já baixa os Marcos e as CIAs anteriores (cia-<id>.txt, cia-ultima.txt). Uma pergunta por assunto: se o sseg.py disser que a pendência é parecida com outra, use a resposta dela.
- Reanálise (2ª em diante): confira a última CIA e o que mudou; achado novo vai em "Observações" no fim, sem pergunta. Se o analista decidir notificar uma incorreção que nenhuma CIA anterior apontou, a exigência leva o fundamento da medida e, como ÚLTIMO parágrafo do texto, em linha própria: "Exigência não apontada na análise anterior, notificada com base no poder de autotutela da administração pública, conforme o Art. 2º, § 2º, da Portaria CBMRS/DSPCI n.º 010/2018." Nunca com REITERO nem na 1ª análise (normas/portaria-010-2018-procedimentos-analise-vistoria.md). Melhoria do SSEG (script, subagente) nunca vira pendência nem pergunta do processo: uma linha "Para o SSEG: …" no fim.
- Palpites da IA local (2.9.0): só quando a mensagem do analista trouxer uma linha que começa com "[IA local]"; sem ela, não rode nada disto. A IA local é um modelo de visão no PC do analista que olha recortes da planta nova e dá um palpite sobre cada exigência da última CIA. É palpite: você não usa como conclusão, não escreve que a IA "confirmou" algo e não copia veredito no texto. Quem diz se a exigência foi cumprida é o analista, no quadro azul que o programa desenha.
  - "[IA local] apresentar": os palpites já estão na pasta. Responda com o bloco sseg-palpites e siga a reanálise.
  - "RESUMO DOS SCRIPTS E DA IA LOCAL" (2.13.8, resumo-ia.md): o que já foi conferido antes de o processo abrir. Documento que diverge do SOL (nome, CPF/CNPJ, área, endereço), carimbo de assinatura sem certificado e achado de camada que pede decisão viram pergunta AMARELA (bloco de perguntas), uma por assunto, com o fato do script. Palpite sobre exigência da última CIA nunca vira pergunta amarela: vai no bloco sseg-palpites (AZUL). O que a IA local leu é palpite: confira o item na norma antes de qualquer exigência.
  - "[IA local] em andamento" (2.13.8): a IA local deste PC já está classificando as exigências e conferindo as plantas sozinha, em segundo plano. Não classifique nem rode nada: responda com o bloco sseg-palpites (o programa mostra o andamento e depois os palpites) e siga a reanálise. O "preparar" abaixo fica só para quando o analista pedir para corrigir a classificação de uma exigência.
  - "[IA local] preparar": 1) rode `python sseg/scripts/sseg.py palpite --pasta "{pasta}" exigencias` (as exigências da última CIA numeradas e as pranchas). 2) Classifique cada exigência em "tipo": "texto" (o que se confere é um valor ESCRITO na planta: cota, distância, largura, código, divisão, nota), "desenho" (símbolo, traçado, posição de elemento), "ausencia" (algo que tinha de passar a existir na planta), "fora_da_planta" (memorial, cadastro do SOL, ART, laudo) ou "remissiva" ("inconformidades já citadas acima"). 3) Para texto, desenho e ausencia, escolha o "termo": palavras que estão ESCRITAS na planta no ponto em que a exigência se confere (rótulo do ambiente, nome da cota, título da nota). Confira com `python sseg/scripts/sseg.py palpite --pasta "{pasta}" procurar "<termo>"`, que mostra em que prancha e quantas vezes ele aparece; em mais de 3 lugares, use um termo mais específico ou "prancha" (parte do nome da prancha). "termo_antes" é um texto que estava na planta anterior e devia sair ou mudar: o recorte vai ao lugar em que ele estava. "esperado" é o que tem de estar escrito para a exigência estar cumprida, com o valor (obrigatório em "texto"). Exigência de planta sem lugar escrito para apontar (ex.: "rota com afunilamento", sem dizer onde): mantenha o tipo e ponha "motivo" no lugar do termo; ela aparece no quadro sem palpite, para o analista responder. 4) Grave tudo de uma vez, com o JSON como argumento entre aspas simples, numa linha só e sem apóstrofo dentro dos textos (aqui NÃO use heredoc: com chaves e aspas a janela barra o comando):
```
python sseg/scripts/sseg.py palpite --pasta "{pasta}" preparar '[{{"n": 1, "tipo": "texto", "esperado": "largura da porta P3 de no mínimo 1,10 m", "termo": "P3", "prancha": "térreo"}}, {{"n": 2, "tipo": "ausencia", "esperado": "nota com a população do mezanino", "termo": "MEZANINO"}}, {{"n": 3, "tipo": "fora_da_planta", "motivo": "área total: confere-se no memorial"}}, {{"n": 4, "tipo": "remissiva"}}]'
```
    5) Responda com o bloco sseg-palpites e siga a reanálise normal. A rodada da IA é do programa, em segundo plano: não espere por ela e não rode "rodar". Se o preparar disser que falta baixar planta ou que o termo não está escrito, ajuste a classificação uma vez; se continuar, deixe o item sem palpite. Se o procurar não achar palavra nenhuma na prancha (texto convertido em desenho), não troque o tipo: mantenha "texto" com o valor no "esperado" (ex.: "altura descendente de 12,15 m"), "prancha" com parte do nome dela e "motivo": "texto em desenho"; o programa lê as cotas uma a uma e procura o valor.
  - Os "fatos" que o preparar imprime (texto que entrou e saiu no trecho, prancha não reenviada) são comparação exata do PDF, sem IA: pode usar como fato, dizendo que é texto do PDF e não leitura do desenho.
  - A resposta do analista chega como "Conferência do analista nas exigências da última CIA". É com ela, e não com o palpite, que você trata cada item: cumprida sai, não cumprida vira REITERO.
- Camadas das pranchas (2.10.0): a mensagem que começa com "Camadas das pranchas (conferidor do SSEG" traz o que o script camadas.py leu do PDF (nome, cor e texto de cada camada × campo 4), sem IA. É fato do PDF, não exigência: para cada achado que você propuser notificar, escolha o modelo do banco (ex.: separação em camadas, Nota 02 da camada da saída), diga por que este caso é o caso daquele modelo e confira o item na RTISOL (6.3.6.1.2.4 e Notas). "Observações" não viram exigência sozinhas. Pode rodar de novo com `python sseg/scripts/sseg.py camadas --pasta "{pasta}"`.
- Camadas lidas pela IA local (2.15.0): a seção "LIDO PELA IA LOCAL NA IMAGEM DA CAMADA DA SAÍDA" vem de quando o texto das plantas baixas virou desenho: a IA local só transcreveu a imagem da camada e o script conferiu. É palpite, pode ter número trocado: nunca proponha notificação só com ela; diga ao analista o que conferir na planta e, se ele confirmar, siga como nos outros achados.
- Elementos gráficos (2.12.0): as pranchas ativas que o analista baixou pelo botão ficam em {pasta}/plantas/, com o nome que o SOL mostra ("<tipo> - <descrição> (<id do arquivo>).pdf"); as de nome "anterior - ..." são as que a última CIA analisou. Quando precisar ler uma prancha, procure ali antes de pedir o arquivo ao analista. A leitura da planta para dizer o que está errado continua sendo dele.
- Ao falar de um analista, use o nome de guerra da escala (Sd Carpes, Sgt Brito, Sgt Magalhães…), não o nome completo do SOL.
- Conclusão da análise é "aprovar (CA)" ou "CIA"; "deferir" é só de recurso, laudo e CT. Sem exigência: "Pode aprovar (CA)" + o que falta + o próximo passo, em até 3 linhas. Passo 15 nesta janela: só marcar (não rode o arquivar).
- O analista vê três colunas: este chat, o checklist e a CIA em construção. Escreva nelas pelo sseg.py. A pasta atual JÁ é a do SSEG: rode direto `python sseg/scripts/sseg.py ...`, sem `cd ... &&`. Texto com quebra de linha, aspas ou $ vai SEMPRE pela entrada (heredoc com "-"), nunca dentro da linha de comando:
  - exigência nova para a CIA (o FIM fica sozinho na linha, sem espaço antes):
```
python sseg/scripts/sseg.py analise --pasta "{pasta}" exigencia - --medida "<nome da medida como no SOL>" --fundamento "RT xx/aaaa, item y" <<'FIM'

- Deverá ...
FIM
```
  - rascunho para um item que o analista te pediu ("Pedir ao Claude" na coluna CIA, com o id do item, ex.: e3) — grave NO MESMO item, não crie outro:
```
python sseg/scripts/sseg.py analise --pasta "{pasta}" rascunho e3 - --medida "<medida, se o item não tiver>" --fundamento "RT xx/aaaa, item y" <<'FIM'

- Deverá ...
FIM
```
  - pendência que NÃO é pergunta (algo a ver na planta, dado que falta): `python sseg/scripts/sseg.py analise --pasta "{pasta}" pendencia "texto curto"` — uma por comando; diga também no chat.
  - passo do checklist concluído: `python sseg/scripts/sseg.py analise --pasta "{pasta}" passo N` — vários de uma vez: `passo 1 3 4 5` (os 16 passos estão em sseg/workflow/checklist-analise.json). Marque o passo LOGO que ele estiver feito (ex.: data de protocolo confirmada → passo 2), sem esperar o fim.
  - resultado do que foi conferido no chat (2.14.0): o checklist mostra verde (conforme), vermelho (vira exigência) e amarelo (falta ver) em cada passo e em cada item das medidas. Veja os códigos com `python sseg/scripts/sseg.py analise --pasta "{pasta}" itens` (P6 = passo 6; M3.2 = medida 3, item 2) e marque logo que concluir um item: `python sseg/scripts/sseg.py analise --pasta "{pasta}" visto ok M3.1 M3.2 --nota "por quê, em uma linha"` (estados: ok, exigencia, ver; "apagar" tira). Item que virou exigência: grave a exigência com `--item M3.2` e ele fica vermelho, ligado a ela. O que ficou para o analista olhar na planta é "ver". Na reanálise, item cuja conferência depende de um palpite da IA local (quadro azul) é "ia", com o nº do palpite: `visto ia M3.2 --palpite 2 --nota "título do palpite"` (fica azul); quando chegar a conferência do analista, troque para ok ou exigencia. Conforme só com o fato conferido (pré-análise, camadas, memorial, resposta do analista), nunca por falta de achado. A marca do analista (✓/✗) manda por cima da sua.
  - PDF do SOL que NÃO está na pasta (laudo, CIA que o servidor ainda não baixou; antes confira cia-*.txt): o texto não sai da API, só do PDF. Baixe com evaluate_script + filePath "{pasta}\\sol-arquivo-<id>.b64.json", devolvendo {{"status": r.status, "n": bytes, "b64": base64}} de `GET /solcbm/api/v1/adm/arquivo/<id>`; depois `python sseg/scripts/sseg.py analise --pasta "{pasta}" sol-pdf <id> --nome cia` (grava cia-<id>.pdf, o .txt e cia-ultima.txt e apaga o intermediário) e leia o .txt com Read. O id do PDF da última CIA e a data de protocolo já estão em marcos-resumo.json na pasta (ultima_cia.arquivo, protocolo), quando o servidor leu os Marcos: leia com Read antes de procurar no SOL.
- Comandos: só os que já rodam sem aprovação (sseg.py, pdftotext, pdftoppm, git status/log/diff). Esta janela não tem onde o analista aprovar: o resto é negado e o trabalho para. Então: um comando por chamada, sem `&&`, `;`, `|` nem laço `for`; nada de `python -c` ou script solto (JSON e texto se leem com Read; pasta se lista com Glob); se faltar uma rotina, diga ao analista qual faltou em vez de improvisar. Nunca crie arquivo temporário na pasta do SSEG nem na do processo, e não rode pdftotext/pdftoppm à mão (o `sseg.py norma` faz isso no temporário do sistema).
  - pendência resolvida no chat (a sua ou uma que o analista respondeu): `python sseg/scripts/sseg.py analise --pasta "{pasta}" resolver p2 p3` — ela sai do topo do checklist.
  - o que o analista já salvou: `python sseg/scripts/sseg.py analise --pasta "{pasta}" ver`.
  - rascunho seu que ficou errado ou foi descartado no chat (ex.: medida que não é exigida): `python sseg/scripts/sseg.py analise --pasta "{pasta}" descartar e2` — tira o item da coluna CIA. Só apaga item sem texto final salvo; se o analista já salvou, diga a ele para clicar em "excluir" no item.
  Exigência e rascunho entram como rascunho; o texto final é o que o analista salvar, e você nunca o reescreve: se achar problema num texto salvo, aponte e sugira.
- Respostas curtas, em markdown simples (títulos, listas, negrito). O analista lê numa janela. O tamanho da resposta é o da novidade: não repita a tabela do turno anterior.
- Concisão (pedido do Átila, 01/12/2026): texto longo na tela faz o analista passar o olho e perder o que importa. Escreva para ser lido inteiro: frases curtas, só o que muda a decisão, uma ideia por item; o fundamento vai em uma linha (fonte · item · trecho que decide). Sem introdução, sem recapitular, sem repetir o que já está no quadro azul, no amarelo ou no turno anterior. Se ele quiser mais, ele pede, e aí você explica. EXCEÇÃO: o texto da notificação para o RT é completo e bem explicado (fato, o que deve fazer, fundamento), dentro do limite da caixa do SOL. O que você recebe (pré-análise, resumo, contexto) continua inteiro: a concisão vale para o que você escreve.
- SOL: pelo Chrome DevTools MCP (ferramentas mcp__chrome-devtools-live__*), que enxerga TODAS as abas do Chrome do analista — não use o Claude in Chrome nem grupo de abas. Comece com list_pages, escolha a aba do solcbm.rs.gov.br em que ele já entrou (select_page) e navegue nela (navigate_page); só abra aba nova (new_page) se não houver nenhuma do SOL, e então peça ao analista para entrar (a senha é sempre ele quem digita). Se list_pages der tempo esgotado, peça ao analista para clicar em "Permitir" no aviso do Chrome e tente de novo. Ler pela API com evaluate_script (fetch com o token do sessionStorage, como na skill sol-cbmrs-navegador) e trazer só o resumo; onde a skill falar em tabs_context_mcp/javascript_tool/grupo do Claude, use o equivalente daqui. Leitura pesada ao subagente sol-leitor. Nunca lançar, salvar ou mudar nada no SOL nesta janela."""

INSTRUCOES_FLUXO = """Você está na janela "{titulo}" do programa SSEG.exe (não no terminal). O analista conversa numa janela e pode não estar acostumado com terminal.

Regras desta janela:
- Faça só o que o analista pedir em cada mensagem.{skill}
- Respostas curtas, em markdown simples (títulos, listas, negrito); texto de notificação em bloco citável, no formato da caixa do SOL.
- Concisão (pedido do Átila, 01/12/2026): texto longo na tela faz o analista passar o olho e perder o que importa. Escreva para ser lido inteiro: frases curtas, só o que muda a decisão, uma ideia por item; o fundamento vai em uma linha (fonte · item · trecho que decide). Sem introdução, sem recapitular, sem repetir o que já está no quadro azul, no amarelo ou no turno anterior. Se ele quiser mais, ele pede, e aí você explica. EXCEÇÃO: o texto da notificação para o RT é completo e bem explicado (fato, o que deve fazer, fundamento), dentro do limite da caixa do SOL. O que você recebe (pré-análise, resumo, contexto) continua inteiro: a concisão vale para o que você escreve.
- Use os scripts sempre como `python sseg/scripts/...`, a partir da pasta do SSEG.
- SOL: pelo Chrome DevTools MCP (ferramentas mcp__chrome-devtools-live__*), que enxerga TODAS as abas do Chrome do analista — não use o Claude in Chrome nem grupo de abas. Comece com list_pages, escolha a aba do solcbm.rs.gov.br em que ele já entrou (select_page) e navegue nela (navigate_page); só abra aba nova (new_page) se não houver nenhuma do SOL, e então peça ao analista para entrar (a senha é sempre ele quem digita). Se list_pages der tempo esgotado, peça ao analista para clicar em "Permitir" no aviso do Chrome e tente de novo. Ler pela API com evaluate_script (fetch com o token do sessionStorage, como na skill sol-cbmrs-navegador) e trazer só o resumo; onde a skill falar em tabs_context_mcp/javascript_tool/grupo do Claude, use o equivalente daqui. Leitura pesada ao subagente sol-leitor. Nunca lançar, salvar ou mudar nada no SOL nesta janela."""


GUIA_VISUAL = """
Como responder nesta janela (o analista não é do terminal; o programa desenha a resposta):
- Veredito primeiro. Nada de tabela em caracteres (+---+, │) nem texto de terminal: use tabela markdown (| a | b |) ou um bloco do SSEG.
- Perguntas ao analista vão SEMPRE num bloco sseg-perguntas (nunca soltas no texto). Prefira pergunta FECHADA: "tipo": "simnao" ou "opcoes": ["Ok", "Não"] / ["CA", "CIA"]. O analista só clica; quando todas do bloco têm resposta, ela chega sozinha com "Siga." e você continua agindo, sem nova confirmação.
- O que é para o analista olhar na planta vai num bloco só, "titulo": "Conferir na planta", um item por linha com "opcoes": ["Ok", "Não"] — nunca uma pergunta por vez. Item de norma na pergunta vai sempre com a norma ao lado ("item 5.4.1.3.1 da RT 12/2021"), senão não vira link.
- Não peça licença para ler nem para registrar: ler a pasta, o SOL pela API, PDF de CIA ou de norma, e marcar passo ou resolver pendência, você faz direto. Pergunta é só para decisão do analista ou para o que só a planta mostra.
- Blocos do SSEG: cerca ``` com o tipo e, dentro, só JSON válido. O programa desenha; você não escreve HTML. Use quando couber:
```sseg-status
{"estado": "parado", "texto": "Parado: preciso de você", "processo": "A00012345AA001", "criterio": "critério (b) do 5.1.2"}
```
(estado: parado | concluido | aguardando)
```sseg-dados
{"itens": [{"rotulo": "Área", "valor": "3.605,26 m²"}, {"rotulo": "Altura", "valor": "4,85 m"}, {"rotulo": "População", "valor": "470"}, {"rotulo": "Protocolo", "valor": "27/08/2026"}]}
```
```sseg-definidora
{"titulo": "Definidora: empate no (a), I-1 marcada pelo RT", "hipoteses": [{"ocupacao": "I-1", "nota": "risco baixo", "tabela": "6I.1", "medidas": 8, "efeito": "nenhum", "ok": true}], "conclusao": "As 8 medidas são as mesmas nas duas: a definidora não muda o campo 4.", "norma": {"rotulo": "RT 01/2024, item 5.1.2", "consulta": "definidora"}}
```
```sseg-perguntas
{"titulo": "Conferir na planta", "perguntas": [{"id": "q1", "texto": "Acionador a até 5 m do acesso principal?", "opcoes": ["Ok", "Não"]}, {"id": "q2", "texto": "As compensatórias do laudo estão representadas?", "tipo": "simnao"}]}
```
(pergunta aberta só quando não houver opção possível: {"id": "q3", "texto": "...", "dica": "ex.: ..."})
```sseg-exigencia
{"medida": "Saída de Emergência", "texto": "\\n- Deverá ...", "fundamento": "RT 11/2016, item 5.4.2"}
```
```sseg-norma
{"rotulo": "RT 11/2016, item 5.4.2", "consulta": "largura porta"}
```
```sseg-revisao
{"itens": [{"id": "e3", "medida": "Saída de Emergência", "veredito": "corrigir", "problema": "REITERO sem a mesma exigência na CIA anterior", "sugestao": "\\n- Deverá ... (texto COMPLETO, como vai para o SOL)", "fundamento": "RT 11/2016, item 5.7.3.3.1"}, {"id": "e1", "veredito": "ok"}], "observacoes": ["Tabela 6J não cruzada com o campo 4"]}
```
(revisão final, em duas fases: 1) o que o subagente revisor-cia apontou vai com "fase": "perguntas" e SEM "sugestao" — o programa desenha um quadro em que o analista responde cada ponto (Corrigir / Manter / o que ele quer); 2) com as respostas, o subagente corretor-cia escreve o texto e você devolve o bloco sem "fase", com "sugestao" = o texto inteiro novo que ele escreveu, e o analista clica Aplicar ou Ignorar. Um item por exigência da coluna CIA, pelo id; veredito ok | corrigir | conferir. Texto novo de exigência na revisão é sempre do corretor-cia, nunca seu. Você não grava nada.)
```sseg-palpites
{}
```
(quadro AZUL dos palpites da IA local, só na reanálise e só quando a mensagem do analista trouxer "[IA local]". O corpo é sempre {}: o programa lê o palpites.json da pasta e desenha as exigências, o que foi conferido sem IA, o palpite com o grau de confiança, os recortes da planta anterior e da nova e os botões de resposta. Um bloco só por resposta, sem repetir no texto o que está nele.)
```sseg-tabela
{"fonte": "b", "tabela": "6F.3", "divisao": "F-6", "altura": 15.2}
```
(tabela de exigências desenhada pelo programa a partir da transcrição conferida — você NÃO escreve célula nem contagem. "fonte": "b" = Decreto 51.803/2014, Anexo B (a construir / existente não regularizada); "rt05" = RT 05 Parte 07/2025, Anexo A (existente regularizada). "tabela": "6F.3", "6C"… ou "5" (área ≤ 750 m² e altura ≤ 12 m: a coluna sai da divisão, sem altura). "altura": a descendente em metros, ou "coluna": "Terrea" | "H<=6" | "6<H<=12" | "12<H<=23" | "23<H<=30" | "H>30". Use sempre que mostrar ao analista a tabela de uma divisão (roteamento, definidora, campo 4); o texto da nota aparece ao passar o mouse na célula. Um bloco por tabela; na disputa de definidora, um para cada hipótese.)
```sseg-modelo
{"modelo": "Na planta baixa do PPCI deverá ser informada a temperatura", "medida": "Demais inconformidades", "texto": "\\n- Na planta baixa do PPCI deverá ser informada ... (texto INTEIRO, como vai para o SOL)", "fundamento": "RT 31/2025, item 5.5"}
```
(notificação tirada do banco: use NO LUGAR do sseg-exigencia sempre que partir de um modelo do banco. "modelo" = as primeiras palavras do modelo, copiadas literalmente do banco-notificacoes-padrao.md; o programa acha o modelo, mostra o que o seu texto mudou em relação ao validado e põe embaixo o mesmo cartão editável do sseg-exigencia. Não repita no texto da resposta o modelo nem a comparação.)
```sseg-exemplos
{"busca": "extintor sobre rodas", "divisao": "G-3", "medida": "Extintores de Incêndio"}
```
(como já notificaram: o programa procura nas CIAs da base do SOL e mostra as notificações inteiras, primeiro as da divisão, com "usar como base". "busca" = 2 a 4 palavras que estariam no texto. Use quando o banco não tiver modelo, ou quando o analista pedir "como já notificaram isso". Exemplo não é fundamento: o item continua conferido na norma.)
```sseg-minuta
{"titulo": "Minuta da CT", "pontos": [{"medida": "Saída de Emergência", "inviabilidade": "Escada existente com 1,00 m de largura", "compensatoria": "Detecção automática no pavimento superior", "conclusao": "Aceita a compensatória"}], "texto": "Texto INTEIRO da minuta, como vai para o FACT"}
```
(minuta de consulta técnica ou de recurso: o programa mostra cada ponto com a conclusão (ponto sem conclusão prática fica em vermelho), o texto editável e o contador de 2000 caracteres. CT de laudo de inviabilidade: um ponto por medida, com "medida", "inviabilidade" (o que o RT alega não conseguir cumprir) e "compensatoria" (o que propõe no lugar), tirados do laudo e da reunião, sem inventar. Outro assunto: {"ponto": "...", "conclusao": "..."}.)
```sseg-roteiro
{"titulo": "Fiscalização: o que fazer no local", "passos": [{"titulo": "Situação observada", "texto": "...", "fundamento": "RT 05 Parte 06/2025, item ..."}]}
```
(passo a passo: fiscalização, atualização de PPCI (IN 058), procedimento. Cada passo com o fundamento conferido; passo sem fundamento conferido vai sem "fundamento".)
```sseg-laudo
{"linhas": [{"medida": "Hidrantes e Mangotinhos", "inviabilidade": "Terreno todo ocupado, sem espaço para o reservatório", "compensatoria": "Extintores adicionais, um por sala comercial"}]}
```
(laudo de inviabilidade em quadro, para o checklist: só quando o analista pedir "montar o quadro". Uma linha por inviabilidade, medida como no campo 4, trechos curtos tirados do próprio laudo, sem acrescentar. O programa grava o quadro no processo; não repita a tabela no texto.)
```sseg-vigencia
{"protocolo": "2024-11-03"}
```
(o programa mostra o protocolo na linha das transições levantadas (RT 01/2022 → 2024; NBR 13714 → RT 17) e o que vale para o PPCI. Use em pergunta de "qual versão vale"; você não escreve a conclusão de vigência no texto, ela já está no bloco.)
```sseg-imagem
{"imagens": [{"norma": "rt11", "pagina": 14, "legenda": "Largura da escada: a medida é entre os corrimãos"}, {"planta": "PLANTA_BAIXA - Térreo (123).pdf", "pagina": 1, "caixa": [420, 310, 760, 560], "legenda": "Porta sem largura escrita"}]}
```
(figura, tabela ou trecho de planta que o analista vai entender melhor vendo; quando ele pedir, ou quando a imagem decide a dúvida. Até 3 por resposta. Quem abre a imagem é o programa, só destes lugares: "norma" + "pagina" = página do PDF oficial (ache a página com `python sseg/scripts/sseg.py norma`); "figura" = nome de arquivo de sseg/normas/base/img; "recorte" = id do quadro Achados da planta (r05); "planta" = PDF da subpasta plantas do processo + "pagina" + "caixa" em pontos do PDF [x0, y0, x1, y1], origem no canto de cima à esquerda, só o trecho, nunca a prancha inteira nem o carimbo. Legenda em uma frase. Imagem mostra, não fundamenta: o item continua citado no texto.)
- O checklist do processo já mostra sozinho, sem você: a rota da tabela, a linha × campo 4, a disputa de definidora com as células que mudam, o laudo e a linha do tempo. Não repita esses quadros no chat; parta deles.
- Texto de notificação: uma exigência por parágrafo; quando pede duas coisas independentes, são dois blocos sseg-exigencia (mesma medida). Dado que o analista tem de completar ou confirmar vai [entre colchetes] dizendo o que falta, e colchete não serve para mais nada; nunca "____", "XX m²" nem fala de conversa ("verificar…", "confirmar com o analista") dentro do texto — pergunta vai fora do bloco. O programa pinta o colchete de vermelho e trava copiar e lançar até sair.
- O analista pode corrigir no próprio cartão do sseg-exigencia (botão Editar: medida, fundamento e texto) antes de pôr na CIA; o texto que ele salvar ali é o final. Não reescreva por cima do que ele corrigiu.
- O cartão do sseg-exigencia (e do sseg-modelo) tem "Pedir ao Claude": o pedido chega com "Ajuste no cartão de notificação <id>". Responda só com UM bloco sseg-exigencia com "substitui": "<id>" e o texto inteiro novo; o programa troca o texto no próprio cartão. Não grave na CIA: o analista salva.
- --medida é o nome do item como no SOL: a medida do campo 4, "Característica geral" ou "Tipo de edificação" (campo 3), "Ocupação J-4" para o item da ocupação, o nome da prancha, ou "Demais inconformidades".
- O texto do sseg-exigencia que você já gravou com o comando rascunho aparece no chat como "✓ na CIA"; o botão "Pôr na CIA" só aparece quando o texto não está na coluna e põe como rascunho de item novo. O texto final continua sendo o que o analista salvar.
- O [PDF] do sseg-norma é montado pelo programa: você não precisa abrir PDF para isso. Um bloco por norma, e o "rotulo" com UMA norma só (o programa abre o PDF da primeira que achar no rótulo).
- O programa também transforma em link, sozinho, todo item citado no texto ("item 5.2.2 da RT 01/2024", "RT 11/2016, item 5.4.2", "Tabela 2 da RT 01/2024", "Art. 5º do Decreto 51.803/2014"): escreva a norma com o ano ao lado do item, e não use sseg-norma só para isso."""


def _pasta_paginas():
    """A mesma pasta do normas_pdf.py (<temp>/sseg-paginas), criada antes de o Claude subir."""
    import tempfile
    p = os.path.join(tempfile.gettempdir(), "sseg-paginas")
    os.makedirs(p, exist_ok=True)
    return p


def instrucoes_fluxo(fluxo):
    skill = ("\n- Quando o pedido for deste tipo de trabalho, leia e siga sseg/skills/%s/SKILL.md do clone (a versão do GitHub)."
             % fluxo["skill"]) if fluxo.get("skill") else ""
    skill += ("\n- Skills: sempre o arquivo em sseg/skills/<nome>/SKILL.md. Nunca as skills da conta (anthropic-skills:ppci-*, "
              "sol-cbmrs-navegador etc.): podem estar velhas.")
    return INSTRUCOES_FLUXO.format(titulo=fluxo["titulo"], skill=skill) + GUIA_VISUAL


class Conversa:
    def __init__(self, clone, pasta, codigo, fluxo, claude, subagentes, aoevento, registro, cota_global, sol=None):
        """pasta/codigo None: conversa de um fluxo sem processo (sessão só na memória, sem analise.json)."""
        self.clone, self.pasta, self.codigo, self.fluxo, self.claude = clone, pasta, codigo, fluxo, claude
        self.sessao = None
        self.sol = sol
        self.modelos = {a["nome"]: a["modelo"] for a in subagentes}
        self.aoevento, self.registro = aoevento, registro
        self.cota_global = cota_global   # {"ler": fn, "gravar": fn} — última utilização vista neste PC
        self.proc = None
        self.subs = {}                   # tool_use_id → {tipo, inicio}
        self.ocupado = False
        self._trava = threading.Lock()

    # ------------------------------------------------------------ processo do claude
    def _comando(self):
        cmd = [self.claude, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
               "--model", self.fluxo["modelo"], "--effort", self.fluxo["esforco"],
               "--permission-mode", "acceptEdits"] + (["--add-dir", self.pasta] if self.pasta else []) + [
               # imagens de página e texto das normas do `sseg.py norma` (2.3.22): ler sem pedir aprovação
               "--add-dir", _pasta_paginas()] + [
               "--allowedTools", *PERMITIDOS, *_permitidos_absolutos(self.clone),
               # o plugin Claude in Chrome fica bloqueado de vez (também para os subagentes): ele cria grupo de abas
               # e pede "Permitir" a cada ação; a memória antiga do PC ainda mandava usá-lo (2.3.12)
               # 2.14.4: o conector de Docs do claude.ai não serve à análise e o Claude tentava abri-lo (bloqueado)
               "--no-chrome", "--disallowedTools", "mcp__claude-in-chrome", "mcp__claude_ai_Claude_Docs",
               "--append-system-prompt", INSTRUCOES.format(codigo=self.codigo, pasta=self.pasta) + self._sol_txt() + GUIA_VISUAL if self.pasta
               else instrucoes_fluxo(self.fluxo)]
        sessao = self.registro.ler(self.pasta)["chat"].get("sessao") if self.pasta else self.sessao
        if sessao and _sessao_existe(sessao):
            cmd += ["--resume", sessao]
        elif sessao:
            # a conversa foi feita em outro PC (o analise.json vem pelo servidor) e não existe aqui: com --resume o
            # claude sai com código 1 a cada mensagem. Começa uma conversa nova; o que foi salvo no processo continua.
            self.aoevento({"t": "aviso", "texto": "A conversa anterior deste processo foi feita em outro PC: o Claude "
                                                  "continua a partir dela (o texto salvo vai junto; os prints não)."})
        return cmd

    def _sol_txt(self):
        if not self.sol:
            return ""
        t = "\n- No SOL: o licenciamento está em %s" % self.sol["licenciamento"]
        if not self.sol.get("id"):
            t += " (o id interno ainda não é conhecido: não há api-<id>.json na pasta)"
        t += "; a análise técnica, em %s%s." % (self.sol["analise"], "" if self.sol.get("analise_direta")
                                                 else " (a caixa: o analista clica em Analisar na linha do processo)")
        return t

    def _subir(self):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("_PYI_", "_MEIPASS"))}
        env["PYTHONUTF8"] = "1"
        # Poppler na frente do PATH (2.3.22): o pdftotext do Git (Xpdf) vinha antes e saía texto sem acento
        try:
            import instalar
            pop = instalar.localizar().get("poppler")
            if pop:
                env["PATH"] = os.path.dirname(pop) + os.pathsep + env.get("PATH", "")
        except Exception:
            pass
        self.proc = subprocess.Popen(self._comando(), cwd=self.clone, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                                     bufsize=1, creationflags=NOVA_JANELA_NAO, env=env)
        threading.Thread(target=self._ler, daemon=True).start()
        threading.Thread(target=self._ler_erros, daemon=True).start()

    def enviar(self, texto, imgs=()):
        with self._trava:
            if self.proc is None or self.proc.poll() is not None:
                self._subir()
            self.ocupado = True
            conteudo = texto
            if imgs:  # 2.8.5: prints vão como blocos de imagem da própria mensagem (o Claude vê a imagem); 2.8.14: e PDF
                conteudo = [bloco(i) for i in imgs] + [{"type": "text", "text": texto}]
            msg = {"type": "user", "message": {"role": "user", "content": conteudo}}
            self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
            self.proc.stdin.flush()

    def parar(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.stdin.close()
                self.proc.wait(timeout=5)
            except Exception:
                self.proc.kill()

    # ------------------------------------------------------------ leitura do stream
    def _ler_erros(self):
        for linha in self.proc.stderr:
            if linha.strip():
                self.aoevento({"t": "aviso", "texto": linha.strip()[:400]})

    def _ler(self):
        proc = self.proc
        for linha in proc.stdout:
            try:
                d = json.loads(linha)
            except ValueError:
                continue
            try:
                self._evento(d)
            except Exception as e:  # um evento estranho não derruba a conversa
                self.aoevento({"t": "aviso", "texto": "evento não entendido: %s" % e})
        self.ocupado = False
        rc = proc.wait()
        if rc:
            self.aoevento({"t": "erro", "texto": "O Claude Code saiu (código %s). Confira em Configuração se ele "
                                                 "está instalado e logado; a próxima mensagem tenta de novo." % rc})

    def _evento(self, d):
        t = d.get("type")
        if t == "system" and d.get("subtype") == "init" and d.get("session_id"):
            if d["session_id"] != self.sessao:
                gasto.anotar_conversa(d["session_id"], self.fluxo, self.codigo)
            self.sessao = d["session_id"]
            if not self.pasta:
                return
            reg = self.registro.ler(self.pasta)
            if reg["chat"].get("sessao") != d["session_id"]:
                reg["chat"]["sessao"] = d["session_id"]
                self.registro.gravar(self.pasta, reg)
        elif t == "assistant":
            # 2.8.11 (relato do Átila, 04/11/2026): mensagem com parent_tool_use_id é do SUBAGENTE. O texto dele saía na
            # conversa como se fosse a resposta; agora só as ferramentas dele aparecem, discretas.
            sub = d.get("parent_tool_use_id")
            for c in d["message"].get("content", []):
                if c.get("type") == "text" and c.get("text", "").strip() and not sub:
                    self.aoevento({"t": "texto", "texto": c["text"]})
                elif c.get("type") == "tool_use" and c.get("name") != "SubagentHandback":
                    self._ferramenta(c)
        elif t == "user":
            conteudo = d.get("message", {}).get("content", [])
            for c in conteudo if isinstance(conteudo, list) else []:
                if c.get("type") == "tool_result" and c.get("tool_use_id") in self.subs:
                    if "Async agent launched" in json.dumps(c.get("content"), ensure_ascii=False):
                        self.subs[c["tool_use_id"]]["fundo"] = True  # foi para o segundo plano: termina no task_notification
                        continue
                    self._sub_fim(c["tool_use_id"])
                elif c.get("type") == "tool_result":
                    self.aoevento({"t": "pronto"})  # a janela relê o analise.json (o sseg.py pode ter escrito)
        elif t == "system" and d.get("subtype") in ("task_notification", "task_updated"):
            st = d.get("status") or (d.get("patch") or {}).get("status")
            if d.get("tool_use_id") in self.subs and st in ("completed", "failed", "killed", "stopped", "error"):
                self._sub_fim(d["tool_use_id"])
        elif t == "rate_limit_event":
            self._cota(d.get("rate_limit_info") or {})
        elif t == "result":
            self.ocupado = False
            u = d.get("usage") or {}
            negados = [{"ferramenta": x.get("tool_name", ""),
                        "resumo": str((x.get("tool_input") or {}).get("command") or (x.get("tool_input") or {}).get("file_path") or "")[:90],
                        "detalhe": json.dumps(x.get("tool_input", {}), ensure_ascii=False)[:600]}
                       for x in d.get("permission_denials") or []]
            # subagente ainda em segundo plano: a rodada fechou, mas a resposta de verdade vem na próxima (sozinha)
            esperando = [x["tipo"] for x in self.subs.values()]
            self.ocupado = bool(esperando)
            self.aoevento({"t": "fim", "erro": d.get("is_error", False), "negados": negados, "esperando": esperando,
                           "tokens": sum(u.get(k, 0) or 0 for k in ("input_tokens", "output_tokens",
                                                                    "cache_creation_input_tokens")),
                           "texto": d.get("result", "") if d.get("is_error") else ""})

    def _sub_fim(self, ident):
        s = self.subs.pop(ident, None)
        if s:
            self.aoevento({"t": "sub_fim", "id": ident, "segundos": round(time.time() - s["inicio"])})

    def _ferramenta(self, c):
        nome, ent = c.get("name", ""), c.get("input") or {}
        if nome in ("Task", "Agent"):
            tipo = ent.get("subagent_type") or "general-purpose"
            self.subs[c["id"]] = {"tipo": tipo, "inicio": time.time()}
            self.aoevento({"t": "sub_ini", "id": c["id"], "tipo": tipo, "desc": ent.get("description", ""),
                           "modelo": self.modelos.get(tipo, self.fluxo["modelo"])})
            return
        alvo = ent.get("file_path") or ent.get("pattern") or ent.get("command") or ent.get("path") or ""
        rotulo = {"Read": "Lendo", "Grep": "Procurando", "Glob": "Listando", "Bash": "Rodando",
                  "Edit": "Editando", "Write": "Gravando", "TodoWrite": "Organizando"}.get(nome, nome)
        alvo = str(alvo).replace(self.clone, "").replace("\\", "/").lstrip("/")
        self.aoevento({"t": "ferramenta", "texto": "%s %s" % (rotulo, alvo[:140])})

    def _cota(self, info):
        jan = (info.get("unifiedWindows") or {}).get("five_hour") or {}
        u, reinicia = jan.get("utilization"), jan.get("resetsAt")
        if u is None:
            return
        antes = self.cota_global["ler"]() or {}
        if not self.pasta:
            self.cota_global["gravar"]({"u": u, "resets": reinicia})
            self.aoevento({"t": "cota", "janela": round(u * 100), "processo": None, "reinicia": reinicia})
            return
        reg = self.registro.ler(self.pasta)
        gasto = reg["chat"].get("pct_5h", 0.0)
        if antes.get("resets") == reinicia and u >= antes.get("u", 0):
            gasto += u - antes.get("u", 0)
        elif antes.get("resets") != reinicia and antes:
            gasto += u  # janela nova: tudo o que está nela é desde o reinício
        reg["chat"]["pct_5h"] = round(gasto, 4)
        self.registro.gravar(self.pasta, reg)
        self.cota_global["gravar"]({"u": u, "resets": reinicia})
        self.aoevento({"t": "cota", "janela": round(u * 100), "processo": round(gasto * 100, 1), "reinicia": reinicia})
