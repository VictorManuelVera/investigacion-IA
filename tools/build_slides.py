from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
FIG = "../notebook/figuras/"
NAVY, GOLD, RED, GREEN = RGBColor(0x1F,0x4E,0x79), RGBColor(0xC0,0x7A,0x00), RGBColor(0xC0,0x00,0x00), RGBColor(0x3B,0x7A,0x3B)
INK, GRAY, LIGHT, WHITE = RGBColor(0x22,0x22,0x22), RGBColor(0x66,0x66,0x66), RGBColor(0xEE,0xF2,0xF7), RGBColor(255,255,255)
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

def tb(s, x, y, w, h, text="", size=20, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); f = t.text_frame; f.word_wrap = True; f.vertical_anchor = anchor
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph(); p.alignment = align; p.space_after = Pt(6)
        segs = ln if isinstance(ln, list) else [(ln, bold, color)]
        for seg in segs:
            r = p.add_run(); r.text = seg[0]; r.font.size = Pt(size); r.font.bold = seg[1]; r.font.color.rgb = seg[2]; r.font.name = "Calibri"
    return t
def box(s, x, y, w, h, fill=LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); b.fill.solid(); b.fill.fore_color.rgb = fill
    if line: b.line.color.rgb = line; b.line.width = Pt(2)
    else: b.line.fill.background()
    b.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: b.adjustments[0] = 0.06
    return b
def slide(title, who, notes):
    s = prs.slides.add_slide(BLANK)
    bar = box(s, 0, 0, 13.333, 1.05, NAVY, shape=MSO_SHAPE.RECTANGLE)
    tb(s, 0.6, 0.15, 10.5, 0.8, title, 32, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 10.6, 0.15, 2.4, 0.8, who, 16, False, RGBColor(0xCF,0xDD,0xEC), PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
    s.notes_slide.notes_text_frame.text = notes
    return s
def card(s, x, y, w, h, head, body, hc=NAVY, size=18):
    box(s, x, y, w, h, LIGHT); box(s, x, y, 0.09, h, hc, shape=MSO_SHAPE.RECTANGLE)
    tb(s, x+0.25, y+0.12, w-0.4, 0.5, head, 21, True, hc)
    tb(s, x+0.25, y+0.7, w-0.4, h-0.8, body, size)

G = {}  # guiones por persona (también se exportan a docs/guiones.md)
G["Rodrigo"] = ["""Portada. «Buenas tardes. Somos el grupo de Inteligencia Artificial y les presentamos un buscador de dígitos escritos a mano usando k-NN no supervisado.» (10 s)""",
"""El problema. «Pregunta: dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas sin que nadie le diga qué número es? Esto se usa en la búsqueda por imagen, en la lectura de formularios, cheques y códigos postales, y para detectar escrituras raras. Es difícil porque cada persona escribe distinto: el mismo 3 puede tener píxeles muy diferentes. Lo identificamos así: buscamos un caso donde no hay respuesta correcta que predecir, solo 'lo parecido'. Comparamos dos candidatos, fraude con tarjetas y dígitos, y escogimos dígitos porque cada variable es un píxel y se ve el resultado en pantalla.» (50 s)""",
"""Los datos. «Dataset Optical Recognition of Handwritten Digits, de la UCI, versión de scikit-learn. 1.797 imágenes de 8×8 píxeles, o sea 64 variables por imagen, con valores de 0 a 16. Sin faltantes ni duplicados y balanceado: unas 180 imágenes por dígito. Vienen de formularios de 43 personas. La idea clave: cada imagen es un punto en 64 dimensiones, y parecido significa cercano. No hay variable objetivo: la etiqueta se guarda aparte y solo se usa al final para calificar.» (60 s)"""]
G["Andrés"] = ["""Qué es. «k-NN no supervisado solo guarda la base. Cuando llega una consulta, calcula la distancia a todas las imágenes y devuelve las k más cercanas. No predice una clase: devuelve ejemplos. Sirve para buscar similares, recomendar y detectar atípicos; se usa cuando se puede medir parecido con una distancia y la base no es gigante. ¿Por qué no K-Means? K-Means agrupa en grupos fijos y devuelve un grupo, no las imágenes más parecidas a la mía. ¿Por qué no un clasificador? Necesita etiquetas y devuelve un número, no imágenes.» (80 s)""",
"""Cómo se evalúa. «Sin etiquetas para predecir, usamos Precision@k: de los k vecinos que devuelve, qué fracción es del mismo dígito que la consulta, promediado sobre todas las consultas. Ejemplo: una consulta 7 con vecinos 7, 7, 7, 1, 7 da 4 de 5, o sea 80 %. Si el buscador devolviera imágenes al azar, daría cerca de 10 %. Ojo: la etiqueta solo califica, nunca entra a la búsqueda.» (60 s)"""]
G["Víctor"] = ["""Ejemplo a mano. «Tomemos puntos en 2 dimensiones y una consulta q = (3, 3). La distancia euclidiana es la raíz de la suma de las diferencias al cuadrado. Para C = (4, 3): raíz de 1 más 0, igual a 1. Para B = (2, 4): raíz de 2, 1,41. Ordenamos y los 3 más cercanos son C, B y E. Con los dígitos es exactamente lo mismo, pero la suma tiene 64 términos, uno por píxel.» (80 s)""",
"""Parámetros e hiperparámetros. «k-NN es perezoso: no aprende parámetros, no hay pesos; fit solo guarda la base. Los hiperparámetros los fijamos nosotros: k, la métrica de distancia y el algoritmo de búsqueda. Para escogerlos usamos validación cruzada. En el gráfico: con k = 1 la precisión es la más alta, pero depende de una sola imagen, es sensible al ruido: sobreajuste. Con k grande, 15 o 20, se mezclan dígitos y baja: subajuste. Elegimos k = 5: varios resultados y precisión alta. Y regularización no aplica; lo que suaviza es subir k.» (100 s)"""]
G["Walter"] = ["""Preparación y partición. «Probamos tres preprocesamientos con validación cruzada: sin escalar, 97,1 %; MinMax, 97,0 %; StandardScaler, 94,8 %. Decidimos no escalar: los píxeles ya están en la misma escala, 0 a 16, y estandarizar amplifica el ruido de los bordes. Partimos 80/20, estratificado: 1.437 imágenes son la base del buscador, sobre la que hicimos validación cruzada de 5 pliegues para escoger métrica y k; y 360 son consultas nuevas que usamos una sola vez al final.» (90 s)""",
"""Resultados. «Con las 360 consultas nuevas, Precision@5 fue 97,7 %, contra cerca de 10 % si fuera al azar. En el 94,2 % de las consultas los 5 vecinos fueron correctos. En la figura: un 3 trae cinco 3, un 7 trae cinco 7; el fallo es un 8 delgado cuyos vecinos son unos, porque a 8×8 píxeles un 8 estrecho se parece a un 1. El 8 es el dígito más difícil, 88,6 %. Interpretación: con solo píxeles y sin ver una etiqueta, el buscador encuentra el mismo dígito casi siempre.» (100 s)""",
"""Cierre. «En resumen: con solo píxeles y k-NN no supervisado, un buscador de dígitos recupera imágenes del mismo número el 97,7 % de las veces. ¿Tienen preguntas?» (20 s)"""]
G_ROLES = {"Rodrigo": "Rodrigo · diap. 1–3 (2–3 min)", "Andrés": "Andrés · diap. 4–5 (2–3 min)", "Víctor": "Víctor · diap. 6–7 (2,5–3,5 min)", "Walter": "Walter · diap. 8–10 (3–4 min + cierre de 30 s)"}
N = [G["Rodrigo"], G["Andrés"], G["Víctor"], G["Walter"]]

# 1 Portada
s = prs.slides.add_slide(BLANK); s.notes_slide.notes_text_frame.text = G["Rodrigo"][0]
box(s, 0, 0, 13.333, 7.5, NAVY, shape=MSO_SHAPE.RECTANGLE)
box(s, 0.8, 2.0, 0.12, 2.2, GOLD, shape=MSO_SHAPE.RECTANGLE)
tb(s, 1.15, 1.85, 11, 1.8, ["Buscador de dígitos escritos a mano", "con k-NN no supervisado"], 44, True, WHITE)
tb(s, 1.15, 3.75, 11, 0.6, "«¿Cómo encuentra una máquina imágenes parecidas sin que nadie le diga qué número es?»", 20, False, RGBColor(0xCF,0xDD,0xEC))
tb(s, 1.15, 5.0, 11.5, 2.0, ["Universidad del Pacífico · Ingeniería de Sistemas · Inteligencia Artificial · Prof. Wilman Quiñones",
    "Víctor Manuel Vera Angulo · Andrés Fernando Fernández Riascos", "Rodrigo Arturo Pérez Angulo · Walter David Estupiñán Castillo"], 18, False, WHITE)
s.shapes.add_picture("../notebook/logo_up.png", Inches(10.9), Inches(0.5), height=Inches(2.0))

# 2 El problema
s = slide("El problema", "Rodrigo", G["Rodrigo"][1])
box(s, 0.6, 1.4, 12.1, 1.15, NAVY)
tb(s, 0.85, 1.4, 11.6, 1.15, "Dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?", 24, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)
card(s, 0.6, 2.85, 3.9, 3.9, "¿Dónde se usa?", ["• Buscar por imagen", "• Leer formularios, cheques y códigos postales", "• Detectar escrituras raras"], size=22)
card(s, 4.72, 2.85, 3.9, 3.9, "¿Por qué es difícil?", ["• Cada persona escribe distinto", "• El mismo 3 tiene píxeles muy diferentes", "• No hay «respuesta correcta» que predecir"], GOLD, 22)
card(s, 8.84, 2.85, 3.9, 3.9, "¿Cómo lo identificamos?", ["• Buscamos un caso sin etiqueta: solo «lo parecido»", "• Comparamos 2 candidatos: fraude con tarjetas vs. dígitos", "• Elegimos dígitos: cada variable es un píxel y se ve el resultado"], GREEN, 19)

# 3 Los datos
s = slide("Los datos", "Rodrigo", G["Rodrigo"][2])
s.shapes.add_picture(FIG+"ejemplos_digitos.png", Inches(0.6), Inches(1.35), width=Inches(12.1))
for i, (big, small) in enumerate([("1.797", "imágenes de 8×8 píxeles"), ("64", "variables por imagen (píxeles)"), ("0 – 16", "intensidad de cada píxel"), ("10", "dígitos, ~180 de cada uno")]):
    x = 0.6 + i*3.06; box(s, x, 3.65, 2.9, 1.45, LIGHT)
    tb(s, x, 3.7, 2.9, 0.8, big, 36, True, NAVY, PP_ALIGN.CENTER); tb(s, x+0.1, 4.45, 2.7, 0.6, small, 16, False, GRAY, PP_ALIGN.CENTER)
box(s, 0.6, 5.35, 12.1, 1.55, NAVY)
tb(s, 0.85, 5.4, 11.6, 1.45, [[("Idea clave: ", True, RGBColor(0xFF,0xD3,0x7A)), ("cada imagen es un punto en 64 dimensiones; parecido = cercano.", True, WHITE)],
    [("No hay variable objetivo: la etiqueta se guarda aparte y solo sirve para evaluar.", False, WHITE)]], 22, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 6.95, 12.1, 0.4, "Fuente: Alpaydin & Kaynak (1998), UCI Machine Learning Repository · versión de scikit-learn (load_digits)", 12, False, GRAY)

# 4 Qué es k-NN no supervisado
s = slide("k-NN no supervisado", "Andrés", G["Andrés"][0])
box(s, 0.6, 1.4, 12.1, 1.5, LIGHT)
tb(s, 0.85, 1.45, 11.6, 1.4, [[("Qué es: ", True, NAVY), ("guarda la base; ante una consulta devuelve las ", False, INK), ("k imágenes más cercanas", True, INK), (". No predice una clase.", False, INK)],
    [("Para qué: ", True, NAVY), ("buscar similares · recomendar · detectar atípicos", False, INK)],
    [("Cuándo: ", True, NAVY), ("«parecido» se mide con una distancia y la base no es gigante", False, INK)]], 20, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 3.05, 12, 0.5, "¿Por qué k-NN y no otra cosa?", 24, True, NAVY)
card(s, 0.6, 3.65, 5.95, 3.1, "¿Y K-Means?", ["Agrupa en grupos fijos y devuelve un grupo.", "Nosotros queremos las imágenes más parecidas a la mía."], GOLD, 20)
card(s, 6.75, 3.65, 5.95, 3.1, "¿Y un clasificador?", ["Necesita etiquetas y devuelve un número.", "Nosotros queremos ejemplos, y no usamos etiquetas."], RED, 20)

# 5 Cómo se evalúa
s = slide("¿Cómo se evalúa sin etiquetas?", "Andrés", G["Andrés"][1])
tb(s, 0.6, 1.25, 12, 1.2, [[("Precision@k", True, NAVY), (" = de los k vecinos que devuelve, ¿qué fracción es del mismo dígito que la consulta?", False, INK)], "(promedio sobre todas las consultas)"], 22)
tb(s, 0.6, 2.75, 6, 0.4, "Ejemplo (ilustrativo): consulta = un 7, k = 5", 18, True, GRAY)
for i, (d, ok) in enumerate([("7", 1), ("7", 1), ("7", 1), ("1", 0), ("7", 1)]):
    x = 0.6 + i*1.3; box(s, x, 3.25, 1.15, 1.15, RGBColor(0xDD,0xEE,0xDD) if ok else RGBColor(0xF6,0xDA,0xDA), GREEN if ok else RED)
    tb(s, x, 3.25, 1.15, 1.15, d, 44, True, GREEN if ok else RED, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 4.5, 7, 0.6, "4 de 5 correctos  →  Precision@5 = 80 %", 24, True, NAVY)
card(s, 8.0, 2.75, 4.7, 2.3, "Referencia: al azar", ["Hay 10 dígitos, así que devolver imágenes al azar daría ≈ 10 %."], GOLD, 20)
box(s, 0.6, 5.35, 12.1, 1.3, NAVY)
tb(s, 0.85, 5.35, 11.6, 1.3, [[("La etiqueta nunca entra a la búsqueda: ", True, RGBColor(0xFF,0xD3,0x7A)), ("el modelo solo ve píxeles. La etiqueta solo califica el resultado.", False, WHITE)]], 22, anchor=MSO_ANCHOR.MIDDLE)

# 6 Ejemplo a mano
s = slide("Ejemplo a mano: la distancia", "Víctor", G["Víctor"][0])
pts = [("A", 1, 1, "√8 = 2,83"), ("B", 2, 4, "√2 = 1,41"), ("C", 4, 3, "√1 = 1,00"), ("D", 6, 5, "√13 = 3,61"), ("E", 3, 1, "√4 = 2,00")]
tb(s, 0.6, 1.25, 6.2, 0.6, "Consulta  q = (3, 3)", 26, True, NAVY)
box(s, 0.6, 1.95, 6.2, 0.95, LIGHT); tb(s, 0.7, 1.95, 6.0, 0.95, "d(q, p) = √[ (q₁ − p₁)² + (q₂ − p₂)² ]", 24, True, INK, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
rows = len(pts)+1; tbl = s.shapes.add_table(rows, 4, Inches(0.6), Inches(3.1), Inches(6.2), Inches(3.0)).table
for j, h in enumerate(["Punto", "x", "y", "d a q"]): tbl.cell(0, j).text = h
for i, (n, x, y, d) in enumerate(sorted(pts, key=lambda p: float(p[3].split("=")[1].replace(",", ".").replace("√","")) ), 1):
    for j, v in enumerate([n, str(x), str(y), d]): tbl.cell(i, j).text = v
for i in range(rows):
    for j in range(4):
        c = tbl.cell(i, j); c.vertical_anchor = MSO_ANCHOR.MIDDLE
        for p in c.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r in p.runs: r.font.size = Pt(18); r.font.name = "Calibri"; r.font.bold = (i == 0 or i <= 3 and j == 3)
        c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xDD,0xEE,0xDD) if i <= 3 else WHITE)
        for p in c.text_frame.paragraphs:
            for r in p.runs: r.font.color.rgb = WHITE if i == 0 else INK
tb(s, 0.6, 6.55, 6.2, 0.5, "k = 3 → los más cercanos: C, B y E", 20, True, GREEN)
# plano cartesiano (imagen)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fg, ax = plt.subplots(figsize=(5.2, 4.7))
ax.set_xlim(0, 7); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.grid(alpha=.3)
for n, x, y, _ in pts:
    ax.scatter(x, y, s=170, color="#3B7A3B" if n in "CBE" else "#888888", zorder=3); ax.annotate(n, (x, y), (x+.15, y+.18), fontsize=16, fontweight="bold")
    ax.plot([3, x], [3, y], color="#3B7A3B" if n in "CBE" else "#BBBBBB", lw=1.5, ls="--", zorder=1)
ax.scatter(3, 3, s=260, color="#C07A00", marker="*", zorder=4); ax.annotate("q = (3, 3)", (3, 3), (1.45, 3.35), fontsize=15, fontweight="bold", color="#C07A00")
ax.set_xticks(range(8)); ax.set_yticks(range(7)); ax.tick_params(labelsize=13)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fg.savefig("plano_q.png", dpi=200, bbox_inches="tight"); plt.close(fg)
s.shapes.add_picture("plano_q.png", Inches(7.3), Inches(1.3), width=Inches(5.4))
tb(s, 7.3, 6.0, 5.4, 0.9, "Con los dígitos es igual, pero la suma tiene 64 términos (uno por píxel).", 16, True, GRAY)

# 7 Parámetros / hiperparámetros
s = slide("Parámetros, hiperparámetros y elección de k", "Víctor", G["Víctor"][1])
card(s, 0.6, 1.3, 5.5, 1.7, "Parámetros: ninguno", ["k-NN es «perezoso»: no aprende pesos; fit solo guarda la base."], NAVY, 18)
card(s, 0.6, 3.15, 5.5, 1.7, "Hiperparámetros (los fijamos nosotros)", ["k · métrica de distancia · algoritmo de búsqueda"], GOLD, 18)
box(s, 0.6, 5.0, 2.65, 1.75, RGBColor(0xF6,0xDA,0xDA)); tb(s, 0.7, 5.05, 2.45, 1.7, [[("k pequeño (1)", True, RED)], "Depende de una sola imagen, sensible al ruido: sobreajuste"], 16)
box(s, 3.45, 5.0, 2.65, 1.75, RGBColor(0xFF,0xEF,0xD0)); tb(s, 3.55, 5.05, 2.45, 1.7, [[("k grande (15–20)", True, GOLD)], "Mezcla dígitos distintos: subajuste"], 16)
s.shapes.add_picture(FIG+"precision_vs_k.png", Inches(6.6), Inches(1.25), width=Inches(5.9))
tb(s, 6.4, 5.5, 6.3, 1.7, [[("Elegimos k = 5 y distancia euclidiana", True, NAVY)], "Varios resultados con precisión alta (97,1 % en validación). Regularización: no aplica; lo que suaviza es subir k."], 17)

# 8 Preparación y partición
s = slide("Preparación y partición de los datos", "Walter", G["Walter"][0])
tb(s, 0.6, 1.25, 12, 0.5, "¿Escalamos los píxeles?  Precision@5 en validación cruzada", 22, True, NAVY)
for i, (n, v, c) in enumerate([("Sin escalar", 97.1, GREEN), ("MinMax", 97.0, GRAY), ("StandardScaler", 94.8, RED)]):
    y = 1.85 + i*0.72; tb(s, 0.6, y, 2.6, 0.6, n, 20, False, INK, anchor=MSO_ANCHOR.MIDDLE)
    w = 5.2*(v-90)/(98-90); b = box(s, 3.2, y+0.06, w, 0.5, c, shape=MSO_SHAPE.RECTANGLE); tb(s, 3.3+w, y, 1.6, 0.6, f"{v:.1f} %".replace(".", ","), 20, True, c, anchor=MSO_ANCHOR.MIDDLE)
box(s, 9.3, 1.85, 3.4, 2.1, LIGHT); tb(s, 9.45, 1.9, 3.1, 2.0, [[("No escalamos", True, GREEN)], "Los píxeles ya están en la misma escala (0–16). Estandarizar amplifica el ruido de los bordes."], 18)
tb(s, 0.6, 4.2, 12, 0.5, "Partición 80 / 20 (estratificada)", 22, True, NAVY)
box(s, 0.6, 4.8, 12.1, 0.8, RGBColor(0xDD,0xDD,0xDD), shape=MSO_SHAPE.RECTANGLE)
box(s, 0.6, 4.8, 9.7, 0.8, NAVY, shape=MSO_SHAPE.RECTANGLE); box(s, 10.3, 4.8, 2.4, 0.8, GOLD, shape=MSO_SHAPE.RECTANGLE)
tb(s, 0.6, 4.8, 9.7, 0.8, "1.437 imágenes = base del buscador (80 %)", 20, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 10.3, 4.8, 2.4, 0.8, "360 consultas (20 %)", 18, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 5.7, 9.7, 1.4, [[("Validación cruzada de 5 pliegues ", True, NAVY), ("sobre la base: escoge preprocesamiento, métrica y k.", False, INK)]], 18)
tb(s, 10.3, 5.7, 2.4, 1.4, [[("Se usan una sola vez, al final.", True, GOLD)]], 18)

# 9 Resultados
s = slide("Resultados", "Walter", G["Walter"][1])
box(s, 0.6, 1.3, 3.7, 2.15, NAVY); tb(s, 0.6, 1.35, 3.7, 1.2, "97,7 %", 56, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 0.7, 2.5, 3.5, 0.9, "Precision@5 en 360 consultas nuevas", 17, False, WHITE, PP_ALIGN.CENTER)
box(s, 0.6, 3.6, 3.7, 1.3, LIGHT); tb(s, 0.6, 3.6, 3.7, 0.8, "≈ 10 %", 38, True, GRAY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE); tb(s, 0.7, 4.35, 3.5, 0.5, "si fuera al azar", 16, False, GRAY, PP_ALIGN.CENTER)
tb(s, 0.6, 5.05, 3.8, 2.2, ["• 94,2 % de las consultas: los 5 vecinos correctos", "• Mejor: 7 (100 %) · Peor: 8 (88,6 %)", "• Un 8 delgado se parece a un 1"], 18)
s.shapes.add_picture(FIG+"fig1_vecinos.png", Inches(4.6), Inches(1.3), width=Inches(8.2))
tb(s, 4.6, 6.45, 8.2, 0.9, [[("Interpretación: ", True, NAVY), ("solo con píxeles, sin ver una etiqueta, el buscador encuentra el mismo dígito casi siempre. Fallo (rojo): un 8 estrecho.", False, INK)]], 16)

# 10 Cierre
s = prs.slides.add_slide(BLANK); s.notes_slide.notes_text_frame.text = G["Walter"][2]
box(s, 0, 0, 13.333, 7.5, NAVY, shape=MSO_SHAPE.RECTANGLE); box(s, 0.8, 2.3, 0.12, 2.0, GOLD, shape=MSO_SHAPE.RECTANGLE)
tb(s, 1.15, 2.1, 11.3, 2.4, ["Solo con píxeles y k-NN no supervisado,", "un buscador de dígitos recupera el mismo número", "el 97,7 % de las veces."], 36, True, WHITE)
tb(s, 1.15, 5.0, 11, 1, "¿Tienen preguntas?", 32, False, RGBColor(0xFF,0xD3,0x7A))
tb(s, 1.15, 6.4, 11, 0.6, "Referencias en el notebook · Alpaydin & Kaynak (1998), UCI · scikit-learn", 14, False, RGBColor(0xCF,0xDD,0xEC))

prs.save("../presentacion/Exposicion_kNN_no_supervisado.pptx")

# ----- docs/guiones.md -----
out = ["# Guiones de la exposición (≈ 12 min)\n", "Cada guion está también en las notas del orador de la presentación. Es para decirlo con sus palabras, no para leerlo.\n"]
for k, v in [("Rodrigo", G["Rodrigo"]), ("Andrés", G["Andrés"]), ("Víctor", G["Víctor"]), ("Walter", G["Walter"][:2])]:
    out.append(f"\n## {G_ROLES[k]}\n"); out += [f"{t}\n" for t in v]
out.append(f"\n## Cierre (30 s) · diap. 10 — propuesto: Walter\n\n{G['Walter'][2]}\n")
out.append("\n**Tiempo total estimado:** Rodrigo ≈ 2 min 0 s · Andrés ≈ 2 min 20 s · Víctor ≈ 3 min · Walter ≈ 3 min 10 s + cierre 20 s ≈ **11 min** (queda margen para preguntas).\n")
open("../docs/guiones.md", "w").write("\n".join(out))
