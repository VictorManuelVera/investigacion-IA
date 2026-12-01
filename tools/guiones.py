"""Guiones de la exposición. Fuente única para:
  - las notas del orador de la presentación (build_slides.py usa G)
  - docs/guiones.md (escribir_guiones())
Texto hablado: cifras con coma decimal; ritmo de referencia 140 palabras por minuto.
"""
import re

WPM = 140

# ---------------------------------------------------------------- texto hablado por diapositiva
G = {}
G["Rodrigo"] = [
# diap. 1
"""Buenas tardes, profesor, buenas tardes a todos. Somos Víctor, Andrés, Walter y yo, Rodrigo, y vamos a presentarles un buscador de dígitos escritos a mano construido con k vecinos más cercanos, en su variante no supervisada. En los próximos minutos vamos a responder una sola pregunta: ¿cómo puede una máquina encontrar imágenes parecidas sin que nadie le diga qué número es cada una?""",
# diap. 2
"""Esa es la pregunta que ven en pantalla, y es un problema real. Cuando uno busca por imagen, cuando un banco lee el código postal de un sobre o el monto escrito a mano en un cheque, o cuando un sistema tiene que avisar que una escritura es rara y debe revisarla una persona, lo primero que hace falta es medir qué tan parecida es una imagen a otra.

¿Y por qué es difícil? Porque cada persona escribe distinto. Dos treses escritos por personas diferentes casi no comparten píxeles exactos, y aun así para nosotros son el mismo número. Además, aquí no hay una respuesta correcta que predecir: no le pedimos a la máquina que diga «esto es un 3», le pedimos que nos muestre las cinco imágenes más parecidas.

¿Cómo identificamos el problema? Buscamos un caso donde no hubiera etiqueta y lo importante fuera «lo parecido». Comparamos dos candidatos: detección de fraude con tarjetas y dígitos escritos a mano. El fraude tiene variables anónimas y obliga a explicar desbalance, umbrales y varias métricas. Los dígitos tienen una variable por píxel, una sola métrica y un resultado que se ve en pantalla. Elegimos los dígitos.""",
# diap. 3
"""Los datos vienen del repositorio de la Universidad de California en Irvine, el UCI Machine Learning Repository: Optical Recognition of Handwritten Digits, de Alpaydin y Kaynak, de 1998. Usamos la versión que trae scikit-learn: 1.797 imágenes, que son el conjunto de prueba original, escrito por 13 personas.

Cada imagen mide 8 por 8 píxeles, o sea 64 variables, y cada píxel es un número entero de 0 a 16: cuántos puntos de un bloque de 4 por 4 estaban encendidos en el escaneo original. Revisamos la calidad: cero valores faltantes, cero duplicados, y entre 174 y 183 imágenes de cada dígito, es decir, balanceado.

Y aquí está la idea más importante de toda la exposición: cada imagen es un punto en un espacio de 64 dimensiones, y parecido significa cercanía. No hay variable objetivo. La etiqueta, qué número es, la guardamos aparte y solo la usaremos al final para calificar. Con esto le paso la palabra a Andrés, que explica el modelo.""",
]
G["Andrés"] = [
# diap. 4
"""Gracias, Rodrigo. ¿Qué es k-NN no supervisado? El modelo no «aprende» nada en el sentido clásico: solo guarda la base completa de imágenes. Cuando llega una consulta, calcula la distancia entre esa imagen y todas las guardadas, y devuelve las k más cercanas. No predice una clase; devuelve ejemplos. Lo llamamos no supervisado porque nunca le entregamos la etiqueta: la distancia es lo único que usa.

Por eso sirve para tres cosas: buscar elementos similares, recomendar —si te interesó este, te muestro los parecidos— y detectar atípicos, porque una imagen cuyos vecinos están muy lejos es una imagen rara. Se usa cuando «parecido» se puede medir con una distancia y la base no es gigantesca, porque cada consulta se compara contra todo lo guardado.

Ahora, ¿por qué k-NN y no otras opciones? K-Means agrupa en grupos fijos y devuelve un grupo, no las imágenes más parecidas a la mía: dos imágenes casi iguales que caen a lados distintos de la frontera entre grupos quedan separadas. Y un clasificador necesita etiquetas y devuelve un número; nosotros queremos ejemplos, y además queremos comprobar qué tan bien funciona sin usar etiquetas.""",
# diap. 5
"""¿Cómo sabemos si el buscador funciona si no hay una respuesta que predecir? Usamos Precision@k: de los k vecinos que devuelve, qué fracción es del mismo dígito que la consulta, promediado sobre todas las consultas.

Un ejemplo ilustrativo: la consulta es un 7, k es 5, y los vecinos son 7, 7, 7, 1 y 7. Cuatro de cinco son correctos: Precision@5 de 80 por ciento. Si el buscador devolviera imágenes al azar, como hay diez dígitos acertaría cerca del 10 por ciento; ese es el piso con el que vamos a comparar.

Y recuerden esto: la etiqueta nunca entra a la búsqueda. El modelo solo ve píxeles; la etiqueta solo califica el resultado, igual que un examen que se corrige después de entregarlo. Le paso la palabra a Víctor, que va a mostrar cómo se calcula una distancia.""",
]
G["Víctor"] = [
# diap. 6
"""Gracias, Andrés. Voy a mostrar el cálculo con un ejemplo pequeño, en dos dimensiones, para que se vea a mano. Tenemos una consulta q igual a (3, 3) y cinco puntos: A, B, C, D y E. La distancia euclidiana es la raíz cuadrada de la suma de las diferencias al cuadrado; es el teorema de Pitágoras.

Para C, que es (4, 3): la diferencia en x es 1 y en y es 0; uno al cuadrado más cero, raíz de 1, distancia 1. Para B, que es (2, 4): menos 1 y 1, uno más uno, raíz de 2, o sea 1,41. Para E, que es (3, 1): cero y menos 2, raíz de 4, distancia 2. A queda a 2,83 y D a 3,61.

Ordenamos de menor a mayor y, con k igual a 3, los vecinos son C, B y E. Eso es todo el algoritmo. Con los dígitos hacemos exactamente lo mismo, pero en vez de dos coordenadas hay 64, una por píxel: se suman 64 diferencias al cuadrado y se saca la raíz.""",
# diap. 7
"""Ahora, ¿qué se ajusta en este modelo? Parámetros, ninguno: k-NN es perezoso, no aprende pesos; fit solo guarda la base. Lo que sí tenemos son hiperparámetros, que fijamos nosotros: k, la métrica de distancia y el algoritmo de búsqueda. Para escogerlos usamos validación cruzada sobre la base, nunca sobre las consultas de prueba. De las métricas, Manhattan suma diferencias absolutas, coseno compara ángulos entre vectores, y la euclidiana mide la distancia en línea recta, la de Pitágoras.

En el gráfico está la precisión según k para tres métricas. Con k igual a 1 la precisión es la más alta, 98,5 por ciento, pero depende de una sola imagen: si esa imagen es ruidosa o rara, el resultado falla. Eso es sobreajuste. En el otro extremo, con k de 15 o 20, entran vecinos de otros dígitos y la precisión cae a 93 y a 91: eso es subajuste.

Elegimos k igual a 5 con distancia euclidiana: 97,1 por ciento en validación y, además, cinco resultados, que es lo que necesita un buscador. Una aclaración: regularización no aplica porque no hay pesos que penalizar; lo que suaviza el resultado es subir k. Le paso la palabra a Walter con la preparación y los resultados.""",
]
G["Walter"] = [
# diap. 8
"""Gracias, Víctor. Antes de buscar hay que decidir cómo preparar los datos. Probamos tres opciones con validación cruzada de cinco pliegues: sin escalar, 97,1 por ciento; MinMax, 97,0; y StandardScaler, 94,8. Decidimos no escalar. La razón: todos los píxeles ya están en la misma escala, de 0 a 16, así que ninguna variable domina a las demás. Estandarizar le da el mismo peso a píxeles de los bordes que casi nunca se encienden, y como lo que varían es ruido, el ruido se amplifica. Es una buena lección: escalar no siempre ayuda.

Después, la partición. Dividimos 80 y 20, estratificada por dígito, para que ambos grupos conserven la misma proporción. El 80 por ciento, 1.437 imágenes, es la base del buscador, y sobre ella hicimos la validación cruzada para escoger la métrica y k. El 20 por ciento, 360 imágenes, son consultas nuevas que el modelo no vio y que usamos una sola vez, al final. Así la nota final no está inflada por haber ajustado decisiones mirando esas imágenes.""",
# diap. 9
"""Y llegamos a los resultados. Con las 360 consultas nuevas, Precision@5 fue 97,7 por ciento, frente a cerca de 10 por ciento que daría el azar. En el 94,2 por ciento de las consultas, los cinco vecinos fueron del mismo dígito.

En la figura se ve cómo funciona. En la primera fila, una consulta con un 3 trae cinco treses; en la segunda, un 7 trae cinco sietes, con distancias cortas, de 13 a 18. La tercera fila es el fallo: un 8 estrecho cuyos cinco vecinos son unos, y fíjense que las distancias son mucho mayores, de 26 a 29: el buscador estaba menos seguro, y la distancia lo delata. A 8 por 8 píxeles, un 8 delgado se parece a un 1. De hecho el 8 es el dígito más difícil, con 88,6 por ciento, y el 7 es perfecto, con 100.

Para saber qué tan firme es ese 97,7: con 360 consultas, el intervalo de confianza del 95 por ciento va de 96,4 a 98,7. Y una advertencia honesta: los datos no indican quién escribió cada imagen, así que la base y las consultas pueden compartir escritores; con personas totalmente nuevas esperaríamos un resultado algo menor.

Interpretación: solo con píxeles, sin ver una sola etiqueta, el buscador encuentra el mismo dígito casi siempre, y cuando se equivoca, suele ser en imágenes que de verdad se parecen a otro número.""",
# diap. 10 (cierre)
"""En conclusión: con solo píxeles y k-NN no supervisado, un buscador de dígitos recupera imágenes del mismo número el 97,7 por ciento de las veces, y la distancia le permite saber cuándo está menos seguro. Todo el código está en el notebook ejecutado. Muchas gracias. ¿Tienen preguntas?""",
]

# ---------------------------------------------------------------- material de apoyo por persona (solo docs/guiones.md)
ROLES = {
    "Rodrigo": ("Rodrigo Arturo Pérez Angulo", "diapositivas 1 a 3", "Plantear el problema real y los datos; dejar clara la idea «imagen = punto en 64 dimensiones»."),
    "Andrés": ("Andrés Fernando Fernández Riascos", "diapositivas 4 y 5", "Explicar qué es el modelo, por qué este y no otro, y cómo se mide si funciona sin etiquetas."),
    "Víctor": ("Víctor Manuel Vera Angulo", "diapositivas 6 y 7", "Mostrar la matemática con un ejemplo a mano y explicar hiperparámetros, sobreajuste y subajuste."),
    "Walter": ("Walter David Estupiñán Castillo", "diapositivas 8 y 9 (y cierre, diapositiva 10)", "Defender las decisiones del proceso y presentar e interpretar los resultados."),
}
PANTALLA = {  # qué señalar en pantalla, por diapositiva
    1: "Mostrar la portada sin leerla.",
    2: "Señalar la pregunta del recuadro azul y recorrer las tres tarjetas de izquierda a derecha.",
    3: "Señalar la tira de dígitos, las cuatro cifras (1.797, 64, 0–16, 10) y el recuadro «Idea clave».",
    4: "Leer solo «Qué es / Para qué / Cuándo»; las dos tarjetas de abajo se explican de palabra.",
    5: "Señalar la fila 7, 7, 7, 1, 7 (el 1 en rojo) y la tarjeta «Referencia: al azar».",
    6: "Señalar en el plano los puntos C, B y E (en cian) y la tabla ordenada por distancia.",
    7: "Señalar en el gráfico los puntos de k = 1, k = 5 y k = 20 sobre la línea cian.",
    8: "Señalar las tres barras (la azul fuerte es la elegida) y después el bloque 80 % / 20 %.",
    9: "Señalar «97,7 %» y recorrer la figura fila por fila; detenerse en la fila roja (el 8).",
    10: "Dejar la diapositiva de cierre abierta durante las preguntas.",
}
MEMORIZAR = {
    "Rodrigo": [("Dataset", "Optical Recognition of Handwritten Digits (UCI; Alpaydin y Kaynak, 1998), versión de scikit-learn"),
                ("Tamaño", "1.797 imágenes · 8×8 = 64 variables · píxeles de 0 a 16 · 10 dígitos (174–183 de cada uno)"),
                ("Origen", "Formularios procesados con programas del NIST (32×32 → bloques de 4×4). El dataset completo tiene 43 escritores; las 1.797 imágenes de scikit-learn son el conjunto de prueba original, de 13 escritores"),
                ("Calidad", "0 faltantes · 0 duplicados · 3 píxeles siempre en 0 y 12 de varianza casi nula (se dejan: no cambian la distancia)"),
                ("Variable objetivo", "No hay. La etiqueta se guarda aparte y solo evalúa")],
    "Andrés": [("Definición", "Guarda la base; ante una consulta devuelve los k vecinos más cercanos; no predice clase"),
               ("Implementación", "sklearn.neighbors.NearestNeighbors y su método kneighbors() (no KNeighborsClassifier)"),
               ("Precision@k", "De los k vecinos, fracción con el mismo dígito que la consulta; promedio sobre las consultas"),
               ("Piso del azar", "≈ 10 % (hay 10 dígitos)")],
    "Víctor": [("Ejemplo a mano", "q = (3, 3): C = 1,00 · B = 1,41 · E = 2,00 · A = 2,83 · D = 3,61 → con k = 3: C, B, E"),
               ("Fórmula", "d(q, p) = √[Σ (qᵢ − pᵢ)²]; con los dígitos, 64 términos"),
               ("Curva de k (euclidiana, CV)", "k=1: 98,5 % · k=3: 97,9 % · k=5: 97,1 % · k=10: 94,9 % · k=15: 92,9 % · k=20: 91,1 %"),
               ("Métricas con k = 5", "Euclidiana 97,1 % · coseno 96,8 % · Manhattan 96,1 %"),
               ("Hiperparámetros", "k, métrica, algoritmo. Parámetros: ninguno. Regularización: no aplica")],
    "Walter": [("Escalado (CV, P@5)", "Sin escalar 97,1 % · MinMax 97,0 % · StandardScaler 94,8 %"),
               ("Partición", "80/20 estratificada, random_state = 42: 1.437 base · 360 consultas. CV de 5 pliegues solo sobre la base"),
               ("Resultado final", "P@5 = 97,7 % (IC 95 %: 96,4–98,7 %) · P@1 = 98,6 % · P@3 = 98,2 % · P@10 = 96,0 %"),
               ("Distribución", "94,2 % de las consultas con los 5 vecinos correctos · 98,3 % con al menos 3 de 5"),
               ("Por dígito", "Mejor: 7 (100 %), luego 3 y 5 (99,5 %) · peor: 8 (88,6 %), luego 9 (96,1 %)"),
               ("Error típico", "Un 8 estrecho con vecinos «1»: 14 de los 42 vecinos equivocados")],
}
PREGUNTAS = {
    "Rodrigo": [("¿Por qué es no supervisado si al final usan las etiquetas?", "La búsqueda solo usa los 64 píxeles. La etiqueta se usa después, únicamente para calificar si los vecinos son del mismo dígito."),
                ("¿De dónde salen los datos?", "Del UCI Machine Learning Repository (Alpaydin y Kaynak, 1998), vía scikit-learn: 1.797 imágenes de 8×8 del conjunto de prueba original (13 escritores)."),
                ("¿Por qué descartaron el fraude con tarjetas?", "Sus 28 variables son anónimas y exige explicar desbalance, umbral, recall y F2; los dígitos son más claros: una variable por píxel y una métrica.")],
    "Andrés": [("¿Por qué no K-Means?", "K-Means devuelve un grupo; aquí se quieren las imágenes individuales más parecidas, y dos imágenes casi iguales pueden caer en grupos distintos."),
               ("¿Por qué no KNeighborsClassifier?", "Necesita etiquetas y devuelve una clase. Aquí se devuelven vecinos con NearestNeighbors."),
               ("¿Por qué Precision@k y no exactitud?", "No hay clase que predecir. Se mide qué fracción de lo devuelto es relevante (mismo dígito); recall@5 no sirve porque hay ≈ 143 relevantes por dígito en la base y solo se devuelven 5.")],
    "Víctor": [("¿Por qué k = 5 si k = 1 tiene más precisión?", "k = 1 depende de una sola imagen (sobreajuste) y devuelve un solo resultado; k = 5 conserva 97,1 % y entrega cinco."),
               ("¿Hay regularización?", "No aplica: no hay pesos. Lo que suaviza es subir k."),
               ("¿Qué es la maldición de la dimensionalidad?", "Al crecer las dimensiones, las distancias se parecen entre sí y «cercano» pierde sentido; con datos al azar de 64 dimensiones el contraste entre el vecino más cercano y el más lejano casi desaparece (0,62), pero los dígitos reales, que tienen estructura, conservan un contraste claro (3,13)."),
               ("¿Por qué euclidiana?", "Fue la mejor en validación con k = 5 (97,1 % contra 96,8 % del coseno y 96,1 % de Manhattan).")],
    "Walter": [("¿Por qué no escalaron?", "Los píxeles ya están en 0–16; estandarizar amplifica el ruido de los bordes (94,8 % contra 97,1 %)."),
               ("¿Cómo evitaron la fuga de datos?", "Las 360 consultas se separaron antes de decidir nada y se usaron una sola vez; las decisiones salieron de validación cruzada sobre la base."),
               ("¿Qué tan confiable es el 97,7 %?", "Con 360 consultas, el intervalo de confianza del 95 % (bootstrap) es de 96,4 a 98,7 %. Una limitación: base y consultas pueden compartir escritores, así que con escritores nuevos podría ser algo menor."),
               ("¿Qué pasa con el 8?", "Es el dígito más difícil (88,6 %): un 8 estrecho se parece a un 1 a 8×8 píxeles; en la figura sus vecinos están más lejos (26–29 frente a 13–18), señal de menor confianza.")],
}
TIPS = [
    "No leer la diapositiva: la diapositiva se señala, el guion se dice con palabras propias. Si se pierden, vuelvan a la cifra clave de su tabla.",
    "Hablar a unas 140 palabras por minuto; hacer una pausa de un segundo antes de cada cifra importante.",
    "Cada relevo tiene una frase de enganche («Le paso la palabra a …») y quien recibe empieza con «Gracias, …».",
    "Ensayen una vez completo con cronómetro. Si pasan de 13 minutos, apliquen el plan de recorte de abajo.",
    "Si preguntan algo fuera de su parte, remitan a quien corresponda («eso lo explica mejor Víctor») sin improvisar cifras.",
]
RECORTE = [
    "Diap. 2 (Rodrigo): omitir el ejemplo del cheque y dejar «buscar por imagen» y «detectar escrituras raras» (−20 s).",
    "Diap. 4 (Andrés): explicar solo K-Means o solo el clasificador, no ambos (−25 s).",
    "Diap. 7 (Víctor): omitir la aclaración de regularización; solo si preguntan (−15 s).",
    "Diap. 8 (Walter): decir solo las cifras de «sin escalar» y «StandardScaler» (−15 s).",
]
CHECKLIST = [
    "Notebook ejecutado de arriba abajo (no se corre en vivo) y con el logo visible; abrirlo en Colab una vez antes de exponer.",
    "Presentación abierta en el computador de la exposición: comprobar que las fuentes Mokoto y TT Chocolates se vean (si no, avisar).",
    "Copia de la presentación en PDF o en USB como respaldo.",
    "Cada uno tiene a mano su tabla «Cifras que debe saber de memoria».",
    "Definido quién da el cierre (propuesto: Walter) y quién responde cada tema.",
]

# ---------------------------------------------------------------- utilidades
def palabras(t): return len(re.findall(r"\S+", t))
def mmss(seg): return f"{int(seg // 60)} min {int(round(seg % 60)):02d} s"
def tiempo(textos): return sum(palabras(t) for t in textos) / WPM * 60

SLIDES = {"Rodrigo": [1, 2, 3], "Andrés": [4, 5], "Víctor": [6, 7], "Walter": [8, 9, 10]}
TITULOS = {1: "Portada", 2: "El problema", 3: "Los datos", 4: "k-NN no supervisado", 5: "¿Cómo se evalúa?", 6: "Ejemplo a mano: la distancia",
           7: "Parámetros e hiperparámetros", 8: "Preparación y partición", 9: "Resultados", 10: "Cierre"}

def escribir_guiones(ruta):
    tot = {k: tiempo(G[k]) for k in G}; total = sum(tot.values())
    o = ["# Guiones de la exposición", "",
         "Exposición de 10 a 15 minutos, cuatro personas, 10 diapositivas. Estos guiones también están en las notas del orador de la presentación (`presentacion/Exposicion_kNN_no_supervisado.pptx`). Son para decirlos con palabras propias, no para leerlos.", "",
         "## Cronograma", "", "| Quién | Diapositivas | Tiempo estimado | Palabras |", "|---|---|---|---|"]
    for k in G:
        o.append(f"| {ROLES[k][0]} | {ROLES[k][1]} | {mmss(tot[k])} | {sum(palabras(t) for t in G[k])} |")
    o += [f"| **Total** | 10 | **{mmss(total)}** | {sum(sum(palabras(t) for t in G[k]) for k in G)} |", "",
          f"El tiempo sale de contar palabras a {WPM} por minuto. Con la pausa de cada relevo (≈ 5 s) el total queda alrededor de {mmss(total + 20)}, dentro de lo pedido (10 a 15 minutos).", "",
          "## Reglas del grupo", ""] + [f"- {t}" for t in TIPS] + [""]
    for k in G:
        nombre, diaps, obj = ROLES[k]
        o += [f"## {nombre} · {diaps}", "", f"**Objetivo de tu parte:** {obj}", "", f"**Tu tiempo:** {mmss(tot[k])} ({sum(palabras(t) for t in G[k])} palabras).", ""]
        for n, texto in zip(SLIDES[k], G[k]):
            o += [f"### Diapositiva {n} · {TITULOS[n]} ({mmss(tiempo([texto]))})", "", f"**En pantalla:** {PANTALLA[n]}", ""]
            o += [f"> {p}" if p.strip() else ">" for p in texto.split("\n")] + [""]
        o += ["### Cifras que debes saber de memoria", "", "| Tema | Dato |", "|---|---|"] + [f"| {a} | {b} |" for a, b in MEMORIZAR[k]] + [""]
        o += ["### Si te preguntan", ""] + [f"- **{q}** {r}" for q, r in PREGUNTAS[k]] + [""]
    o += ["## Plan de recorte (si van pasados de tiempo)", ""] + [f"- {t}" for t in RECORTE] + ["", "## Lista antes de exponer", ""] + [f"- [ ] {t}" for t in CHECKLIST] + [""]
    open(ruta, "w", encoding="utf-8").write("\n".join(o))
    return tot, total

if __name__ == "__main__":
    t, T = escribir_guiones("../docs/guiones.md"); print({k: mmss(v) for k, v in t.items()}, mmss(T))
