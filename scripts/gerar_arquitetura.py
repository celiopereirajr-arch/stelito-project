import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(10, 15))
ax.set_xlim(0, 100)
ax.set_ylim(-14, 140)
ax.axis("off")

COR_TXT = "#1B2A3A"
COR_LINHA = "#34495E"

camadas = [
    ("1. Fontes de dados", "Cadastro dos equipamentos, alarmes e manutenções\n(dados simulados)", "#E8EEF4", 15),
    ("2. Aquisição", "Leitura dos arquivos e validação:\ncampos obrigatórios e valores válidos", "#DCE6F0", 15),
    ("3. Organização", "Registros em dicionários, lista de equipamentos e histórico\nConsultas (busca, filtro, ordenação) e atualizações", "#CFDDEC", 15),
    ("4. Processamento", "Índice de saúde (0 a 100) e classe: normal, atenção ou crítica\nTendência do índice (regressão linear simples)", "#C2D4E8", 15),
    ("5. Decisão", "Condição + criticidade + risco de falha\n= recomendação: monitorar, inspecionar,\nprogramar manutenção ou priorizar atendimento", "#B5CBE3", 19),
    ("6. Apresentação (painel)", "Gráfico de tendências, comparação dos índices de saúde,\nlocalização dos ativos e lista de prioridades", "#A8C2DE", 15),
]

x0, w, gap = 8, 62, 5.5
y = 128
pos = []
for titulo, texto, cor, h in camadas:
    y -= h
    ax.add_patch(FancyBboxPatch((x0, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5",
                                fc=cor, ec=COR_LINHA, lw=1.4))
    ax.text(x0 + 2, y + h - 3.5, titulo, fontsize=13, fontweight="bold", color=COR_TXT, va="center")
    ax.text(x0 + 2, y + (h - 7) / 2, texto, fontsize=10.5, color=COR_TXT, va="center", linespacing=1.6)
    pos.append((y, y + h))
    y -= gap

cx = x0 + w / 2
for i in range(len(pos) - 1):
    ax.annotate("", xy=(cx, pos[i + 1][1] + 0.5), xytext=(cx, pos[i][0] - 0.5),
                arrowprops=dict(arrowstyle="-|>", color=COR_LINHA, lw=1.8))

# caixa lateral: arquivos CSV (entre as camadas 2 e 3)
top = pos[1][1]
base = pos[2][0]
sx, sw = 79, 18
ax.add_patch(FancyBboxPatch((sx, base), sw, top - base, boxstyle="round,pad=0.4,rounding_size=1.5",
                            fc="#F4F1E8", ec=COR_LINHA, lw=1.4))
ax.text(sx + sw / 2, (top + base) / 2 + 3, "Arquivos CSV", fontsize=11.5, fontweight="bold", ha="center", color=COR_TXT)
ax.text(sx + sw / 2, (top + base) / 2 - 3, "cadastro e\nhistórico dos\nequipamentos", fontsize=9.5, ha="center", va="center", color=COR_TXT, linespacing=1.5)

cor_set = "#7F6A2D"
ym2 = (pos[1][0] + pos[1][1]) / 2
ym3 = (pos[2][0] + pos[2][1]) / 2
ax.annotate("", xy=(x0 + w + 0.6, ym2), xytext=(sx - 0.4, ym2),
            arrowprops=dict(arrowstyle="-|>", color=cor_set, lw=1.6))
ax.text((x0 + w + sx) / 2 + 0.2, ym2 + 1.6, "leitura", fontsize=9, ha="center", color=cor_set)
ax.annotate("", xy=(sx - 0.4, ym3), xytext=(x0 + w + 0.6, ym3),
            arrowprops=dict(arrowstyle="-|>", color=cor_set, lw=1.6))
ax.text((x0 + w + sx) / 2 + 0.2, ym3 + 1.6, "gravação", fontsize=9, ha="center", color=cor_set)

# gestor
gy = pos[-1][0] - 15
ax.add_patch(FancyBboxPatch((x0 + 14, gy), w - 28, 8, boxstyle="round,pad=0.4,rounding_size=3",
                            fc="#FFFFFF", ec=COR_LINHA, lw=1.4))
ax.text(cx, gy + 4, "Gestor de manutenção", fontsize=12, fontweight="bold", ha="center", va="center", color=COR_TXT)
ax.annotate("", xy=(cx, gy + 8.5), xytext=(cx, pos[-1][0] - 0.5),
            arrowprops=dict(arrowstyle="-|>", color=COR_LINHA, lw=1.8))

ax.text(50, 136, "Arquitetura do CMA (Centro Inteligente de Monitoramento de Ativos)",
        fontsize=13.5, fontweight="bold", ha="center", color=COR_TXT)

plt.savefig("imagens/arquitetura_cma.png", dpi=150, bbox_inches="tight", facecolor="white")
