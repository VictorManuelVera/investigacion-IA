"""Genera el notebook (luego se ejecuta con nbconvert). Dos versiones:

  python build_notebook.py limpio   -> notebook/knn_no_supervisado_digitos.ipynb         (para Colab: Markdown puro, SIN HTML/CSS en ninguna celda)
  python build_notebook.py diseno   -> notebook/knn_no_supervisado_digitos_diseno.ipynb  (diseño completo: el HTML/CSS va en celdas de código ocultas,
                                                                                         porque Colab descarta los estilos de las celdas de texto)
"""
import sys
import nbformat as nbf
MODE = sys.argv[1] if len(sys.argv) > 1 else "limpio"
assert MODE in ("limpio", "diseno")

def H(html, md, label):
    """Bloque con dos versiones: HTML con estilos (modo diseno) y Markdown puro (modo limpio)."""
    return f"\x00{label}\x01{html}\x01{md}\x02"

import base64, io
from PIL import Image as _PIL
_im = _PIL.open("../notebook/logo_up.png"); _im.thumbnail((260, 260)); _buf = io.BytesIO(); _im.save(_buf, "PNG")
LOGO_B64 = base64.b64encode(_buf.getvalue()).decode()

# HTML/CSS solo en celdas Markdown (portada y encabezados de sección). Las celdas de código no llevan HTML/CSS.
def banner(num, titulo):
    html = ('<div style="background:linear-gradient(90deg,#0B2A63,#1F4E9A);color:#fff;padding:14px 22px;'
            'border-left:8px solid #7FD4FF;border-radius:6px;margin:22px 0 10px 0;font-family:Segoe UI,Calibri,Arial,sans-serif;">'
            f'<span style="color:#7FD4FF;font-weight:700;font-size:20px;margin-right:10px;">{num}</span>'
            f'<span style="font-size:22px;font-weight:600;">{titulo}</span></div>')
    return H(html, f"## {num}. {titulo}\n\n", f"Sección {num}")


def callout(titulo, cuerpo, md, acento="#1F4E9A"):
    """Recuadro de decisión (HTML/CSS solo en celdas Markdown)."""
    html = (f'<div style="background:#EAF2FF;border-left:6px solid {acento};border-radius:6px;padding:12px 18px;margin:10px 0;'
            f'color:#0B2A63;font-family:Segoe UI,Calibri,Arial,sans-serif;font-size:15px;line-height:1.55;">'
            f'<div style="font-weight:700;font-size:16px;margin-bottom:4px;color:{acento};">{titulo}</div>{cuerpo}</div>')
    return H(html, md, titulo.split(":")[0])

def kpis(items):
    """Fila de cifras destacadas (HTML/CSS solo en celdas Markdown)."""
    c = "".join(f'<div style="flex:1;min-width:150px;background:linear-gradient(135deg,#0B2A63,#1F4E9A);border-radius:10px;padding:14px 10px;text-align:center;">'
                f'<div style="font-size:30px;font-weight:700;color:#7FD4FF;">{v}</div><div style="font-size:13px;color:#DCE8F5;">{t}</div></div>' for v, t in items)
    html = f'<div style="display:flex;gap:12px;flex-wrap:wrap;margin:6px 0 14px 0;font-family:Segoe UI,Calibri,Arial,sans-serif;">{c}</div>'
    tabla = "| " + " | ".join(f"**{v}**" for v, _ in items) + " |\n|" + "---|" * len(items) + "\n| " + " | ".join(t for _, t in items) + " |\n\n"
    return H(html, tabla, "Cifras clave")

_PORTADA_HTML = f"""<div style="background:linear-gradient(135deg,#0B2A63 0%,#1F4E9A 100%);color:#fff;border-radius:12px;padding:32px 36px;font-family:Segoe UI,Calibri,Arial,sans-serif;border-bottom:8px solid #7FD4FF;">
<div style="display:flex;align-items:center;gap:28px;flex-wrap:wrap;">
<img src="data:image/png;base64,{LOGO_B64}" width="130" alt="Logo Universidad del Pacífico" style="flex:none;"/>
<div style="flex:1;min-width:260px;color:#fff;">
<div style="font-size:15px;letter-spacing:1.5px;text-transform:uppercase;color:#7FD4FF;font-weight:600;">Universidad del Pacífico · Ingeniería de Sistemas</div>
<div style="font-size:30px;font-weight:700;line-height:1.2;margin:8px 0 6px 0;color:#fff;">Buscador de dígitos escritos a mano con k-NN no supervisado</div>
<div style="font-size:16px;font-style:italic;color:#DCE8F5;">¿Cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?</div>
</div></div>
<hr style="border:none;border-top:1px solid rgba(255,255,255,.35);margin:20px 0 14px 0;"/>
<div style="display:flex;gap:40px;flex-wrap:wrap;font-size:15px;line-height:1.7;color:#fff;">
<div style="color:#fff;"><b style="color:#7FD4FF;">Materia:</b> Inteligencia Artificial<br/><b style="color:#7FD4FF;">Profesor:</b> Wilman Quiñones<br/><b style="color:#7FD4FF;">Fecha:</b> diciembre de 2026</div>
<div style="color:#fff;"><b style="color:#7FD4FF;">Integrantes:</b><br/>Víctor Manuel Vera Angulo<br/>Andrés Fernando Fernández Riascos<br/>Rodrigo Arturo Pérez Angulo<br/>Walter David Estupiñán Castillo</div>
</div></div>"""
PORTADA = H(_PORTADA_HTML, """# Buscador de dígitos escritos a mano con k-NN **no supervisado**

*¿Cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?*

**Universidad del Pacífico · Ingeniería de Sistemas**  
**Materia:** Inteligencia Artificial  
**Profesor:** Wilman Quiñones  
**Fecha:** diciembre de 2026

**Integrantes:**  
Víctor Manuel Vera Angulo  
Andrés Fernando Fernández Riascos  
Rodrigo Arturo Pérez Angulo  
Walter David Estupiñán Castillo
""", "Portada")
LOGO_CELDA = ('#@title Logo { display-mode: "form" }\nimport base64\nfrom IPython.display import Image, display\n'
              f'display(Image(data=base64.b64decode("{LOGO_B64}"), width=150))')
nb = nbf.v4.new_notebook()
C = []
def _md(s):
    if s.strip("\n"): C.append(nbf.v4.new_markdown_cell(s.strip("\n")))

def md(s):
    """Celda de texto. Los bloques H(...) se emiten según el modo (Markdown puro o celda de código oculta con el HTML)."""
    import re
    partes = re.split(r"\x00(.*?)\x01(.*?)\x01(.*?)\x02", s, flags=re.S)       # texto, (etiqueta, html, md), texto, ...
    if MODE == "limpio":
        buf = partes[0]
        for i in range(1, len(partes), 4):
            etiqueta, _, texto_md, resto = partes[i:i + 4]
            if etiqueta == "Portada":
                C.append(nbf.v4.new_code_cell(LOGO_CELDA))
            buf += texto_md + resto
        _md(buf)
    else:
        _md(partes[0])
        for i in range(1, len(partes), 4):
            etiqueta, html, _, resto = partes[i:i + 4]
            c = nbf.v4.new_code_cell(f'#@title {etiqueta} {{ display-mode: "form" }}\nfrom IPython.display import HTML, display\ndisplay(HTML("""{html}"""))')
            c.metadata["cellView"] = "form"; C.append(c)
            _md(resto)
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip("\n")))

md(PORTADA)
md(banner("1","Descripción del problema y del dataset") + """

**Pregunta guía:** *dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?*

**Problema.** Se le entrega al modelo una imagen y este devuelve las 5 imágenes más parecidas de una base. El modelo **solo usa los píxeles**. El número real (la etiqueta) **no interviene en la búsqueda**; se usa únicamente al final para calificar si los vecinos devueltos son del mismo dígito. Este es el mismo mecanismo de la *búsqueda por imagen*, y se relaciona con la lectura de formularios, cheques y códigos postales y con la detección de escrituras raras.

**Dataset:** *Optical Recognition of Handwritten Digits* (Alpaydin & Kaynak, 1998).
- Fuente oficial (UCI): https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits
- Versión usada (scikit-learn): `sklearn.datasets.load_digits`
- 1.797 imágenes de 8×8 píxeles → **64 variables** por imagen; cada píxel es un entero de 0 a 16 (intensidad).
- 10 clases (dígitos 0 a 9), entre 174 y 183 imágenes por dígito (balanceado).
- Origen: formularios llenados por 43 personas, procesados con programas del NIST (cada imagen de 32×32 se dividió en bloques de 4×4 y se contaron los píxeles encendidos).
- La versión completa de UCI tiene 5.620 imágenes (3.823 de entrenamiento escritas por 30 personas y 1.797 de prueba escritas por otras 13). **La de scikit-learn es ese conjunto de prueba original (1.797 imágenes, 13 escritores).**
- **Variable objetivo: no hay** (es no supervisado). La etiqueta se guarda aparte solo para evaluar.

**Idea clave:** cada imagen es un punto en un espacio de 64 dimensiones; "parecido" = "cercano".
""")
md(banner("2","Objetivos") + """

**General.** Construir un buscador de dígitos manuscritos similares con k-NN no supervisado y evaluar qué tan bien recupera imágenes del mismo número usando solo los píxeles.

**Específicos.**
1. Explorar y verificar la calidad del dataset (faltantes, duplicados, balance, rango).
2. Escoger con validación cruzada el preprocesamiento, la métrica de distancia y el valor de *k*.
3. Medir el desempeño final con consultas nuevas usando *Precision@k*.
4. Interpretar los resultados: qué dígitos se confunden y cuáles imágenes son atípicas.
""")
md(banner("3","Realización") + "### 3.1 Carga y exploración")
code("""
import time, os
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.decomposition import PCA

SEED = 42
os.makedirs("figuras", exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})

X, y = load_digits(return_X_y=True)
print("Forma de X:", X.shape, "| forma de y:", y.shape)
""")
code("""
df = pd.DataFrame(X)
print("Valores faltantes:", int(df.isna().sum().sum()))
print("Imágenes duplicadas:", int(df.duplicated().sum()))
print("Rango de valores de los píxeles:", X.min(), "a", X.max())
print("Píxeles que siempre valen 0:", int((X.std(axis=0) == 0).sum()), "| de varianza casi nula (<0,5):", int((X.var(axis=0) < 0.5).sum()))
print("\\nImágenes por dígito:")
print(pd.Series(y).value_counts().sort_index().to_string())
""")
md("""
**Limpieza.** No hay faltantes ni duplicados y el dataset está balanceado, por lo que no se elimina ni se imputa nada. Los píxeles de los bordes que casi no varían **se dejan**: valen lo mismo en todas las imágenes, así que no cambian la distancia entre ellas.
""")
code("""
# Un ejemplo de cada dígito
fig, axes = plt.subplots(1, 10, figsize=(12, 1.8))
for d, ax in enumerate(axes):
    ax.imshow(X[np.where(y == d)[0][0]].reshape(8, 8), cmap="Blues")
    ax.set_title(str(d)); ax.axis("off")
plt.suptitle("Un ejemplo de cada dígito (8×8 píxeles)", y=1.08)
plt.savefig("figuras/ejemplos_digitos.png", bbox_inches="tight", dpi=200); plt.show()
""")
md("""
### 3.2 Partición de los datos

- **80 % → base del buscador (1.437 imágenes):** lo que guarda `fit`. Sobre estas se hace la validación cruzada.
- **20 % → consultas nuevas (360 imágenes):** se usan **una sola vez**, al final, para la prueba.

Se estratifica por dígito para que ambos grupos mantengan la misma proporción. La etiqueta `y` nunca entra al modelo; solo califica.
""")
code("""
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
print("Base del buscador:", Xtr.shape, "| Consultas de prueba:", Xte.shape)
""")
md("""
### 3.3 Métrica de evaluación: *Precision@k*

Como no hay etiqueta que predecir, se mide si **los k vecinos devueltos son del mismo dígito que la consulta**:

$$\\text{Precision@}k=\\frac{1}{Q}\\sum_{q=1}^{Q}\\frac{\\#\\{\\text{vecinos de } q \\text{ con el mismo dígito}\\}}{k}$$

Si el buscador devolviera imágenes al azar, el valor esperado sería ≈ 10 % (hay 10 dígitos).
""")
code("""
def precision_at_k(nn, Xq, yq, y_base, k):
    \"\"\"Fracción de los k vecinos con el mismo dígito que la consulta (promedio sobre las consultas).\"\"\"
    _, ind = nn.kneighbors(Xq, n_neighbors=k)
    return (y_base[ind] == yq[:, None]).mean()

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

def cv_precision(k=5, metric="euclidean", scaler=None):
    \"\"\"Validación cruzada de 5 pliegues sobre la base. El escalador se ajusta SOLO con cada pliegue de entrenamiento.\"\"\"
    puntajes = []
    for a, b in skf.split(Xtr, ytr):
        A, B = Xtr[a], Xtr[b]
        if scaler is not None:
            s = scaler().fit(A); A, B = s.transform(A), s.transform(B)
        nn = NearestNeighbors(metric=metric, algorithm="brute").fit(A)
        puntajes.append(precision_at_k(nn, B, ytr[b], ytr[a], k))
    return float(np.mean(puntajes))
""")
md("### 3.4 Preparación: ¿conviene escalar los píxeles?")
code("""
esc = {"Sin escalar": None, "MinMaxScaler": MinMaxScaler, "StandardScaler": StandardScaler}
tab_esc = pd.DataFrame({"Precision@5 (CV)": {n: cv_precision(5, "euclidean", s) for n, s in esc.items()}})
print((tab_esc * 100).round(1).astype(str) + " %")
""")
md(callout("Decisión: no se escala",
    "Todos los píxeles ya están en la misma escala (0 a 16). Estandarizar le da el mismo peso a píxeles de los bordes que casi nunca se encienden y <b>amplifica su ruido</b>, lo que empeora el resultado.",
    md="> **Decisión: no se escala.** Todos los píxeles ya están en la misma escala (0 a 16). Estandarizar le da el mismo peso a píxeles de los bordes que casi nunca se encienden y **amplifica su ruido**, lo que empeora el resultado.\n"))
md("### 3.5 Validación cruzada: métrica de distancia y valor de *k*")
code("""
ks = [1, 3, 5, 10, 15, 20]
metricas = ["euclidean", "manhattan", "cosine"]
curvas = pd.DataFrame({m: [cv_precision(k, m) for k in ks] for m in metricas}, index=ks)
curvas.index.name = "k"
print("Precision@k (CV, 5 pliegues, sin escalar), en %:")
print((curvas * 100).round(1).to_string())
print("\\nMétricas con k = 5:")
print((curvas.loc[5] * 100).round(1).to_string())
""")
code("""
fig, ax = plt.subplots(figsize=(6.4, 4))
etq = {"euclidean": "Euclidiana", "manhattan": "Manhattan", "cosine": "Coseno"}
col = {"euclidean": "#1F4E9A", "manhattan": "#8B6CE0", "cosine": "#14A3A0"}
for m in metricas:
    ax.plot(ks, curvas[m] * 100, marker="o", lw=3 if m == "euclidean" else 2, label=etq[m], color=col[m])
ax.axvline(5, color="#5B6B8A", ls="--", lw=1); ax.set_xticks(ks); ax.annotate("k = 5 (elegido)", (5.3, 89.6), ha="left", color="#5B6B8A")
ax.set_xlabel("k (número de vecinos)"); ax.set_ylabel("Precision@k en validación cruzada (%)")
ax.set_title("Precision@k según k y métrica"); ax.legend(frameon=False); ax.grid(alpha=.25)
plt.savefig("figuras/precision_vs_k.png", bbox_inches="tight", dpi=200); plt.show()
""")
md(callout("Decisión: distancia euclidiana y k = 5",
    "<ul style='margin:4px 0 0 0;padding-left:20px;'>"
    "<li>La euclidiana (97,1 %) supera a coseno (96,8 %) y Manhattan (96,1 %).</li>"
    "<li><b>k = 1</b> da el valor más alto, pero depende de <b>una sola imagen</b>: es sensible al ruido (≈ <b>sobreajuste</b>). Un buscador que devuelve un solo resultado tampoco es útil.</li>"
    "<li><b>k grande</b> (15, 20) mezcla vecinos de otros dígitos y la precisión cae (≈ <b>subajuste</b>).</li>"
    "<li><b>k = 5</b> devuelve varios resultados y conserva una precisión alta. Es un compromiso entre ambos extremos, no el máximo absoluto de la curva.</li></ul>",
    md="""> **Decisión: distancia euclidiana y k = 5**
>
> - La euclidiana (97,1 %) supera a coseno (96,8 %) y Manhattan (96,1 %).
> - **k = 1** da el valor más alto, pero depende de **una sola imagen**: es sensible al ruido (≈ **sobreajuste**). Un buscador que devuelve un solo resultado tampoco es útil.
> - **k grande** (15, 20) mezcla vecinos de otros dígitos y la precisión cae (≈ **subajuste**).
> - **k = 5** devuelve varios resultados y conserva una precisión alta. Es un compromiso entre ambos extremos, no el máximo absoluto de la curva.
""") + "\n\n" +
    callout("Parámetros e hiperparámetros",
    "k-NN es un método <i>perezoso</i>: no tiene parámetros que se aprendan (pesos); <code>fit</code> solo guarda la base. Los <b>hiperparámetros</b> son <i>k</i>, la métrica y el algoritmo de búsqueda. "
    "La regularización no aplica (no hay pesos); lo que suaviza el resultado es subir <i>k</i>.",
    md="""> **Parámetros e hiperparámetros.** k-NN es un método *perezoso*: no tiene parámetros que se aprendan (pesos); `fit` solo guarda la base. Los **hiperparámetros** son *k*, la métrica y el algoritmo de búsqueda. La regularización no aplica (no hay pesos); lo que suaviza el resultado es subir *k*.
""", acento="#6B4FD0"))
md("### 3.6 Prueba final (una sola vez, con las 360 consultas)")
code("""
nn = NearestNeighbors(n_neighbors=5, metric="euclidean", algorithm="auto").fit(Xtr)
print("Algoritmo elegido por 'auto':", nn._fit_method, "(hay más de 15 dimensiones)")
dist, ind = nn.kneighbors(Xte)
aciertos = (ytr[ind] == yte[:, None])          # (360, 5): ¿el vecino es del mismo dígito?
p5 = aciertos.mean()
print(f"\\nPrecision@5 = {p5*100:.1f} %   (al azar sería ≈ 10 %)")
for k in (1, 3, 10):
    print(f"Precision@{k:<2} = {precision_at_k(nn, Xte, yte, ytr, k)*100:.1f} %")
print(f"Consultas con los 5 vecinos correctos : {(aciertos.sum(1) == 5).mean()*100:.1f} %")
print(f"Consultas con al menos 3 de 5 correctos: {(aciertos.sum(1) >= 3).mean()*100:.1f} %")
""")
code("""
por_digito = pd.Series({d: aciertos[yte == d].mean() for d in range(10)}, name="Precision@5")
print((por_digito * 100).round(1).sort_values(ascending=False).to_string())
""")
code("""
# ¿Con qué dígitos se confunde cada consulta? (vecinos equivocados)
filas = [(yte[i], ytr[ind[i, j]]) for i in range(len(yte)) for j in range(5) if not aciertos[i, j]]
err = pd.DataFrame(filas, columns=["consulta", "vecino"])
print("Vecinos equivocados:", len(err), "de", aciertos.size)
print(err.value_counts().head(5).rename("cantidad").to_string())
""")
md("### 3.7 Extras (solo si hay preguntas): PCA y tiempos de los algoritmos")
code("""
res = []
for c in (5, 10, 20, 40):
    pca = PCA(n_components=c, random_state=SEED).fit(Xtr)
    n2 = NearestNeighbors(n_neighbors=5).fit(pca.transform(Xtr))
    res.append((c, pca.explained_variance_ratio_.sum()*100, precision_at_k(n2, pca.transform(Xte), yte, ytr, 5)*100))
print(pd.DataFrame(res, columns=["componentes", "% varianza", "Precision@5 (%)"]).round(1).to_string(index=False))
print(f"(sin PCA, 64 variables: {p5*100:.1f} %)")
""")
code("""
t = {}
for alg in ("brute", "kd_tree", "ball_tree"):
    m = NearestNeighbors(n_neighbors=5, algorithm=alg).fit(Xtr)
    m.kneighbors(Xte)                                   # calentamiento
    reps = []
    for _ in range(10):
        t0 = time.perf_counter(); m.kneighbors(Xte); reps.append((time.perf_counter() - t0) * 1000)
    t[alg] = float(np.median(reps))
print("Tiempo para 360 consultas (ms; depende del computador):")
print(pd.Series(t).round(1).to_string())
""")
md("### 3.8 Extras para la discusión: incertidumbre, tamaño de la base y concentración de distancias")
code("""
# (a) Incertidumbre de Precision@5: intervalo de confianza del 95 % por remuestreo (bootstrap) de las 360 consultas
rng = np.random.default_rng(SEED)
por_consulta = aciertos.mean(axis=1)                      # Precision@5 de cada consulta
boot = [por_consulta[rng.integers(0, len(por_consulta), len(por_consulta))].mean() for _ in range(5000)]
print(f"Precision@5 = {por_consulta.mean()*100:.1f} %  | IC 95 % (bootstrap): [{np.percentile(boot, 2.5)*100:.1f} %, {np.percentile(boot, 97.5)*100:.1f} %]")

# (b) ¿Cuánto importa el tamaño de la base? (mismas 360 consultas, base submuestreada)
print("\\nTamaño de la base -> Precision@5")
for frac in (0.1, 0.25, 0.5, 1.0):
    n = int(len(Xtr) * frac); idx = np.random.default_rng(SEED).permutation(len(Xtr))[:n]
    m = NearestNeighbors(n_neighbors=5).fit(Xtr[idx]); _, i = m.kneighbors(Xte)
    print(f"{n:>5} imágenes -> {(ytr[idx][i] == yte[:, None]).mean()*100:.1f} %")

# (c) Distancias: ¿los dígitos iguales están realmente más cerca?
Dall = np.linalg.norm(Xte[:, None, :] - Xtr[None, :, :], axis=2)
mismo = ytr[None, :] == yte[:, None]
print(f"\\nDistancia media a la imagen más cercana (1.er vecino): {dist[:, 0].mean():.1f}")
print(f"Distancia media al 5.º vecino                        : {dist[:, 4].mean():.1f}")
print(f"Distancia media a un dígito igual / a un dígito distinto: {Dall[mismo].mean():.1f} / {Dall[~mismo].mean():.1f}")
""")
code("""
# (d) Concentración de distancias: contraste relativo (d_max - d_min) / d_min entre una consulta y toda la base.
#     Si es ~0, el "vecino más cercano" casi no se distingue del más lejano.
def contraste(A, B):
    D = np.linalg.norm(B[:, None, :] - A[None, :, :], axis=2)
    return float(((D.max(1) - D.min(1)) / D.min(1)).mean())

print("Dígitos reales (PCA a distintas dimensiones):")
for c in (5, 10, 20, 64):
    pca = PCA(n_components=c, random_state=SEED).fit(Xtr)
    print(f"  {c:>3} dimensiones -> contraste = {contraste(pca.transform(Xtr), pca.transform(Xte)):.2f}")

rng = np.random.default_rng(SEED)
print("Datos uniformes al azar (misma cantidad de puntos que la base):")
for d in (2, 10, 64, 500):
    print(f"  {d:>3} dimensiones -> contraste = {contraste(rng.random((len(Xtr), d)), rng.random((100, d))):.2f}")
""")
code("""
# (e) Costo de la fuerza bruta al crecer la base (se repite la base 1x, 10x y 100x; solo para medir tiempo)
print("Tiempo de 360 consultas con fuerza bruta (ms; depende del computador):")
for r in (1, 10, 100):
    grande = np.tile(Xtr, (r, 1)); m = NearestNeighbors(n_neighbors=5, algorithm="brute").fit(grande); m.kneighbors(Xte[:50])
    t0 = time.perf_counter(); m.kneighbors(Xte); print(f"  base de {len(grande):>6} imágenes -> {(time.perf_counter()-t0)*1000:.1f} ms")
""")
md(banner("4","Resultados") + kpis([("97,7 %", "Precision@5 en 360 consultas nuevas"), ("≈ 10 %", "si se eligiera al azar"), ("94,2 %", "consultas con los 5 vecinos correctos"), ("98,3 %", "consultas con al menos 3 de 5")]) + """
### 4.1 Figura 1: consulta y sus 5 vecinos

Cada fila es una consulta (izquierda) seguida de sus 5 vecinos con la distancia euclidiana. En **rojo**, los vecinos que son de otro dígito.
""")
code("""
def elegir(digito, perfecto=True, otro=None):
    idx = np.where(yte == digito)[0]
    if perfecto:                                  # los 5 vecinos correctos; el de menor distancia al 5.º vecino
        idx = [i for i in idx if aciertos[i].all()]
        return idx[int(np.argmin(dist[idx, 4]))]
    return max(idx, key=lambda i: ((ytr[ind[i]] == otro).sum(), -dist[i, 0]))   # el 8 con más vecinos "1"

filas = [elegir(3), elegir(7), elegir(8, perfecto=False, otro=1)]
plt.rcParams.update({"axes.spines.top": True, "axes.spines.right": True})
fig, axes = plt.subplots(3, 6, figsize=(9, 5.2))
for r, i in enumerate(filas):
    axes[r, 0].imshow(Xte[i].reshape(8, 8), cmap="Blues")
    axes[r, 0].set_title(f"Consulta: {yte[i]}", fontsize=10, fontweight="bold")
    for j in range(5):
        a = axes[r, j + 1]; ok = aciertos[i, j]
        a.imshow(Xtr[ind[i, j]].reshape(8, 8), cmap="Blues")
        a.set_title(f"{ytr[ind[i, j]]}  (d={dist[i, j]:.1f})", fontsize=9, color="#0B2A63" if ok else "#D64545")
        if not ok:
            for s in a.spines.values(): s.set_edgecolor("#D64545"); s.set_linewidth(2.5)
    for a in axes[r]: a.set_xticks([]); a.set_yticks([])
    for s in axes[r, 0].spines.values(): s.set_edgecolor("#1F4E9A"); s.set_linewidth(2.5)
plt.suptitle("Figura 1. Consulta (izquierda) y sus 5 vecinos más cercanos", y=1.0)
plt.tight_layout(h_pad=2.2); plt.savefig("figuras/fig1_vecinos.png", bbox_inches="tight", dpi=200); plt.show()
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
""")
md("### 4.2 Figura 2: imágenes más típicas y más atípicas\n\nSe mide, para cada imagen de la base, qué tan lejos está su 5.º vecino (sin contarse a sí misma): si está muy lejos, la imagen no se parece a casi nada de las demás.")
code("""
nn6 = NearestNeighbors(n_neighbors=6).fit(Xtr)
dB, iB = nn6.kneighbors(Xtr)
dB, iB = dB[:, 1:], iB[:, 1:]                    # se descarta el primer vecino: es la propia imagen
okB = (ytr[iB] == ytr[:, None])
d5 = dB[:, 4]
print(f"Distancia al 5.º vecino: promedio {d5.mean():.1f} | el 95 % por debajo de {np.percentile(d5, 95):.1f} | máximo {d5.max():.1f}")
top10 = np.argsort(d5)[-10:]
resto = np.setdiff1d(np.arange(len(d5)), top10)
print(f"Vecinos del mismo dígito en las 10 más atípicas: {okB[top10].mean()*100:.1f} %  (en el resto: {okB[resto].mean()*100:.1f} %)")

tip, ati = np.argsort(d5)[:8], np.argsort(d5)[::-1][:8]
fig, axes = plt.subplots(2, 8, figsize=(12, 3.6))
for r, (grupo, nombre) in enumerate([(tip, "Más típicas"), (ati, "Más atípicas")]):
    for c, i in enumerate(grupo):
        axes[r, c].imshow(Xtr[i].reshape(8, 8), cmap="Blues"); axes[r, c].axis("off")
        axes[r, c].set_title(f"{ytr[i]} · d5={d5[i]:.0f}", fontsize=9)
    axes[r, 0].text(-0.35, 0.5, nombre, transform=axes[r, 0].transAxes, rotation=90, va="center", ha="right", fontsize=11, fontweight="bold")
plt.suptitle("Figura 2. Las 8 imágenes más típicas y las 8 más atípicas de la base (d5 = distancia al 5.º vecino)", y=1.02)
plt.savefig("figuras/fig2_atipicos.png", bbox_inches="tight", dpi=200); plt.show()
""")
md(banner("5","Interpretación y conclusiones") + """

1. **Funciona con solo píxeles.** Con consultas nuevas, el 97,7 % de los vecinos devueltos es del mismo dígito (Precision@5), contra ≈ 10 % si se eligiera al azar. En el 94,2 % de las consultas los 5 vecinos son correctos y en el 98,3 % al menos 3 de 5. El modelo nunca vio una etiqueta.
2. **La decisión de preparación importó.** No escalar fue lo mejor: los píxeles ya comparten escala y estandarizar amplifica el ruido de los bordes (94,8 % vs. 97,1 %).
3. **k es un compromiso.** k = 1 es el más alto en validación, pero depende de una sola imagen (sobreajuste); desde k = 10 la precisión cae al mezclar dígitos (subajuste). Se escogió k = 5.
4. **Dónde falla.** El dígito más difícil es el **8** (88,6 %), seguido del 9 (96,1 %). El error más común es un 8 estrecho cuyos vecinos son unos (14 de los 42 vecinos equivocados): a 8×8 píxeles, un 8 delgado se parece a un 1. El **7** es perfecto (100 %).
5. **Atípicos.** En la base, las imágenes cuyo 5.º vecino está lejos son escrituras raras; en las 10 más atípicas solo el 86 % de los vecinos es del mismo dígito (97,6 % en el resto). La distancia sirve para detectar consultas poco confiables sin usar etiquetas.
6. **Límites.** k-NN guarda toda la base y compara contra ella en cada consulta. Con 64 dimensiones usa fuerza bruta; los árboles (kd/ball) no ayudan aquí (maldición de la dimensionalidad). Las imágenes son de 8×8 y las escribieron solo 13 personas (y `load_digits` no dice quién escribió cada una, así que base y consultas pueden compartir escritores); con fotos reales o más escritores habría que representar las imágenes de otra forma (p. ej., con una red neuronal) antes de buscar vecinos.

""" + banner("6","Referencias") + """

Alpaydin, E., & Kaynak, C. (1998). *Optical recognition of handwritten digits* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

scikit-learn. (s. f.). *sklearn.datasets.load_digits*. https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html

scikit-learn. (s. f.). *sklearn.neighbors.NearestNeighbors*. https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.NearestNeighbors.html
""")
nb["cells"] = C
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "../notebook/knn_no_supervisado_digitos.ipynb" if MODE == "limpio" else "../notebook/knn_no_supervisado_digitos_diseno.ipynb")
