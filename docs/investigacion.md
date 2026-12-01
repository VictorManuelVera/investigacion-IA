---
title: "k-NN no supervisado aplicado a la búsqueda de dígitos escritos a mano"
subtitle: "Investigación de soporte para la exposición de Inteligencia Artificial"
author: "Víctor Manuel Vera Angulo · Andrés Fernando Fernández Riascos · Rodrigo Arturo Pérez Angulo · Walter David Estupiñán Castillo"
date: "Universidad del Pacífico · Ingeniería de Sistemas · Prof. Wilman Quiñones · diciembre de 2026"
lang: es
---

# Resumen

Este documento sustenta la exposición «Buscador de dígitos escritos a mano con k-NN no supervisado». Se construye un buscador que, dada una imagen de un dígito, devuelve las cinco imágenes más parecidas de una base, usando **solo los 64 píxeles** de cada imagen; el número real (la etiqueta) **no interviene en la búsqueda** y se usa únicamente al final para calificar el resultado. Los datos son el conjunto *Optical Recognition of Handwritten Digits* (Alpaydin y Kaynak, 1998), en la versión de scikit-learn (1.797 imágenes de 8×8 píxeles). Las decisiones de preparación, métrica de distancia y número de vecinos se tomaron con validación cruzada de 5 pliegues sobre una base de 1.437 imágenes, y el desempeño final se midió una sola vez con 360 consultas nuevas. El buscador obtuvo una **Precision@5 de 97,7 %** (intervalo de confianza del 95 %: 96,4 % a 98,7 %), frente a cerca de 10 % que daría el azar. El dígito más difícil fue el 8 (88,6 %), cuyo error típico es un 8 estrecho que se parece a un 1. Se discuten además la matemática del modelo, la maldición de la dimensionalidad, el costo computacional, las limitaciones del experimento y alternativas para bases grandes.

**Palabras clave:** k vecinos más cercanos, aprendizaje no supervisado, búsqueda por similitud, distancia euclidiana, validación cruzada, Precision@k, dígitos manuscritos.

# 1. Planteamiento del problema

## 1.1 Pregunta guía

> Dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?

## 1.2 Por qué es un problema real

Medir qué tan parecida es una imagen a otra es el primer paso de varias tareas cotidianas:

- **Búsqueda por imagen:** dado un ejemplo, recuperar los más parecidos de una colección.
- **Lectura de formularios, cheques y códigos postales:** los dígitos manuscritos deben compararse con ejemplos conocidos.
- **Detección de escrituras raras:** una imagen cuyo vecino más cercano está muy lejos es candidata a revisión humana.

La dificultad central es la **variabilidad de la escritura**: dos personas escriben el mismo número con trazos distintos, de modo que casi no comparten píxeles exactos y, aun así, el resultado debe considerarlos parecidos. Además, en este planteamiento **no hay respuesta correcta que predecir**: no se le pide a la máquina «esto es un 3», sino «muéstrame las cinco imágenes más parecidas a esta».

## 1.3 Cómo se identificó el problema

Se partió de un criterio: buscar un caso en que no existiera etiqueta que predecir y lo importante fuera «lo parecido». Se evaluaron dos candidatos:

| Criterio | Detección de fraude con tarjetas | Dígitos escritos a mano (elegido) |
|---|---|---|
| Significado de las variables | 28 variables anónimas | Cada variable es un píxel |
| Conceptos adicionales que habría que explicar | Desbalance de clases, umbral, recall, F2 | Ninguno: una sola métrica (Precision@k) |
| Resultado visible | Tabla de métricas | Se ve la consulta y sus vecinos en pantalla |
| Disponibilidad de datos | Descarga externa | Incluido en scikit-learn |

Se escogió el segundo por ser más simple de explicar, más corto de evaluar y más didáctico. Los datos se pueden cargar con `from sklearn.datasets import load_digits`.

## 1.4 Objetivos

**General.** Construir un buscador de dígitos manuscritos similares con k-NN no supervisado y evaluar qué tan bien recupera imágenes del mismo número usando solo los píxeles.

**Específicos.**

1. Explorar y verificar la calidad del conjunto de datos (faltantes, duplicados, balance y rango).
2. Escoger con validación cruzada el preprocesamiento, la métrica de distancia y el valor de *k*.
3. Medir el desempeño final con consultas nuevas usando *Precision@k*.
4. Interpretar los resultados: qué dígitos se confunden y cuáles imágenes son atípicas.

## 1.5 Hipótesis de trabajo

| N.º | Hipótesis | Cómo se pone a prueba |
|---|---|---|
| H1 | La distancia entre píxeles basta para que los vecinos sean del mismo dígito mucho más a menudo que por azar (≈ 10 %) | Precision@5 en consultas nuevas |
| H2 | Como los píxeles ya comparten escala, escalarlos no ayuda y estandarizarlos puede perjudicar | Validación cruzada: sin escalar, MinMax, StandardScaler |
| H3 | Un *k* pequeño depende del ruido y un *k* grande mezcla dígitos: existe un punto medio razonable | Curva de Precision@k según *k* |
| H4 | Los errores se concentran en dígitos de forma parecida | Precision@5 por dígito y pares de dígitos confundidos |

## 1.6 Alcance

Se trabaja únicamente con el modelo de vecinos más cercanos **sin usar etiquetas en la búsqueda**. No se compara con otros algoritmos de aprendizaje ni se busca el mejor reconocedor de dígitos posible; el objetivo es entender y evaluar el buscador.

# 2. Los datos

## 2.1 Procedencia

| Aspecto | Detalle |
|---|---|
| Nombre | *Optical Recognition of Handwritten Digits* |
| Autores y año | Alpaydin, E. y Kaynak, C. (1998) |
| Repositorio | UCI Machine Learning Repository, https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits |
| Versión usada | `sklearn.datasets.load_digits` (scikit-learn) |
| Licencia | Creative Commons Atribución 4.0 (CC BY 4.0) |
| Otra copia | OpenML, https://www.openml.org/d/28 |

**Cómo se generaron las imágenes.** Según la documentación de la UCI, se usaron programas del NIST (Garris et al., 1994) para extraer mapas de bits normalizados de dígitos escritos en un formulario preimpreso. Cada mapa de 32×32 se dividió en bloques de 4×4 sin solaparse y en cada bloque se contó el número de píxeles encendidos, lo que produce una matriz de 8×8 con enteros de 0 a 16. La documentación indica que esto reduce la dimensionalidad y da cierta invarianza a pequeñas distorsiones.

**Escritores.** El conjunto completo proviene de 43 personas: 30 aportaron el conjunto de entrenamiento (3.823 imágenes) y otras 13 el de prueba (1.797 imágenes), para un total de 5.620. **La versión de scikit-learn es exactamente ese conjunto de prueba original, es decir, 1.797 imágenes escritas por 13 personas.** Este detalle importa para interpretar los resultados (sección 7.5).

## 2.2 Variables

- **64 variables** por imagen, una por píxel del bloque 8×8, leídas por filas.
- Cada una es un **entero de 0 a 16** (intensidad: cuántos puntos del bloque original estaban encendidos).
- **Variable objetivo: ninguna.** El problema es no supervisado. La etiqueta (el dígito real, de 0 a 9) se guarda aparte, en el arreglo `y`, y se utiliza solo para calificar.

## 2.3 Exploración y calidad

| Revisión | Resultado |
|---|---|
| Forma de los datos | 1.797 × 64 |
| Valores faltantes | 0 |
| Imágenes duplicadas | 0 |
| Rango de los píxeles | 0 a 16 |
| Píxeles que siempre valen 0 | 3 (en los bordes) |
| Píxeles de varianza casi nula (< 0,5) | 12 |

**Balance de clases (imágenes por dígito):**

| Dígito | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Imágenes | 178 | 182 | 177 | 183 | 181 | 182 | 181 | 179 | 174 | 180 |

El conjunto está balanceado (174 a 183 por dígito). Por eso no se necesita ninguna corrección por desbalance.

![Un ejemplo de cada dígito (8×8 píxeles).](../notebook/figuras/ejemplos_digitos.png)

## 2.4 Limpieza y transformación

- **Limpieza:** no hay faltantes ni duplicados; no se elimina ni se imputa nada.
- **Píxeles casi constantes:** se **mantienen**. Valen lo mismo (o casi) en todas las imágenes; por tanto, restan lo mismo en cada comparación y no alteran qué vecino queda más cerca.
- **Transformaciones probadas:** sin escalar, `MinMaxScaler` y `StandardScaler` (sección 4.3), y, como análisis adicional, PCA (sección 6.6).

## 2.5 La idea central: una imagen es un punto

Cada imagen se representa como un vector $\mathbf{x}\in\{0,\dots,16\}^{64}$, es decir, **un punto en un espacio de 64 dimensiones**. El modelo no «ve» formas: solo mide distancias entre puntos. Si dos imágenes son del mismo dígito, se espera que estén cerca; esa suposición es lo que el experimento pone a prueba.

# 3. El modelo: k-NN no supervisado

## 3.1 Antecedentes

La idea de clasificar un objeto por los ejemplos más cercanos se remonta al análisis discriminante no paramétrico de Fix y Hodges (1951). Cover y Hart (1967) demostraron que, cuando la cantidad de ejemplos crece, la tasa de error de la regla del vecino más cercano no supera el doble del error mínimo posible (el error de Bayes). Esas referencias son sobre la versión **supervisada** (con etiquetas). Aquí se usa solo la parte común a ambas variantes: **encontrar los vecinos más cercanos**.

## 3.2 Definición

Sea $S=\{\mathbf{x}_1,\dots,\mathbf{x}_n\}$ la **base** (aquí, $n=1.437$ imágenes de $\mathbb{R}^{64}$), $d$ una **distancia** y $\mathbf{q}$ una **consulta**. El conjunto de los $k$ vecinos más cercanos es

$$
N_k(\mathbf{q}) \;=\; \underset{\;T\subseteq S,\;|T|=k}{\arg\min}\;\sum_{\mathbf{x}\in T} d(\mathbf{q},\mathbf{x})
$$

Dicho en palabras: se calcula la distancia de la consulta a todas las imágenes guardadas, se ordenan de menor a mayor y se devuelven las $k$ primeras. **No se predice ninguna clase.** El modelo no usa etiquetas ni durante el ajuste (`fit`) ni durante la búsqueda (`kneighbors`).

En scikit-learn se implementa con `sklearn.neighbors.NearestNeighbors` (Pedregosa et al., 2011). Esa clase se diferencia de `KNeighborsClassifier` en que no vota ninguna etiqueta: devuelve distancias e índices de los vecinos.

```python
from sklearn.neighbors import NearestNeighbors
nn = NearestNeighbors(n_neighbors=5, metric="euclidean").fit(Xtr)   # fit: solo guarda la base
dist, ind = nn.kneighbors(Xte)                                      # distancias e índices de los 5 vecinos
```

## 3.3 Para qué sirve, cuándo y dónde se usa

| Uso | Idea |
|---|---|
| Búsqueda por similitud | Devolver los elementos más parecidos a un ejemplo |
| Recomendación | «Si te interesó este, te muestro los parecidos» |
| Detección de atípicos | Una consulta cuyo $k$-ésimo vecino está lejos es poco habitual |
| Paso previo de otras técnicas | Muchos métodos parten del «grafo» de vecinos de cada punto |

**Cuándo conviene:** cuando «parecido» se puede expresar con una distancia con sentido, la base es de tamaño moderado y las variables son comparables entre sí. **Cuándo no:** bases enormes (cada consulta se compara con todo lo guardado), representaciones de muy alta dimensión sin estructura, o variables en escalas muy distintas sin preparar.

## 3.4 ¿Por qué k-NN y no K-Means ni un clasificador?

| Alternativa | Qué devuelve | Por qué no encaja |
|---|---|---|
| K-Means | Un grupo (de un número fijo de grupos) | Dos imágenes casi iguales pueden quedar en grupos distintos si caen a lados de la frontera; no entrega las imágenes más parecidas a la consulta |
| Clasificador (`KNeighborsClassifier`) | Una clase (un número) | Necesita etiquetas y devuelve una predicción, no ejemplos |
| **k-NN no supervisado** | **Los $k$ ejemplos más cercanos** | **Es exactamente lo que pide el buscador** |

## 3.5 Matemática del modelo

### 3.5.1 Distancias

Para dos vectores $\mathbf{a},\mathbf{b}\in\mathbb{R}^{d}$, la familia de Minkowski es

$$
d_p(\mathbf{a},\mathbf{b})=\Big(\sum_{i=1}^{d}|a_i-b_i|^{p}\Big)^{1/p}.
$$

| Distancia | Fórmula | Idea |
|---|---|---|
| **Euclidiana** ($p=2$) | $\sqrt{\sum_i (a_i-b_i)^2}$ | Línea recta (Pitágoras en $d$ dimensiones) |
| **Manhattan** ($p=1$) | $\sum_i \lvert a_i-b_i\rvert$ | Suma de diferencias absolutas |
| **Coseno** | $1-\dfrac{\mathbf{a}\cdot\mathbf{b}}{\lVert\mathbf{a}\rVert\,\lVert\mathbf{b}\rVert}$ | Diferencia de *dirección*, ignora la magnitud |

Una **métrica** cumple identidad, simetría y desigualdad triangular. Euclidiana y Manhattan la cumplen; la «distancia coseno» (uno menos el coseno) se comporta bien en la práctica, pero no cumple estrictamente la desigualdad triangular. Una relación útil: si los vectores se normalizan a norma 1, $\lVert\mathbf{a}-\mathbf{b}\rVert^{2}=2\,(1-\cos\theta)$, de modo que ordenar por distancia euclidiana equivale a ordenar por distancia coseno.

### 3.5.2 Ejemplo calculado a mano

Consulta $\mathbf{q}=(3,3)$ y cinco puntos de una base ilustrativa:

| Punto | Coordenadas | Cálculo | Distancia |
|---|---|---|---|
| C | (4, 3) | $\sqrt{(4-3)^2+(3-3)^2}=\sqrt{1}$ | **1,00** |
| B | (2, 4) | $\sqrt{(2-3)^2+(4-3)^2}=\sqrt{2}$ | **1,41** |
| E | (3, 1) | $\sqrt{0^2+(1-3)^2}=\sqrt{4}$ | **2,00** |
| A | (1, 1) | $\sqrt{(-2)^2+(-2)^2}=\sqrt{8}$ | 2,83 |
| D | (6, 5) | $\sqrt{3^2+2^2}=\sqrt{13}$ | 3,61 |

Con $k=3$, los vecinos son **C, B y E**. Con los dígitos el procedimiento es idéntico; solo cambia que cada punto tiene **64 coordenadas**, una por píxel, y la suma tiene 64 términos.

### 3.5.3 Algoritmos de búsqueda y costo

| Algoritmo | Idea | Costo por consulta | Comentario |
|---|---|---|---|
| Fuerza bruta (`brute`) | Calcular la distancia a las $n$ imágenes | $O(n\,d)$ más selección de los $k$ menores | Simple; el costo crece con la base |
| Árbol kd (`kd_tree`; Bentley, 1975) | Partir el espacio recursivamente por coordenadas y descartar ramas | Cercano a $O(\log n)$ en pocas dimensiones | Pierde ventaja al crecer $d$ |
| Árbol de bolas (`ball_tree`; Omohundro, 1989) | Agrupar puntos en hiperesferas anidadas | Similar al kd en pocas dimensiones | Algo más robusto al crecer $d$ |

El parámetro `algorithm="auto"` de scikit-learn elige por reglas. En el código de la versión usada aquí (1.9.1), se usa **fuerza bruta** cuando la métrica es precalculada, cuando hay **más de 15 variables** o cuando $k\ge n/2$; en los demás casos usa un árbol. Como nuestras imágenes tienen 64 variables, el modelo usa fuerza bruta (el notebook lo imprime: `Algoritmo elegido por 'auto': brute`).

### 3.5.4 La maldición de la dimensionalidad

Cuando la dimensión crece, las distancias entre puntos tienden a parecerse y «el vecino más cercano» deja de distinguirse del más lejano (Beyer et al., 1999). Aggarwal et al. (2001) muestran además que la utilidad de una norma $L_k$ depende de $k$ y proponen normas fraccionarias para alta dimensión. Esto motiva dos preguntas: ¿pueden fallar los vecinos con 64 variables? y ¿ayudan los árboles? La sección 6.8 mide ambas cosas.

## 3.6 Parámetros e hiperparámetros

| Concepto | En este modelo |
|---|---|
| **Parámetros** (se aprenden de los datos) | **Ninguno.** k-NN es *perezoso*: no ajusta pesos; `fit` solo guarda la base |
| **Hiperparámetros** (los fija quien modela) | *k* (número de vecinos), la métrica de distancia y el algoritmo de búsqueda (`algorithm`) |
| Regularización | **No aplica** (no hay pesos que penalizar). Lo que suaviza el resultado es **aumentar *k*** |

## 3.7 Sobreajuste y subajuste en k-NN

El valor de *k* controla el equilibrio entre sesgo y varianza (Hastie et al., 2009):

| | *k* pequeño (p. ej., 1) | *k* grande (p. ej., 15–20) |
|---|---|---|
| Qué pasa | El resultado depende de **una sola imagen**; es sensible al ruido | Se promedian vecinos lejanos que **mezclan dígitos** |
| Etiqueta | ≈ **Sobreajuste** (varianza alta) | ≈ **Subajuste** (sesgo alto) |
| Evidencia aquí | Muy sensible a una imagen ruidosa o rara | Precision@k baja de 97,1 % (k = 5) a 91,1 % (k = 20) |

Aviso conceptual: con $k=1$ la precisión medida en validación es la más alta (98,5 %), pero un buscador que devuelve un solo resultado es poco útil y frágil frente a imágenes raras. Por eso la elección de $k=5$ es un **compromiso**, no el máximo absoluto de la curva.

## 3.8 Cómo se evalúa sin etiquetas para predecir

Se usa **Precision@k**: de los $k$ vecinos devueltos, qué fracción es **relevante** (aquí, del mismo dígito que la consulta), promediada sobre las $Q$ consultas (equivalente a la precisión en los primeros $k$ resultados de la recuperación de información; Manning et al., 2008):

$$
\text{Precision@}k=\frac{1}{Q}\sum_{q=1}^{Q}\frac{\#\{\text{vecinos de }q\text{ con el mismo dígito}\}}{k}.
$$

- **Piso de referencia:** si los vecinos fueran al azar, el valor esperado sería ≈ **10 %** (hay 10 dígitos casi equiprobables).
- **Por qué no «exactitud» ni *recall*:** no hay clase que predecir; y como cada dígito tiene ≈ 143 imágenes en la base, el *recall@5* tendría un tope de 5/143, por lo que no mide nada útil. Precision@k responde la pregunta que importa: *¿lo que devuelve el buscador sirve?*
- **Importante:** la etiqueta **califica**, pero nunca interviene en la búsqueda.

# 4. Metodología (el proceso)

## 4.1 Flujo completo

1. Cargar `load_digits` y separar `X` (píxeles) de `y` (etiquetas, solo para calificar).
2. Explorar y verificar calidad (sección 2.3).
3. **Partición estratificada 80/20** con `random_state=42`: 1.437 imágenes forman la **base del buscador** y 360 son **consultas nuevas**.
4. **Validación cruzada de 5 pliegues** (`StratifiedKFold`, `shuffle=True`, `random_state=42`) **solo sobre la base**, para escoger el preprocesamiento, la métrica y *k*.
5. Ajustar el modelo final con esas decisiones.
6. **Prueba final, una sola vez**, con las 360 consultas.
7. Diagnóstico: resultados por dígito, errores, atípicos, análisis adicionales.

## 4.2 Partición de los datos

| Conjunto | Tamaño | Para qué se usa |
|---|---|---|
| Base del buscador («entrenamiento») | 1.437 (80 %) | Lo que guarda `fit`; sobre ella se hace la validación cruzada |
| Consultas de prueba | 360 (20 %) | Calificación final, **una sola vez** |

La partición es **estratificada** por dígito para que ambos grupos conserven la misma proporción de cada número.

**Sobre «validación».** En un buscador no hay entrenamiento en sentido estricto, pero el esquema es el mismo: una porción para decidir (la base con validación cruzada) y otra intacta para calificar (las consultas). Cada pliegue de la validación cruzada usa 4/5 de la base como colección de búsqueda y 1/5 como consultas.

## 4.3 Preparación probada

| Opción | Qué hace | 
|---|---|
| Sin escalar | Usa los píxeles tal cual (0 a 16) |
| `MinMaxScaler` | Reescala cada píxel a [0, 1] |
| `StandardScaler` | Resta la media y divide por la desviación estándar de cada píxel |

Para **evitar la fuga de datos**, el escalador se ajusta únicamente con cada pliegue de entrenamiento y luego se aplica al pliegue de consulta.

## 4.4 Qué se decide con cada herramienta

| Decisión | Con qué datos | Opciones |
|---|---|---|
| Preprocesamiento | Validación cruzada sobre la base | sin escalar / MinMax / StandardScaler |
| Métrica | Validación cruzada sobre la base | euclidiana / Manhattan / coseno |
| Valor de *k* | Validación cruzada sobre la base | 1, 3, 5, 10, 15, 20 |
| Desempeño final | **Consultas de prueba (una vez)** | — |

# 5. Configuración final

- Preprocesamiento: **ninguno** (sin escalar).
- Métrica: **euclidiana**.
- *k* = **5**.
- Algoritmo: `auto` (resuelve a **fuerza bruta** por tener 64 variables).
- Medida: **Precision@5**, con las 360 consultas y la base de 1.437 imágenes.

# 6. Resultados

Todas las cifras provienen del notebook ejecutado (`notebook/knn_no_supervisado_digitos.ipynb`, `random_state=42`).

## 6.1 Preparación (validación cruzada, Precision@5)

| Preprocesamiento | Precision@5 |
|---|---|
| **Sin escalar** | **97,1 %** |
| MinMaxScaler | 97,0 % |
| StandardScaler | 94,8 % |

**Decisión:** no escalar. Los píxeles ya comparten escala (0–16); estandarizar le da el mismo peso a píxeles de los bordes que casi nunca se encienden y amplifica su ruido.

## 6.2 Métrica y valor de *k* (validación cruzada, sin escalar)

| *k* | Euclidiana | Manhattan | Coseno |
|---|---|---|---|
| 1 | 98,5 % | 98,2 % | 98,6 % |
| 3 | 97,9 % | 97,2 % | 97,8 % |
| **5** | **97,1 %** | 96,1 % | 96,8 % |
| 10 | 94,9 % | 93,7 % | 94,9 % |
| 15 | 92,9 % | 91,5 % | 92,8 % |
| 20 | 91,1 % | 89,4 % | 90,7 % |

![Precision@k según k y métrica (validación cruzada).](../notebook/figuras/precision_vs_k.png)

**Decisión:** distancia euclidiana y *k* = 5 (compromiso entre el sobreajuste de $k=1$ y el subajuste de $k\ge 15$).

## 6.3 Prueba final (360 consultas nuevas)

| Medida | Valor |
|---|---|
| **Precision@5** | **97,7 %** (IC 95 % por *bootstrap*: 96,4 % a 98,7 %) |
| Precision@1 | 98,6 % |
| Precision@3 | 98,2 % |
| Precision@10 | 96,0 % |
| Referencia (azar) | ≈ 10 % |
| Consultas con los 5 vecinos correctos | 94,2 % |
| Consultas con al menos 3 de 5 correctos | 98,3 % |

El intervalo se obtuvo remuestreando 5.000 veces las 360 consultas con reemplazo.

## 6.4 Resultados por dígito (Precision@5)

| Dígito | 7 | 3 | 5 | 0 | 4 | 2 | 1 | 6 | 9 | 8 |
|---|---|---|---|---|---|---|---|---|---|---|
| Precision@5 | 100,0 % | 99,5 % | 99,5 % | 98,9 % | 98,9 % | 98,9 % | 98,3 % | 97,8 % | 96,1 % | **88,6 %** |

**Errores.** De los 1.800 vecinos devueltos (360 consultas × 5), 42 son de otro dígito. Los pares más frecuentes (consulta → vecino equivocado):

| Consulta → vecino | Cantidad |
|---|---|
| 8 → 1 | 14 |
| 6 → 8 | 3 |
| 8 → 7 | 3 |
| 9 → 4 | 3 |
| 9 → 8 | 3 |

![Figura 1. Consulta (izquierda) y sus 5 vecinos; en rojo, los de otro dígito.](../notebook/figuras/fig1_vecinos.png)

## 6.5 Imágenes atípicas

Se mide, para cada imagen de la base, la distancia a su 5.º vecino (sin contarse a sí misma).

| Medida | Valor |
|---|---|
| Promedio | 21,5 |
| Percentil 95 | 28,3 |
| Máximo | 36,9 |
| Vecinos del mismo dígito en las 10 imágenes más atípicas | 86,0 % |
| Vecinos del mismo dígito en el resto | 97,6 % |

![Figura 2. Las 8 imágenes más típicas y las 8 más atípicas de la base.](../notebook/figuras/fig2_atipicos.png)

## 6.6 Reducción de dimensión con PCA (análisis adicional)

| Componentes | Varianza explicada | Precision@5 |
|---|---|---|
| 5 | 54,6 % | 88,8 % |
| 10 | 73,9 % | 95,1 % |
| 20 | 89,5 % | 97,1 % |
| 40 | 98,8 % | 97,7 % |
| 64 (sin PCA) | 100 % | 97,7 % |

## 6.7 Tiempo de las búsquedas (360 consultas)

| Algoritmo | Tiempo (ms) |
|---|---|
| Fuerza bruta | 1,8 |
| Árbol de bolas | 19,3 |
| Árbol kd | 30,5 |

Las cifras dependen del computador y de la ejecución, pero el orden se mantuvo en todas las ejecuciones: con 64 dimensiones, la fuerza bruta es la más rápida. Al repetir la base 10 y 100 veces (solo para medir tiempo), la fuerza bruta pasó de 1,9 ms (1.437 imágenes) a 7,2 ms (14.370) y a 79,0 ms (143.700): **el costo crece con el tamaño de la base**.

## 6.8 Análisis adicionales para la discusión

**a) Tamaño de la base.** Con las mismas 360 consultas y una base submuestreada:

| Imágenes en la base | Precision@5 |
|---|---|
| 143 | 80,3 % |
| 359 | 91,2 % |
| 718 | 95,8 % |
| 1.437 | 97,7 % |

**b) ¿Los dígitos iguales están más cerca?** Distancia euclidiana media entre una consulta y las imágenes de la base:

| Comparación | Distancia media |
|---|---|
| Al primer vecino | 16,9 |
| Al 5.º vecino | 21,5 |
| A una imagen del **mismo** dígito (cualquiera) | 36,2 |
| A una imagen de **otro** dígito (cualquiera) | 49,8 |

**c) Concentración de distancias.** Se calcula el contraste relativo $(d_{\max}-d_{\min})/d_{\min}$ entre una consulta y toda la base; un valor cercano a 0 significa que el vecino más cercano casi no se distingue del más lejano.

| Dimensiones | Dígitos reales (PCA) | Datos uniformes al azar |
|---|---|---|
| 2 | — | 110,70 |
| 5 | 12,62 | — |
| 10 | 6,27 | 2,95 |
| 20 | 4,18 | — |
| 64 | **3,13** | **0,62** |
| 500 | — | 0,18 |

# 7. Interpretación y discusión

## 7.1 Revisión de las hipótesis

| Hipótesis | Veredicto | Evidencia |
|---|---|---|
| H1: la distancia entre píxeles basta | **Se sostiene** | Precision@5 = 97,7 % frente a ≈ 10 % del azar; 94,2 % de las consultas con los 5 vecinos correctos |
| H2: no escalar es mejor que estandarizar | **Se sostiene** | 97,1 % (sin escalar) y 97,0 % (MinMax) frente a 94,8 % (StandardScaler) |
| H3: existe un punto medio en *k* | **Se sostiene, con matiz** | La precisión baja de forma continua al subir *k*; *k* = 1 es el máximo, pero frágil, y *k* = 5 retiene 97,1 % con cinco resultados |
| H4: los errores se concentran en dígitos parecidos | **Se sostiene** | 8 → 1 explica 14 de 42 vecinos equivocados; el 8 es el dígito más difícil (88,6 %) |

## 7.2 Por qué funciona

La comparación de distancias (6.8 b) lo explica: una imagen está a 36,2 de media de una del **mismo** dígito y a 49,8 de media de una de **otro** dígito; su vecino más cercano está a 16,9 de media y el quinto a 21,5, es decir, mucho más cerca que el promedio. Los dígitos iguales ocupan regiones cercanas del espacio de 64 dimensiones, y por eso los vecinos más cercanos suelen ser del mismo número.

También se puede ver por qué **no** colapsa por la maldición de la dimensionalidad (6.8 c): con datos aleatorios de 64 dimensiones el contraste cae a 0,62 (el más lejano ya casi no se distingue del más cercano), pero con los dígitos reales es 3,13. Los dígitos tienen **estructura**: aunque tienen 64 variables, ocupan una región mucho más pequeña, y por eso la reducción con PCA a 20 componentes (89,5 % de varianza) ya iguala casi todo el resultado (97,1 %).

## 7.3 Por qué importan las decisiones de preparación

- **No escalar:** los píxeles tienen el mismo significado y la misma escala. Estandarizar equivale a darle la misma importancia a un píxel de borde casi siempre vacío que a uno central. Como la desviación de ese píxel es pequeña, su ruido se amplifica y puede desplazar vecinos (94,8 %).
- **Euclidiana frente a coseno y Manhattan:** las diferencias son pequeñas (97,1 %, 96,8 % y 96,1 %). El coseno ignora la magnitud (cuánta tinta), lo que aquí es información útil; Manhattan pesa igual muchas diferencias pequeñas. Con *k* = 1 el coseno resulta ligeramente superior (98,6 %), por lo que la diferencia entre métricas no es concluyente en ese punto.

## 7.4 Dónde falla y qué significa

El error dominante es un **8 estrecho con vecinos «1»** (14 de 42). A 8×8 píxeles, un 8 delgado se parece a un 1: la imagen reducida pierde los lazos. Es un límite de la **representación** (pocos píxeles), no del algoritmo. Algo que se observa en la Figura 1: en el caso fallido, las distancias a los vecinos (26–29) son mucho mayores que en los casos correctos (13–18). La distancia **delata la duda** del buscador, y puede usarse como señal de confianza.

Las imágenes atípicas (sección 6.5) son escrituras raras o trazos deformados, y en ellas el buscador acierta menos (86,0 % frente a 97,6 %): la distancia al 5.º vecino sirve para **detectar consultas poco confiables sin usar etiquetas**.

## 7.5 Cuánta confianza tienen estos números

- **Incertidumbre estadística:** con 360 consultas, el intervalo de confianza del 95 % de Precision@5 es 96,4 % a 98,7 %. La diferencia entre euclidiana y coseno (0,3 puntos) es menor que la incertidumbre y no debe leerse como superioridad.
- **Dependencia del escritor (limitación importante):** `load_digits` no indica quién escribió cada imagen y solo contiene 13 escritores. Como la partición 80/20 es aleatoria, es probable que base y consultas **compartan escritores**, lo que puede inflar el resultado frente a un escenario con personas totalmente nuevas. La UCI publica el conjunto completo separado por escritores (30 personas para entrenamiento y otras 13 para prueba), lo que permitiría una validación independiente; el script `tools/validacion_por_escritor.py` está preparado para hacerla, pero **no se ejecutó con los datos reales** en esta investigación y por eso no se reportan cifras.
- **Un solo conjunto y una sola partición:** los resultados describen este conjunto y esta semilla; no se debe extrapolar a otros alfabetos ni a fotografías.
- **Tamaño de la base:** la precisión depende fuertemente de cuántos ejemplos guarda el buscador (80,3 % con 143 imágenes, 97,7 % con 1.437); una base más grande probablemente mejoraría el resultado.

# 8. Escalabilidad y alternativas

- **Costo:** cada consulta compara contra toda la base, y el costo crece con ella (sección 6.7). Para pocos miles de imágenes es trivial; para millones no.
- **Búsqueda aproximada:** bibliotecas como FAISS (Johnson et al., 2021) y estructuras como los grafos HNSW (Malkov y Yashunin, 2020) sacrifican un poco de exactitud para buscar vecinos en bases muy grandes.
- **Mejor representación:** para fotografías o escritura más variada, el «espacio» de píxeles no basta; se suele convertir cada imagen en un vector de características aprendido (por ejemplo, con una red neuronal) y buscar vecinos en ese espacio.
- **Reducción de dimensión:** como muestra la sección 6.6, PCA conserva el resultado con menos variables y abarata la distancia.

# 9. Conclusiones

1. Un buscador de dígitos construido solo con distancias entre píxeles recupera imágenes del mismo número en el **97,7 %** de los vecinos devueltos (IC 95 %: 96,4 % a 98,7 %), frente a ≈ 10 % del azar, **sin usar una sola etiqueta en la búsqueda**.
2. Las decisiones del proceso importaron: **no escalar** (97,1 % frente a 94,8 %), **distancia euclidiana** y **k = 5** como compromiso entre sobreajuste (k = 1) y subajuste (k ≥ 15).
3. El buscador falla donde la representación de 8×8 píxeles se vuelve ambigua: un **8 estrecho se parece a un 1**. La distancia a los vecinos permite detectar esos casos.
4. Los dígitos reales conservan estructura en 64 dimensiones, por lo que la maldición de la dimensionalidad no los afecta como a datos aleatorios; aun así, con 64 variables los árboles de búsqueda no ayudan y se usa fuerza bruta.
5. Los resultados son una estimación con un solo conjunto de 13 escritores; una validación separada por escritor es el siguiente paso natural.

# 10. Glosario

| Término | Significado |
|---|---|
| Base | Colección de imágenes guardada por el buscador |
| Consulta | Imagen para la cual se buscan parecidas |
| Vecino | Imagen de la base entre las $k$ más cercanas a la consulta |
| Distancia | Número que mide qué tan distintos son dos vectores |
| Perezoso | Método que no aprende parámetros: solo guarda los datos y calcula al consultar |
| Hiperparámetro | Valor que fija quien modela (*k*, métrica, algoritmo), no se aprende |
| Validación cruzada | Dividir la base en partes y rotar cuál se usa para evaluar, para decidir sin tocar la prueba |
| Fuga de datos | Usar, al decidir, información que no estaría disponible en producción |
| Precision@k | Fracción de los $k$ vecinos devueltos que son relevantes (mismo dígito) |
| Sobreajuste | El modelo depende demasiado de pocos ejemplos o ruido |
| Subajuste | El modelo es tan general que mezcla casos distintos |
| PCA | Técnica que resume muchas variables en pocas combinaciones |
| Atípico | Imagen muy distinta de todas las demás |

# Referencias

Aggarwal, C. C., Hinneburg, A., y Keim, D. A. (2001). On the surprising behavior of distance metrics in high dimensional space. En J. Van den Bussche y V. Vianu (Eds.), *Database theory — ICDT 2001* (pp. 420–434). Springer. https://doi.org/10.1007/3-540-44503-X_27

Alpaydin, E., y Kaynak, C. (1998). *Optical recognition of handwritten digits* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49

Bentley, J. L. (1975). Multidimensional binary search trees used for associative searching. *Communications of the ACM, 18*(9), 509–517.

Beyer, K., Goldstein, J., Ramakrishnan, R., y Shaft, U. (1999). When is "nearest neighbor" meaningful? En C. Beeri y P. Buneman (Eds.), *Database theory — ICDT'99* Springer. https://doi.org/10.1007/3-540-49257-7_15

Cover, T. M., y Hart, P. E. (1967). Nearest neighbor pattern classification. *IEEE Transactions on Information Theory, 13*(1), 21–27. https://doi.org/10.1109/TIT.1967.1053964

Fix, E., y Hodges, J. L. (1951). *Discriminatory analysis. Nonparametric discrimination: Consistency properties* (Report No. 4, Project 21-49-004). USAF School of Aviation Medicine.

Garris, M. D., Blue, J. L., Candela, G. T., Dimmick, D. L., Geist, J., Grother, P. J., Janet, S. A., y Wilson, C. L. (1994). *NIST form-based handprint recognition system* (NISTIR 5469). National Institute of Standards and Technology.

Hastie, T., Tibshirani, R., y Friedman, J. (2009). *The elements of statistical learning: Data mining, inference, and prediction* (2.ª ed.). Springer.

Johnson, J., Douze, M., y Jégou, H. (2021). Billion-scale similarity search with GPUs. *IEEE Transactions on Big Data, 7*(3), 535–547.

Malkov, Y. A., y Yashunin, D. A. (2020). Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 42*(4), 824–836.

Manning, C. D., Raghavan, P., y Schütze, H. (2008). *Introduction to information retrieval*. Cambridge University Press.

Omohundro, S. M. (1989). *Five balltree construction algorithms* (Technical Report TR-89-063). International Computer Science Institute.

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

scikit-learn. (s. f.). *sklearn.datasets.load_digits*. https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html

scikit-learn. (s. f.). *sklearn.neighbors.NearestNeighbors*. https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.NearestNeighbors.html

# Anexo A. Verificación de fuentes y de cifras

**Verificado en línea el 1 de diciembre de 2026:** datos de la UCI (43 escritores, 30 de entrenamiento y 13 de prueba, bloques de 4×4, rango 0–16, referencia a NISTIR 5469, 3.823 y 1.797 imágenes, licencia CC BY 4.0); Cover y Hart (1967), incluido el resultado de error ≤ 2 × error de Bayes; Beyer et al. (1999); Aggarwal et al. (2001); Bentley (1975); Omohundro (1989); y la referencia de Johnson et al. (año ambiguo: línea de publicación en 2019, número de 2021).

**Verificado en el código instalado (scikit-learn 1.9.1):** la regla de `algorithm="auto"` (fuerza bruta si hay más de 15 variables, si la métrica es precalculada o si $k\ge n/2$).

**No se pudo verificar en línea en esta sesión** (citas de uso estándar, conviene confirmarlas antes de entregar el trabajo): Malkov y Yashunin (2020), Fix y Hodges (1951), Hastie et al. (2009), Manning et al. (2008) y la lista de autores y el título exacto de Garris et al. (1994) más allá de lo que cita la propia UCI.

**Cifras propias:** todas salen del notebook ejecutado (`notebook/knn_no_supervisado_digitos.ipynb`). Los tiempos varían con el computador. Los números de la sección 6.8 (tamaño de la base, distancias, contraste) se agregaron al notebook en la sección 3.8 para que puedan reproducirse.

**Corrección a las notas iniciales:** las notas del grupo indicaban que las imágenes provenían de 43 personas; eso corresponde al conjunto completo de la UCI. Las 1.797 imágenes de scikit-learn que se usan son el conjunto de prueba original, escrito por 13 personas.

# Anexo B. Reproducibilidad

| Elemento | Valor |
|---|---|
| Lenguaje y librería | Python y scikit-learn 1.9.1 |
| Semilla | `random_state=42` (partición, validación cruzada, PCA, *bootstrap*) |
| Partición | `train_test_split(test_size=0.2, stratify=y)` |
| Validación cruzada | `StratifiedKFold(5, shuffle=True)` |
| Notebook | `notebook/knn_no_supervisado_digitos.ipynb` |
| Figuras | `notebook/figuras/` |
| Validación por escritor (opcional, pendiente) | `tools/validacion_por_escritor.py` |
