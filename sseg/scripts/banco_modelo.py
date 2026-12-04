"""banco_modelo.py — bloco sseg-modelo do SSEG.exe (2.20.0): o texto validado do banco ao lado do que vai para a CIA.

O banco (normas/banco-notificacoes-padrao.md) não marca lacunas: o modelo é texto corrido. Então o programa não
preenche nada. O Claude diz qual modelo usou (o começo dele) e o texto final; aqui se acha o modelo no banco e se
compara palavra a palavra, para o analista ver exatamente o que mudou em relação ao texto validado pela chefia.

Uso: python3 banco_modelo.py "<começo do modelo>" ["<texto final>"]
"""
import json
import re
import sys
import unicodedata

from conferir_banco_local import ler_banco

# anotação de conferência que o banco põe depois do modelo: " ✅ *Item 5.5 conferido literalmente.*", " ⚠️ *...*"
RX_ANOT = re.compile(r"\s*(?:✅|⚠️|⚠).*$", re.S)  # do selo ao fim: a anotação pode ter **negrito** ou vir sem asteriscos


# Sem difflib: o SSEG.exe (PyInstaller) só leva os módulos da biblioteca padrão que o programa importa, e nenhum outro
# importa difflib; aqui ele faltava e o bloco caía com ImportError no PC (04/12/2026). Comparação própria, por LCS.
def _lcs_ops(a, b):
    """Opcodes no formato do difflib (equal/insert/delete) pela maior subsequência comum."""
    n, m = len(a), len(b)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if a[i] == b[j] else max(L[i + 1][j], L[i][j + 1])
    ops, i, j = [], 0, 0

    def add(op, i1, i2, j1, j2):
        if ops and ops[-1][0] == op:
            ops[-1] = (op, ops[-1][1], i2, ops[-1][3], j2)
        else:
            ops.append((op, i1, i2, j1, j2))
    while i < n or j < m:
        if i < n and j < m and a[i] == b[j]:
            add("equal", i, i + 1, j, j + 1)
            i += 1
            j += 1
        elif j < m and (i == n or L[i][j + 1] >= L[i + 1][j]):
            add("insert", i, i, j, j + 1)
            j += 1
        else:
            add("delete", i, i + 1, j, j)
            i += 1
    return ops


def _razao(a, b):
    """Semelhança 0..1 (2·LCS / tamanho somado), como o ratio() do difflib."""
    if not a and not b:
        return 1.0
    eq = sum(i2 - i1 for op, i1, i2, _j1, _j2 in _lcs_ops(a, b) if op == "equal")
    return 2.0 * eq / (len(a) + len(b))


def _n(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^\w]+", " ", s).strip()


def limpo(texto):
    t = texto
    while True:
        u = RX_ANOT.sub("", t)
        if u == t:
            return t.strip()
        t = u


def achar(trecho):
    """O modelo do banco que começa com (ou contém) o trecho. Devolve None se não há um claro."""
    alvo = _n(trecho)
    if len(alvo) < 15:
        return None
    melhor, nota = None, 0.0
    for secao, texto, ressalva in ler_banco():
        m = limpo(texto)
        nm = _n(m)
        if nm.startswith(alvo) or alvo in nm:
            s = 1.0 + len(alvo) / max(len(nm), 1)
        else:
            s = _razao(alvo, nm[:len(alvo) + 40])
        if s > nota:
            anot = texto.strip()[len(m):].strip()
            if not ressalva and anot.startswith("⚠"):  # o aviso de fonte do banco ("⚠️ IT de outro estado...") vira ressalva
                ressalva = anot.lstrip("⚠️ ").replace("*", "").strip()
            melhor, nota = {"secao": secao, "modelo": m, "ressalva": ressalva}, s
    if not melhor or nota < 0.8:
        return None
    melhor["exato"] = nota >= 1.0
    return melhor


def diferencas(modelo, texto):
    """[[op, trecho]] com op "=" (igual ao banco), "+" (acrescentado) ou "-" (tirado do banco), por palavra."""
    # palavra e pontuação separadas: "frigoríficas." → "frigoríficas" + "." (senão a palavra inteira aparece trocada)
    a, b = re.findall(r"\w+\s*|[^\w\s]+\s*", modelo or ""), re.findall(r"\w+\s*|[^\w\s]+\s*", texto or "")
    out = []
    for op, i1, i2, j1, j2 in _lcs_ops([x.strip() for x in a], [x.strip() for x in b]):
        if op == "equal":
            out.append(["=", "".join(b[j1:j2])])
            continue
        if i2 > i1:
            out.append(["-", "".join(a[i1:i2])])
        if j2 > j1:
            out.append(["+", "".join(b[j1:j2])])
    return out


def modelo(trecho, texto=None):
    m = achar(trecho)
    if not m:
        return {"erro": "não achei no banco um modelo que comece com esse trecho"}
    if texto:
        texto = re.sub(r"^\s*-\s+", "", texto)  # o "\n- " do formato da caixa do SOL não é diferença do modelo
        m["diff"] = diferencas(m["modelo"], texto)
        m["mudou"] = sum(len(t.split()) for op, t in m["diff"] if op != "=")
    return m


if __name__ == "__main__":
    print(json.dumps(modelo(*sys.argv[1:3]), ensure_ascii=False, indent=1))
