"""Versiones de las figuras para las diapositivas (fondo transparente, texto claro) -> presentacion/figuras/.
Mismos datos, partición y selección de ejemplos que el notebook (random_state=42); solo cambia el estilo.
Ejecutar desde tools/:  python make_figs_slides.py
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.neighbors import NearestNeighbors

OUT = "../presentacion/figuras/"; os.makedirs(OUT, exist_ok=True)
TXT, SOFT, CYAN, VIOLET, GRID = "#EAF2FF", "#B9C9E6", "#7FD4FF", "#B79CFF", "#5C7DB8"
GOOD, BAD = "#5FD39A", "#FF7A7A"
INK = LinearSegmentedColormap.from_list("tinta", ["#0B2A63", "#FFFFFF"])   # fondo azul -> trazo blanco
plt.rcParams.update({"text.color": TXT, "axes.labelcolor": TXT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 12})
def save(fig, name): fig.savefig(OUT + name, dpi=200, bbox_inches="tight", transparent=True); plt.close(fig)

X, y = load_digits(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# 1) un ejemplo de cada dígito
fig, axes = plt.subplots(1, 10, figsize=(12, 1.5))
for d, ax in enumerate(axes):
    ax.imshow(X[np.where(y == d)[0][0]].reshape(8, 8), cmap=INK, vmin=0, vmax=16); ax.set_title(str(d), color=CYAN, fontsize=13); ax.axis("off")
save(fig, "ejemplos_oscuro.png")

# 2) Precision@k vs k (validación cruzada, sin escalar)
ks = [1, 3, 5, 10, 15, 20]; skf = StratifiedKFold(5, shuffle=True, random_state=42)
def cv(k, metric):
    sc = []
    for a, b in skf.split(Xtr, ytr):
        nn = NearestNeighbors(metric=metric, algorithm="brute").fit(Xtr[a]); _, i = nn.kneighbors(Xtr[b], n_neighbors=k)
        sc.append((ytr[a][i] == ytr[b][:, None]).mean())
    return np.mean(sc) * 100
fig, ax = plt.subplots(figsize=(6.4, 4))
for m, lab, c, lw in [("euclidean", "Euclidiana", CYAN, 3), ("cosine", "Coseno", "#FFFFFF", 1.8), ("manhattan", "Manhattan", VIOLET, 1.8)]:
    ax.plot(ks, [cv(k, m) for k in ks], marker="o", lw=lw, color=c, label=lab)
ax.axvline(5, color=SOFT, ls="--", lw=1); ax.annotate("k = 5 (elegido)", (5.3, 89.6), color=SOFT)
ax.set_xticks(ks); ax.set_xlabel("k (número de vecinos)"); ax.set_ylabel("Precision@k en validación cruzada (%)")
ax.set_title("Precision@k según k y métrica", color=TXT); ax.legend(frameon=False, labelcolor=TXT); ax.grid(color=GRID, alpha=.25)
save(fig, "precision_vs_k_oscuro.png")

# 3) plano del ejemplo a mano q = (3, 3)
pts = [("A", 1, 1), ("B", 2, 4), ("C", 4, 3), ("D", 6, 5), ("E", 3, 1)]
fig, ax = plt.subplots(figsize=(5.2, 4.7)); ax.set_xlim(0, 7); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.grid(color=GRID, alpha=.25)
for n, x, yy in pts:
    ok = n in "CBE"; c = CYAN if ok else SOFT
    ax.plot([3, x], [3, yy], color=c, lw=1.6 if ok else 1, ls="--", alpha=1 if ok else .6, zorder=1)
    ax.scatter(x, yy, s=190, color=c, zorder=3); ax.annotate(n, (x, yy), (x + .15, yy + .2), fontsize=16, fontweight="bold", color=TXT)
ax.scatter(3, 3, s=330, color="#FFFFFF", marker="*", zorder=4); ax.annotate("q = (3, 3)", (3, 3), (3.2, 2.0), fontsize=15, fontweight="bold", color="#FFFFFF")
ax.set_xticks(range(8)); ax.set_yticks(range(7))
save(fig, "plano_oscuro.png")

# 4) figura 1: consulta y 5 vecinos
nn = NearestNeighbors(n_neighbors=5).fit(Xtr); dist, ind = nn.kneighbors(Xte); ok = (ytr[ind] == yte[:, None])
def elegir(d, perfecto=True, otro=None):
    idx = np.where(yte == d)[0]
    if perfecto:
        idx = [i for i in idx if ok[i].all()]; return idx[int(np.argmin(dist[idx, 4]))]
    return max(idx, key=lambda i: ((ytr[ind[i]] == otro).sum(), -dist[i, 0]))
filas = [elegir(3), elegir(7), elegir(8, False, 1)]
plt.rcParams.update({"axes.spines.top": True, "axes.spines.right": True})
fig, axes = plt.subplots(3, 6, figsize=(9, 5.2))
for r, i in enumerate(filas):
    axes[r, 0].imshow(Xte[i].reshape(8, 8), cmap=INK, vmin=0, vmax=16); axes[r, 0].set_title(f"Consulta: {yte[i]}", fontsize=11, fontweight="bold", color=CYAN)
    for j in range(5):
        a = axes[r, j + 1]; good = ok[i, j]; a.imshow(Xtr[ind[i, j]].reshape(8, 8), cmap=INK, vmin=0, vmax=16)
        a.set_title(f"{ytr[ind[i, j]]}  (d={dist[i, j]:.1f})", fontsize=10, color=TXT if good else BAD)
        for s in a.spines.values(): s.set_edgecolor(GRID if good else BAD); s.set_linewidth(1 if good else 2.8)
    for s in axes[r, 0].spines.values(): s.set_edgecolor(CYAN); s.set_linewidth(2.5)
    for a in axes[r]: a.set_xticks([]); a.set_yticks([])
plt.tight_layout(h_pad=2.2); save(fig, "fig1_oscuro.png")
print("listo:", sorted(os.listdir(OUT)))
