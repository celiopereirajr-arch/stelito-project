# Regras de diagnóstico e priorização: condição + criticidade (+ risco de falha).
from indice import ler, indice, classe

ACOES = ["monitorar", "inspecionar", "programar manutenção", "priorizar atendimento"]

# ação base: (classe, criticidade) -> posição na lista ACOES
BASE = {
    ("normal", "baixa"): 0, ("normal", "media"): 0, ("normal", "alta"): 0,
    ("atencao", "baixa"): 1, ("atencao", "media"): 2, ("atencao", "alta"): 2,
    ("critica", "baixa"): 2, ("critica", "media"): 3, ("critica", "alta"): 3,
}
PESO_CRIT = {"alta": 0, "media": 1, "baixa": 2}   # menor = mais importante

def recomendar(eq, indice_valor, risco_alto=False):
    nivel = BASE[(classe(indice_valor), eq["criticidade"])]
    if risco_alto:
        nivel = min(nivel + 1, 3)
    avaliar_troca = eq["idade"] >= 0.9 * eq["vida_util"]
    return nivel, avaliar_troca

if __name__ == "__main__":
    regs = ler("dados/equipamentos.csv")
    # risco de falha: só o PMV-02 tem série simulada (ver tendencia.py)
    risco = {"PMV-02": True}
    linhas = []
    for r in regs:
        n, total = indice(r)
        nivel, troca = recomendar(r, total, risco.get(r["id"], False))
        linhas.append((-nivel, PESO_CRIT[r["criticidade"]], total, r["id"], r["criticidade"], classe(total), nivel, troca))
    linhas.sort()
    for pos, l in enumerate(linhas, 1):
        print("%2d. %-8s %-6s %-8s %5.1f -> %s%s" % (pos, l[3], l[4], l[5], l[2], ACOES[l[6]],
              " (avaliar substituição)" if l[7] else ""))
