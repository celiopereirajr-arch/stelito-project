# Calcula o índice de saúde (0 a 100) dos equipamentos simulados.
# Formato do CSV: separador ";", datas no formato AAAA-MM-DD.
# A idade e os dias desde a última manutenção são calculados a partir das datas.
from datetime import date

DATA_REFERENCIA = date(2026, 11, 30)

PESOS = {"alarmes": 0.35, "estado": 0.30, "manutencao": 0.20, "idade": 0.15}
ESTADO = {"operando": 100, "degradado": 50, "falha": 0}

def nota_alarmes(qtd):
    # cada alarme nos últimos 30 dias tira 8 pontos; com 13 ou mais zera
    return max(0, 100 - 8 * qtd)

def nota_idade(anos, vida_util):
    return max(0, 100 * (1 - anos / vida_util))

def nota_manutencao(dias, intervalo):
    atraso = max(0, dias - intervalo)
    return max(0, 100 * (1 - atraso / intervalo))

def indice(eq):
    n = {
        "alarmes": nota_alarmes(eq["alarmes"]),
        "estado": ESTADO[eq["estado"]],
        "manutencao": nota_manutencao(eq["dias_manut"], eq["intervalo"]),
        "idade": nota_idade(eq["idade"], eq["vida_util"]),
    }
    total = sum(PESOS[k] * n[k] for k in PESOS)
    return n, total

def classe(valor):
    if valor >= 70: return "normal"
    if valor >= 40: return "atencao"
    return "critica"

def ler(caminho):
    arq = open(caminho, encoding="utf-8")
    linhas = [l.strip().split(";") for l in arq if l.strip()]
    arq.close()
    cab = linhas[0]
    regs = []
    for l in linhas[1:]:
        r = dict(zip(cab, l))
        r["alarmes"] = int(r["alarmes_30d"])
        r["intervalo"] = int(r["intervalo"])
        r["vida_util"] = float(r["vida_util"])
        implantacao = date.fromisoformat(r["data_implantacao"])
        ultima = date.fromisoformat(r["data_ultima_manutencao"])
        r["idade"] = (DATA_REFERENCIA - implantacao).days / 365.25
        r["dias_manut"] = (DATA_REFERENCIA - ultima).days
        regs.append(r)
    return regs

if __name__ == "__main__":
    regs = ler("dados/equipamentos.csv")
    print("id      tipo    alm est  man idade | indice classe   crit")
    for r in regs:
        n, t = indice(r)
        print("%-7s %-7s %3d %3.0f %4.0f %4.0f | %5.1f %-8s %s" % (
            r["id"], r["tipo"], n["alarmes"], n["estado"], n["manutencao"], n["idade"],
            t, classe(t), r["criticidade"]))
