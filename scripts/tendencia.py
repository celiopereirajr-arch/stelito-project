# Regressão linear simples: índice de saúde (y) em função da semana (x).
# O modelo é ajustado com as primeiras semanas (treino) e testado nas
# semanas seguintes (validação), que não foram usadas para ajustar a reta.

def ajustar(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sxy / sxx          # inclinação: quanto o índice muda por semana
    a = my - b * mx        # valor da reta em x = 0
    return a, b

def prever(a, b, x):
    return a + b * x

def analisar(nome, semanas, indices, n_treino):
    xt, yt = semanas[:n_treino], indices[:n_treino]
    xv, yv = semanas[n_treino:], indices[n_treino:]
    a, b = ajustar(xt, yt)
    print(nome)
    print("  reta (treino): indice = %.2f + (%.2f) x semana" % (a, b))
    soma = 0
    for x, y in zip(xv, yv):
        p = prever(a, b, x)
        soma += abs(p - y)
        print("  semana %d: previsto %.1f, real %.1f, erro %.1f" % (x, p, y, abs(p - y)))
    print("  erro absoluto médio na validação: %.1f" % (soma / len(xv)))
    return a, b

if __name__ == "__main__":
    # Caso 1: degradação gradual (PMV-02, valores simulados)
    sem = list(range(1, 11))
    pmv02 = [78.0, 74.5, 71.0, 66.5, 63.0, 58.0, 55.0, 52.5, 49.5, 48.5]
    a, b = analisar("PMV-02 (degradação gradual)", sem, pmv02, 7)
    # semana em que a reta cruza 40 (limite da classe crítica)
    s40 = (40 - a) / b
    print("  a reta cruza 40 na semana %.1f" % s40)
    # com todos os 10 pontos
    a2, b2 = ajustar(sem, pmv02)
    print("  reta com os 10 pontos: indice = %.2f + (%.2f) x semana; cruza 40 na semana %.1f" % (a2, b2, (40 - a2) / b2))
    print()
    # Caso 2: falha súbita (valores simulados)
    sem2 = list(range(1, 9))
    sub = [86.0, 85.0, 87.0, 85.0, 86.0, 85.0, 85.0, 17.0]
    analisar("Equipamento com falha súbita", sem2, sub, 6)
