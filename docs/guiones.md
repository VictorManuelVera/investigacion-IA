# Guiones de la exposición (≈ 12 min)

Cada guion está también en las notas del orador de la presentación. Es para decirlo con sus palabras, no para leerlo.


## Rodrigo · diap. 1–3 (2–3 min)

Portada. «Buenas tardes. Somos el grupo de Inteligencia Artificial y les presentamos un buscador de dígitos escritos a mano usando k-NN no supervisado.» (10 s)

El problema. «Pregunta: dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas sin que nadie le diga qué número es? Esto se usa en la búsqueda por imagen, en la lectura de formularios, cheques y códigos postales, y para detectar escrituras raras. Es difícil porque cada persona escribe distinto: el mismo 3 puede tener píxeles muy diferentes. Lo identificamos así: buscamos un caso donde no hay respuesta correcta que predecir, solo 'lo parecido'. Comparamos dos candidatos, fraude con tarjetas y dígitos, y escogimos dígitos porque cada variable es un píxel y se ve el resultado en pantalla.» (50 s)

Los datos. «Dataset Optical Recognition of Handwritten Digits, de la UCI, versión de scikit-learn. 1.797 imágenes de 8×8 píxeles, o sea 64 variables por imagen, con valores de 0 a 16. Sin faltantes ni duplicados y balanceado: unas 180 imágenes por dígito. Vienen de formularios de 43 personas. La idea clave: cada imagen es un punto en 64 dimensiones, y parecido significa cercano. No hay variable objetivo: la etiqueta se guarda aparte y solo se usa al final para calificar.» (60 s)


## Andrés · diap. 4–5 (2–3 min)

Qué es. «k-NN no supervisado solo guarda la base. Cuando llega una consulta, calcula la distancia a todas las imágenes y devuelve las k más cercanas. No predice una clase: devuelve ejemplos. Sirve para buscar similares, recomendar y detectar atípicos; se usa cuando se puede medir parecido con una distancia y la base no es gigante. ¿Por qué no K-Means? K-Means agrupa en grupos fijos y devuelve un grupo, no las imágenes más parecidas a la mía. ¿Por qué no un clasificador? Necesita etiquetas y devuelve un número, no imágenes.» (80 s)

Cómo se evalúa. «Sin etiquetas para predecir, usamos Precision@k: de los k vecinos que devuelve, qué fracción es del mismo dígito que la consulta, promediado sobre todas las consultas. Ejemplo: una consulta 7 con vecinos 7, 7, 7, 1, 7 da 4 de 5, o sea 80 %. Si el buscador devolviera imágenes al azar, daría cerca de 10 %. Ojo: la etiqueta solo califica, nunca entra a la búsqueda.» (60 s)


## Víctor · diap. 6–7 (2,5–3,5 min)

Ejemplo a mano. «Tomemos puntos en 2 dimensiones y una consulta q = (3, 3). La distancia euclidiana es la raíz de la suma de las diferencias al cuadrado. Para C = (4, 3): raíz de 1 más 0, igual a 1. Para B = (2, 4): raíz de 2, 1,41. Ordenamos y los 3 más cercanos son C, B y E. Con los dígitos es exactamente lo mismo, pero la suma tiene 64 términos, uno por píxel.» (80 s)

Parámetros e hiperparámetros. «k-NN es perezoso: no aprende parámetros, no hay pesos; fit solo guarda la base. Los hiperparámetros los fijamos nosotros: k, la métrica de distancia y el algoritmo de búsqueda. Para escogerlos usamos validación cruzada. En el gráfico: con k = 1 la precisión es la más alta, pero depende de una sola imagen, es sensible al ruido: sobreajuste. Con k grande, 15 o 20, se mezclan dígitos y baja: subajuste. Elegimos k = 5: varios resultados y precisión alta. Y regularización no aplica; lo que suaviza es subir k.» (100 s)


## Walter · diap. 8–10 (3–4 min + cierre de 30 s)

Preparación y partición. «Probamos tres preprocesamientos con validación cruzada: sin escalar, 97,1 %; MinMax, 97,0 %; StandardScaler, 94,8 %. Decidimos no escalar: los píxeles ya están en la misma escala, 0 a 16, y estandarizar amplifica el ruido de los bordes. Partimos 80/20, estratificado: 1.437 imágenes son la base del buscador, sobre la que hicimos validación cruzada de 5 pliegues para escoger métrica y k; y 360 son consultas nuevas que usamos una sola vez al final.» (90 s)

Resultados. «Con las 360 consultas nuevas, Precision@5 fue 97,7 %, contra cerca de 10 % si fuera al azar. En el 94,2 % de las consultas los 5 vecinos fueron correctos. En la figura: un 3 trae cinco 3, un 7 trae cinco 7; el fallo es un 8 delgado cuyos vecinos son unos, porque a 8×8 píxeles un 8 estrecho se parece a un 1. El 8 es el dígito más difícil, 88,6 %. Interpretación: con solo píxeles y sin ver una etiqueta, el buscador encuentra el mismo dígito casi siempre.» (100 s)


## Cierre (30 s) · diap. 10 — propuesto: Walter

Cierre. «En resumen: con solo píxeles y k-NN no supervisado, un buscador de dígitos recupera imágenes del mismo número el 97,7 % de las veces. ¿Tienen preguntas?» (20 s)


**Tiempo total estimado:** Rodrigo ≈ 2 min 0 s · Andrés ≈ 2 min 20 s · Víctor ≈ 3 min · Walter ≈ 3 min 10 s + cierre 20 s ≈ **11 min** (queda margen para preguntas).
