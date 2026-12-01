"""Construye presentacion/Exposicion_kNN_no_supervisado.pptx sobre la plantilla azul (Canva, 20 x 11,25 in).

Reutiliza de la plantilla los fondos, marcos y la imagen de portada; el contenido es el de las 10 diapositivas.
Las coordenadas se escriben en un lienzo de 13,333 x 7,5 in y se escalan x1,5 (K) al de la plantilla.
Para revisar el desborde con tipografías sustitutas: FONT_TEST="DejaVu Sans" python build_slides.py
"""
import os, copy
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from guiones import G, G_ROLES

K = 1.5
HEAD = os.environ.get("FONT_TEST") or "Mokoto"            # títulos (fuente de la plantilla)
BODY = os.environ.get("FONT_TEST") or "TT Chocolates"     # texto (fuente de la plantilla)
FIG = "../notebook/figuras/"
TPL = "../presentacion/plantilla_azul_IA.pptx"
OUT = "../presentacion/Exposicion_kNN_no_supervisado.pptx"

WHITE = RGBColor(255, 255, 255); CYAN = RGBColor(0x7F, 0xD4, 0xFF); GOLD = RGBColor(0xFF, 0xD3, 0x7A)
GREEN = RGBColor(0x6F, 0xE3, 0x9A); RED = RGBColor(0xFF, 0x6B, 0x6B); SOFT = RGBColor(0xCF, 0xDD, 0xF2)
NAVY = RGBColor(0x04, 0x14, 0x40); DEEP = RGBColor(0x0B, 0x2A, 0x63); WHITE_BG = RGBColor(255, 255, 255)

prs = Presentation(TPL)
tpl = list(prs.slides)

# ---------- utilidades ----------
def E(v): return Inches(v * K)

def fill_alpha(shape, rgb, alpha):
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb
    if alpha < 1:
        clr = shape.fill._xPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        a = etree.SubElement(clr, qn("a:alpha")); a.set("val", str(int(alpha * 100000)))

def box(s, x, y, w, h, rgb=WHITE, alpha=0.12, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    b = s.shapes.add_shape(shape, E(x), E(y), E(w), E(h)); fill_alpha(b, rgb, alpha)
    if line: b.line.color.rgb = line; b.line.width = Pt(1.5)
    else: b.line.fill.background()
    b.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: b.adjustments[0] = radius
    return b

def tb(s, x, y, w, h, text="", size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, head=False, spc=None, gap=5):
    t = s.shapes.add_textbox(E(x), E(y), E(w), E(h)); f = t.text_frame; f.word_wrap = True; f.vertical_anchor = anchor
    f.margin_left = f.margin_right = Inches(0.05); f.margin_top = f.margin_bottom = Inches(0.03)
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph(); p.alignment = align; p.space_after = Pt(gap * K)
        for seg in (ln if isinstance(ln, list) else [(ln, bold, color)]):
            r = p.add_run(); r.text = seg[0]; r.font.size = Pt(size * K); r.font.bold = seg[1]; r.font.color.rgb = seg[2]
            r.font.name = HEAD if head else BODY
            if spc: r._r.get_or_add_rPr().set("spc", str(spc))
    return t

def pic(s, path, x, y, w, pad=0.08):
    """Imagen sobre tarjeta blanca redondeada (las figuras del notebook tienen fondo blanco)."""
    iw, ih = Image.open(path).size; h = w * ih / iw
    box(s, x - pad, y - pad, w + 2 * pad, h + 2 * pad, WHITE_BG, 1.0, radius=0.03)
    s.shapes.add_picture(path, E(x), E(y), width=E(w))
    return h

def title(s, text, who=None, centered=False, y=0.3, size=28, x=0.9, w=11.5):
    tb(s, x, y, w, 0.85, text, size, False, WHITE, PP_ALIGN.CENTER if centered else PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE, head=True)
    if who: tb(s, 9.6 if centered else 10.3, y + (0.35 if centered else 0.05), 2.5, 0.4, who, 12, False, CYAN, PP_ALIGN.RIGHT, head=False)

def card(s, x, y, w, h, head, body, hc=CYAN, size=17, hs=None):
    box(s, x, y, w, h, WHITE, 0.12, line=RGBColor(0x8F, 0xB4, 0xE8)); box(s, x + 0.02, y + 0.15, 0.07, h - 0.3, hc, 1.0, shape=MSO_SHAPE.RECTANGLE)
    tb(s, x + 0.25, y + 0.12, w - 0.4, 0.55, head, hs or size + 3, True, hc)
    tb(s, x + 0.25, y + 0.72, w - 0.4, h - 0.8, body, size)

def prune(slide, keep):
    for sh in list(slide.shapes):
        if sh.name not in keep: sh._element.getparent().remove(sh._element)

# ---------- plan: diapositiva final <- diapositiva de la plantilla (conserva fondo y marco) ----------
PLAN = [  # (n.º de la plantilla, shapes a conservar)
    (1,  {"Group 2", "AutoShape 9", "AutoShape 10"}),   # 1 portada
    (3,  {"Freeform 2", "Freeform 3"}),                 # 2 problema (panel)
    (11, {"Freeform 2"}),                               # 3 datos
    (6,  {"Freeform 2", "Freeform 3"}),                 # 4 k-NN (panel)
    (12, {"Freeform 2", "Freeform 3"}),                 # 5 evaluación (marco HUD)
    (9,  {"Freeform 2"}),                               # 6 ejemplo a mano
    (4,  {"Freeform 2"}),                               # 7 parámetros
    (10, {"Freeform 2", "Freeform 3", "Freeform 4"}),   # 8 preparación (tarjetas de vidrio)
    (8,  {"Freeform 2"}),                               # 9 resultados
    (13, {"Group 2", "AutoShape 9", "AutoShape 10"}),   # 10 cierre
]
S = {}
spc_cover = None
for n, keep in PLAN:
    if n == 1:  # espaciado entre letras del subtítulo de la plantilla
        for sh in tpl[0].shapes:
            if sh.name == "TextBox 7": spc_cover = sh.text_frame.paragraphs[0].runs[0]._r.get_or_add_rPr().get("spc")
for i, (n, keep) in enumerate(PLAN, 1):
    prune(tpl[n - 1], keep); S[i] = tpl[n - 1]
used = {n for n, _ in PLAN}
sld = prs.slides._sldIdLst; ids = list(sld)
for n in range(1, len(tpl) + 1):
    if n not in used:
        prs.part.drop_rel(ids[n - 1].rId); sld.remove(ids[n - 1])
# reordenar sldIdLst según PLAN
cur = {}
for sid in list(sld):
    cur[prs.part.related_part(sid.rId)] = sid
order = [cur[S[i].part] for i in range(1, len(PLAN) + 1)]
for sid in list(sld): sld.remove(sid)
for sid in order: sld.append(sid)

def notes(i, text): S[i].notes_slide.notes_text_frame.text = text

# ===== 1 Portada =====
s = S[1]; notes(1, G["Rodrigo"][0])
tb(s, 0.6, 0.18, 12.1, 0.4, "UNIVERSIDAD DEL PACÍFICO · INGENIERÍA DE SISTEMAS · INTELIGENCIA ARTIFICIAL · PROF. WILMAN QUIÑONES", 11, False, SOFT, PP_ALIGN.CENTER)
s.shapes.add_picture("../notebook/logo_up.png", E(6.05), E(0.75), height=E(1.2))
tb(s, 0.6, 2.05, 12.1, 0.6, "Buscador de dígitos escritos a mano", 16, False, WHITE, PP_ALIGN.CENTER, head=True, spc=int(spc_cover) // 4 if spc_cover else None)
tb(s, 0.6, 2.55, 12.1, 1.3, "k-NN NO SUPERVISADO", 52, False, WHITE, PP_ALIGN.CENTER, head=True)
tb(s, 0.6, 6.5, 6.3, 0.6, ["Víctor Manuel Vera Angulo · Andrés Fernando Fernández Riascos"], 11, False, WHITE, PP_ALIGN.LEFT)
tb(s, 6.4, 6.5, 6.3, 0.6, ["Rodrigo Arturo Pérez Angulo · Walter David Estupiñán Castillo"], 11, False, WHITE, PP_ALIGN.RIGHT)

# ===== 2 El problema =====
s = S[2]; notes(2, G["Rodrigo"][1]); title(s, "El problema", "Rodrigo", True, y=0.75, size=30, x=0.9, w=11.5)
box(s, 1.0, 1.75, 11.3, 1.0, DEEP, 0.75, line=CYAN)
tb(s, 1.2, 1.75, 10.9, 1.0, "Dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?", 17, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
card(s, 1.0, 2.95, 3.6, 3.5, "¿Dónde se usa?", ["• Buscar por imagen", "• Leer formularios, cheques y códigos postales", "• Detectar escrituras raras"], CYAN, 16)
card(s, 4.85, 2.95, 3.6, 3.5, "¿Por qué es difícil?", ["• Cada persona escribe distinto", "• El mismo 3 tiene píxeles muy diferentes", "• No hay «respuesta correcta» que predecir"], GOLD, 16)
card(s, 8.7, 2.95, 3.6, 3.5, "¿Cómo lo identificamos?", ["• Buscamos un caso sin etiqueta: solo «lo parecido»", "• Comparamos 2 candidatos: fraude con tarjetas vs. dígitos", "• Elegimos dígitos: cada variable es un píxel y se ve el resultado"], GREEN, 14, hs=13)

# ===== 3 Los datos =====
s = S[3]; notes(3, G["Rodrigo"][2]); title(s, "Los datos", "Rodrigo")
h = pic(s, FIG + "ejemplos_digitos.png", 0.9, 1.3, 11.5)
for i, (big, small) in enumerate([("1.797", "imágenes de 8×8 píxeles"), ("64", "variables por imagen (píxeles)"), ("0 – 16", "intensidad de cada píxel"), ("10", "dígitos, ~180 de cada uno")]):
    x = 0.6 + i * 3.06; box(s, x, 3.75, 2.9, 1.4, WHITE, 0.12, line=RGBColor(0x8F, 0xB4, 0xE8))
    tb(s, x, 3.8, 2.9, 0.75, big, 30, False, CYAN, PP_ALIGN.CENTER, head=True); tb(s, x + 0.1, 4.55, 2.7, 0.6, small, 14, False, SOFT, PP_ALIGN.CENTER)
box(s, 0.6, 5.4, 12.1, 1.4, DEEP, 0.8, line=CYAN)
tb(s, 0.85, 5.4, 11.6, 1.4, [[("Idea clave: ", True, GOLD), ("cada imagen es un punto en 64 dimensiones; parecido = cercano.", True, WHITE)],
    [("No hay variable objetivo: la etiqueta se guarda aparte y solo sirve para evaluar.", False, WHITE)]], 18, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 6.95, 12.1, 0.4, "Fuente: Alpaydin & Kaynak (1998), UCI Machine Learning Repository · versión de scikit-learn (load_digits)", 10, False, SOFT)

# ===== 4 k-NN no supervisado =====
s = S[4]; notes(4, G["Andrés"][0]); title(s, "k-NN no supervisado", "Andrés", True, y=0.75, size=30)
box(s, 1.0, 1.7, 11.3, 1.75, DEEP, 0.7, line=CYAN)
tb(s, 1.25, 1.7, 10.8, 1.75, [[("Qué es: ", True, CYAN), ("guarda la base; ante una consulta devuelve las ", False, WHITE), ("k imágenes más cercanas", True, WHITE), (". No predice una clase.", False, WHITE)],
    [("Para qué: ", True, CYAN), ("buscar similares · recomendar · detectar atípicos", False, WHITE)],
    [("Cuándo: ", True, CYAN), ("«parecido» se mide con una distancia y la base no es gigante", False, WHITE)]], 15, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 1.0, 3.55, 11.3, 0.5, "¿Por qué k-NN y no otra cosa?", 19, True, CYAN)
card(s, 1.0, 4.1, 5.55, 2.35, "¿Y K-Means?", ["Agrupa en grupos fijos y devuelve un grupo.", "Nosotros queremos las imágenes más parecidas a la mía."], GOLD, 15)
card(s, 6.75, 4.1, 5.55, 2.35, "¿Y un clasificador?", ["Necesita etiquetas y devuelve un número.", "Nosotros queremos ejemplos, y no usamos etiquetas."], RED, 15)

# ===== 5 Cómo se evalúa =====
s = S[5]; notes(5, G["Andrés"][1]); title(s, "¿Cómo se evalúa?", "Andrés", True, y=0.85, size=28)
tb(s, 1.5, 1.7, 10.3, 0.85, [[("Precision@k", True, CYAN), (" = de los k vecinos que devuelve, ¿qué fracción es del mismo dígito que la consulta? (promedio sobre todas las consultas)", False, WHITE)]], 16)
tb(s, 1.5, 2.65, 6, 0.4, "Ejemplo (ilustrativo): consulta = un 7, k = 5", 14, True, SOFT)
for i, (d, ok) in enumerate([("7", 1), ("7", 1), ("7", 1), ("1", 0), ("7", 1)]):
    x = 1.5 + i * 1.12; c = GREEN if ok else RED
    box(s, x, 3.1, 1.0, 1.0, c, 0.22, line=c); tb(s, x, 3.1, 1.0, 1.0, d, 34, False, c, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, head=True)
tb(s, 1.5, 4.25, 6.5, 0.5, "4 de 5 correctos → Precision@5 = 80 %", 17, True, GOLD)
card(s, 7.7, 2.7, 4.0, 2.1, "Referencia: al azar", ["Hay 10 dígitos: devolver imágenes al azar daría ≈ 10 %."], GOLD, 14)
tb(s, 1.5, 5.15, 10.3, 0.85, [[("La etiqueta nunca entra a la búsqueda: ", True, GOLD), ("el modelo solo ve píxeles; la etiqueta solo califica el resultado.", False, WHITE)]], 15, align=PP_ALIGN.CENTER)

# ===== 6 Ejemplo a mano =====
s = S[6]; notes(6, G["Víctor"][0]); title(s, "Ejemplo a mano: la distancia", "Víctor")
pts = [("A", 1, 1, "√8 = 2,83"), ("B", 2, 4, "√2 = 1,41"), ("C", 4, 3, "√1 = 1,00"), ("D", 6, 5, "√13 = 3,61"), ("E", 3, 1, "√4 = 2,00")]
tb(s, 0.7, 1.25, 6.2, 0.55, "Consulta  q = (3, 3)", 21, True, CYAN)
box(s, 0.7, 1.9, 6.1, 0.9, DEEP, 0.8, line=CYAN); tb(s, 0.7, 1.9, 6.1, 0.9, "d(q, p) = √[ (q₁ − p₁)² + (q₂ − p₂)² ]", 19, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
rows = len(pts) + 1
gf = s.shapes.add_table(rows, 4, E(0.7), E(3.0), E(6.1), E(3.0)); tbl = gf.table
tblPr = gf._element.graphic.graphicData.tbl.tblPr; tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
sid = tblPr.find(qn("a:tableStyleId"))
if sid is not None: sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # «Sin estilo, sin cuadrícula»
for j, hd in enumerate(["Punto", "x", "y", "d a q"]): tbl.cell(0, j).text = hd
order_pts = sorted(pts, key=lambda p: float(p[3].split("=")[1].replace(",", ".")))
for i, (nme, x, y, d) in enumerate(order_pts, 1):
    for j, v in enumerate([nme, str(x), str(y), d]): tbl.cell(i, j).text = v
for i in range(rows):
    tbl.rows[i].height = E(3.0 / rows)
    for j in range(4):
        c = tbl.cell(i, j); c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.fill.solid(); c.fill.fore_color.rgb = RGBColor(0x1E, 0x5A, 0xA8) if i == 0 else (RGBColor(0x1F, 0x6B, 0x4A) if i <= 3 else RGBColor(0x14, 0x35, 0x7A))
        for p in c.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r in p.runs: r.font.size = Pt(15 * K); r.font.name = BODY; r.font.bold = (i == 0 or (i <= 3 and j == 3)); r.font.color.rgb = WHITE
tb(s, 0.7, 6.15, 6.1, 0.5, "k = 3 → los más cercanos: C, B y E", 16, True, GREEN)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fg, ax = plt.subplots(figsize=(5.2, 4.7)); ax.set_xlim(0, 7); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.grid(alpha=.3)
for nme, x, y, _ in pts:
    ok = nme in "CBE"
    ax.scatter(x, y, s=170, color="#3B7A3B" if ok else "#888888", zorder=3); ax.annotate(nme, (x, y), (x + .15, y + .18), fontsize=16, fontweight="bold")
    ax.plot([3, x], [3, y], color="#3B7A3B" if ok else "#BBBBBB", lw=1.5, ls="--", zorder=1)
ax.scatter(3, 3, s=260, color="#C07A00", marker="*", zorder=4); ax.annotate("q = (3, 3)", (3, 3), (1.45, 3.35), fontsize=15, fontweight="bold", color="#C07A00")
ax.set_xticks(range(8)); ax.set_yticks(range(7)); ax.tick_params(labelsize=13)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fg.savefig("plano_q.png", dpi=200, bbox_inches="tight"); plt.close(fg)
ph = pic(s, "plano_q.png", 7.4, 1.3, 5.2)
tb(s, 7.3, 1.3 + ph + 0.2, 5.4, 0.7, "Con los dígitos es igual, pero la suma tiene 64 términos (uno por píxel).", 13, True, SOFT)
os.remove("plano_q.png")

# ===== 7 Parámetros e hiperparámetros =====
s = S[7]; notes(7, G["Víctor"][1]); title(s, "Parámetros e hiperparámetros", "Víctor")
card(s, 0.7, 1.3, 5.4, 1.6, "Parámetros: ninguno", ["k-NN es «perezoso»: no aprende pesos; fit solo guarda la base."], CYAN, 14)
card(s, 0.7, 3.05, 5.4, 1.6, "Hiperparámetros", ["Los fijamos nosotros: k · métrica de distancia · algoritmo de búsqueda"], GOLD, 14)
box(s, 0.7, 4.85, 2.6, 1.95, RED, 0.2, line=RED); tb(s, 0.8, 4.9, 2.4, 1.9, [[("k pequeño (1)", True, RED)], "Depende de una sola imagen, sensible al ruido: sobreajuste"], 13)
box(s, 3.5, 4.85, 2.6, 1.95, GOLD, 0.2, line=GOLD); tb(s, 3.6, 4.9, 2.4, 1.9, [[("k grande (15–20)", True, GOLD)], "Mezcla dígitos distintos: subajuste"], 13)
ph = pic(s, FIG + "precision_vs_k.png", 6.6, 1.3, 5.9)
tb(s, 6.5, 1.3 + ph + 0.2, 6.1, 1.4, [[("Elegimos k = 5 y distancia euclidiana", True, CYAN)], "Varios resultados con precisión alta (97,1 % en validación). Regularización: no aplica; lo que suaviza es subir k."], 14)

# ===== 8 Preparación y partición (tarjetas de vidrio de la plantilla) =====
s = S[8]; notes(8, G["Walter"][0]); title(s, "Preparación y partición", "Walter", True, y=0.55, size=30)
for sh in s.shapes:   # redimensionar las dos tarjetas de vidrio de la plantilla
    if sh.name == "Freeform 3": sh.left, sh.top, sh.width, sh.height = E(0.6), E(1.7), E(5.95), E(5.0)
    if sh.name == "Freeform 4": sh.left, sh.top, sh.width, sh.height = E(6.75), E(1.7), E(5.95), E(5.0)
tb(s, 0.85, 1.8, 5.5, 0.55, "¿Escalamos los píxeles?", 17, True, NAVY, PP_ALIGN.CENTER, head=False)
tb(s, 0.85, 2.3, 5.5, 0.4, "Precision@5 en validación cruzada", 12, False, NAVY, PP_ALIGN.CENTER)
for i, (nme, v, c) in enumerate([("Sin escalar", 97.1, RGBColor(0x1F, 0x8A, 0x4C)), ("MinMax", 97.0, RGBColor(0x55, 0x66, 0x88)), ("StandardScaler", 94.8, RGBColor(0xC0, 0x2B, 0x2B))]):
    y = 2.85 + i * 0.62; tb(s, 0.85, y, 1.9, 0.5, nme, 12, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
    w = 2.0 * (v - 90) / 8; box(s, 2.8, y + 0.07, w, 0.38, c, 1.0, shape=MSO_SHAPE.RECTANGLE); tb(s, 2.85 + w, y, 1.1, 0.5, f"{v:.1f} %".replace(".", ","), 13, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.85, 4.8, 5.5, 1.8, [[("No escalamos. ", True, RGBColor(0x1F, 0x8A, 0x4C)), ("Los píxeles ya están en la misma escala (0–16); estandarizar amplifica el ruido de los bordes.", False, NAVY)]], 13)
tb(s, 7.0, 1.8, 5.5, 0.55, "Partición 80 / 20 (estratificada)", 17, True, NAVY, PP_ALIGN.CENTER)
box(s, 7.0, 2.6, 5.45, 0.95, RGBColor(0x1F, 0x4E, 0x9A), 1.0, shape=MSO_SHAPE.RECTANGLE); tb(s, 7.0, 2.6, 5.45, 0.95, "1.437 imágenes = base del buscador (80 %)", 14, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
box(s, 7.0, 3.65, 2.2, 0.8, RGBColor(0xB5, 0x6A, 0x00), 1.0, shape=MSO_SHAPE.RECTANGLE); tb(s, 7.0, 3.65, 2.2, 0.8, "360 consultas (20 %)", 12, True, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 9.3, 3.62, 3.2, 0.9, "Se usan una sola vez, al final.", 13, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 7.0, 4.75, 5.45, 1.8, [[("Validación cruzada de 5 pliegues ", True, NAVY), ("sobre la base: escoge preprocesamiento, métrica y k.", False, NAVY)]], 13)

# ===== 9 Resultados =====
s = S[9]; notes(9, G["Walter"][1]); title(s, "Resultados", "Walter")
box(s, 0.7, 1.3, 3.7, 2.1, DEEP, 0.85, line=CYAN); tb(s, 0.7, 1.35, 3.7, 1.2, "97,7 %", 40, False, CYAN, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, head=True)
tb(s, 0.8, 2.55, 3.5, 0.8, "Precision@5 en 360 consultas nuevas", 13, False, WHITE, PP_ALIGN.CENTER)
box(s, 0.7, 3.55, 3.7, 1.25, WHITE, 0.12, line=RGBColor(0x8F, 0xB4, 0xE8)); tb(s, 0.7, 3.55, 3.7, 0.8, "≈ 10 %", 28, False, SOFT, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, head=True); tb(s, 0.8, 4.3, 3.5, 0.45, "si fuera al azar", 13, False, SOFT, PP_ALIGN.CENTER)
tb(s, 0.7, 5.0, 3.8, 2.3, ["• 94,2 % de las consultas: los 5 vecinos correctos", "• Mejor: 7 (100 %) · Peor: 8 (88,6 %)", "• Un 8 delgado se parece a un 1"], 14)
ph = pic(s, FIG + "fig1_vecinos.png", 4.85, 1.3, 7.75)
tb(s, 4.75, 1.3 + ph + 0.2, 7.95, 1.0, [[("Interpretación: ", True, CYAN), ("solo con píxeles, sin ver una etiqueta, el buscador encuentra el mismo dígito casi siempre. Fallo (rojo): un 8 estrecho.", False, WHITE)]], 13)

# ===== 10 Cierre =====
s = S[10]; notes(10, G["Walter"][2])
tb(s, 1.2, 0.85, 10.9, 1.2, "Solo con píxeles y k-NN no supervisado, un buscador de dígitos recupera el mismo número el 97,7 % de las veces.", 19, False, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 0.6, 2.1, 12.1, 1.3, "¿PREGUNTAS?", 56, False, WHITE, PP_ALIGN.CENTER, head=True)
tb(s, 1.0, 6.45, 11.3, 0.5, "Referencias en el notebook · Alpaydin & Kaynak (1998), UCI · scikit-learn", 11, False, WHITE, PP_ALIGN.CENTER)

prs.save(OUT)

# ----- docs/guiones.md -----
out = ["# Guiones de la exposición (≈ 12 min)\n", "Cada guion está también en las notas del orador de la presentación. Es para decirlo con sus palabras, no para leerlo.\n"]
for k, v in [("Rodrigo", G["Rodrigo"]), ("Andrés", G["Andrés"]), ("Víctor", G["Víctor"]), ("Walter", G["Walter"][:2])]:
    out.append(f"\n## {G_ROLES[k]}\n"); out += [f"{t}\n" for t in v]
out.append(f"\n## Cierre (30 s) · diap. 10 — propuesto: Walter\n\n{G['Walter'][2]}\n")
out.append("\n**Tiempo total estimado:** Rodrigo ≈ 2 min 0 s · Andrés ≈ 2 min 20 s · Víctor ≈ 3 min · Walter ≈ 3 min 10 s + cierre 20 s ≈ **11 min** (queda margen para preguntas).\n")
open("../docs/guiones.md", "w").write("\n".join(out))
