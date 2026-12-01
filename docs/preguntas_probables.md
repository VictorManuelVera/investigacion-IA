# Preguntas probables del profesor (respuesta corta)

Las cifras salen del notebook ejecutado (`random_state=42`).

**1. ¿Por qué es no supervisado si al final usan las etiquetas?**
La búsqueda solo usa los 64 píxeles. La etiqueta nunca entra al modelo; se usa después, solo para calificar si los vecinos son del mismo dígito.

**2. ¿Cuál es la variable objetivo?**
No hay. Las 64 variables son los píxeles. La etiqueta se guarda aparte únicamente para evaluar.

**3. ¿Por qué k-NN y no K-Means?**
K-Means agrupa en grupos fijos y devuelve un grupo. Aquí se quieren las imágenes individuales más parecidas a una consulta.

**4. ¿Por qué no un clasificador (KNeighborsClassifier)?**
Un clasificador necesita etiquetas y devuelve una clase. Se usó `NearestNeighbors`, que devuelve los vecinos (`kneighbors`).

**5. ¿Cómo evalúan sin etiquetas para predecir?**
Con Precision@k: de los k vecinos devueltos, qué fracción es del mismo dígito que la consulta, promediada sobre todas las consultas. Al azar daría ≈ 10 %.

**6. ¿Cuáles son los parámetros y los hiperparámetros?**
Parámetros: ninguno (k-NN es perezoso; `fit` solo guarda la base). Hiperparámetros: k, la métrica y el algoritmo de búsqueda.

**7. ¿Por qué k = 5 si k = 1 da más precisión?**
k = 1 depende de una sola imagen, es sensible al ruido (≈ sobreajuste) y devuelve un único resultado. k grande mezcla dígitos (≈ subajuste). k = 5 devuelve varios resultados y conserva 97,1 % en validación.

**8. ¿Dónde hay sobreajuste y subajuste?**
Sobreajuste: k pequeño (k = 1). Subajuste: k grande (15–20), donde la precisión cae a 93–91 %.

**9. ¿Hay regularización?**
No aplica: k-NN no tiene pesos. Lo que suaviza el resultado es subir k.

**10. ¿Por qué no escalaron los datos?**
Todos los píxeles ya están en 0–16. Sin escalar dio 97,1 %, MinMax 97,0 % y StandardScaler 94,8 %; estandarizar amplifica el ruido de los píxeles de los bordes.

**11. ¿Cómo evitaron la fuga de información (data leakage)?**
Se separaron 360 consultas antes de todo y se usaron una sola vez. Las decisiones se tomaron con validación cruzada sobre la base; cuando hay escalador, se ajusta solo con cada pliegue de entrenamiento.

**12. ¿Por qué estratificaron la partición?**
Para que base y consultas conserven la misma proporción de cada dígito (el dataset está balanceado, 174–183 por dígito).

**13. ¿Por qué euclidiana?**
Fue la mejor en validación con k = 5: euclidiana 97,1 %, coseno 96,8 %, Manhattan 96,1 %.

**14. ¿Qué tan bueno es 97,7 %?**
Con 360 consultas nuevas, Precision@5 = 97,7 % frente a ≈ 10 % al azar. En el 94,2 % de las consultas los 5 vecinos fueron correctos y en el 98,3 % al menos 3 de 5.

**15. ¿Dónde falla?**
El dígito 8 (88,6 %), luego el 9 (96,1 %). El error más común es un 8 estrecho cuyos vecinos son unos (14 de los 42 vecinos equivocados). A 8×8 píxeles un 8 delgado se parece a un 1.

**16. ¿Qué pasa con 64 dimensiones? (maldición de la dimensionalidad)**
Las distancias se vuelven menos discriminantes cuando hay muchas dimensiones; aquí funciona bien porque 64 es moderado y la estructura de los dígitos es fuerte. Por eso `algorithm='auto'` elige fuerza bruta (más de 15 dimensiones) y los árboles no ayudan.

**17. ¿Probaron PCA?**
Sí (extra): 5 componentes → 54,6 % de varianza y 88,8 %; 10 → 73,9 % y 95,1 %; 20 → 89,5 % y 97,1 %; 40 → 98,8 % y 97,7 %. Con 40 componentes se iguala el resultado de 64 variables.

**18. ¿Y los tiempos de brute / kd_tree / ball_tree?**
Para 360 consultas, fuerza bruta fue la más rápida (≈ 1,5 ms frente a ≈ 16–26 ms de los árboles). Depende del computador, pero el orden se mantiene: en 64 dimensiones los árboles no ayudan.

**19. ¿Para qué sirve la distancia al 5.º vecino?**
Detecta atípicos sin etiquetas: promedio 21,5; el 95 % queda por debajo de 28,3; máximo 36,9. En las 10 más atípicas solo el 86 % de los vecinos es del mismo dígito (97,6 % en el resto).

**20. ¿Qué limitaciones tiene?**
Guarda toda la base y compara contra ella en cada consulta (no escala a millones de imágenes sin índices aproximados). Imágenes de 8×8 y 43 escritores. Con fotos reales habría que representar las imágenes de otra forma antes de buscar vecinos.

**21. ¿De dónde salen los datos y cuántos son?**
UCI, *Optical Recognition of Handwritten Digits* (Alpaydin & Kaynak, 1998). Formularios de 43 personas (30 para entrenamiento y otras 13 para prueba) procesados con programas del NIST (32×32 reducido a 8×8 contando píxeles por bloques de 4×4). La versión de scikit-learn tiene 1.797 imágenes: es el conjunto de prueba original, escrito por 13 personas (el dataset completo tiene 5.620).

**22. ¿Qué es la validación cruzada y por qué 5 pliegues?**
Se divide la base en 5 partes; se prueba en una usando las otras 4 y se repite 5 veces. Se promedia para elegir hiperparámetros sin tocar las consultas de prueba. 5 es un valor habitual que equilibra costo y estabilidad.

**23. ¿Qué tan seguro es el 97,7 %?**
Con 360 consultas, el intervalo de confianza del 95 % (remuestreo *bootstrap*) es de 96,4 % a 98,7 %. Por eso la diferencia de 0,3 puntos entre euclidiana y coseno no es concluyente.

**24. ¿Base y consultas comparten escritores?**
Probablemente sí: `load_digits` no indica quién escribió cada imagen (solo hay 13 escritores) y la partición es aleatoria. Con personas totalmente nuevas el resultado podría ser algo menor. La UCI publica la separación por escritores (30 / 13); el script `tools/validacion_por_escritor.py` la mide, pero no se ejecutó con los datos reales.

**25. ¿Funciona porque los dígitos son «fáciles» o porque el método es bueno?**
Los dígitos tienen estructura: una imagen está a 36,2 de media de otra del mismo dígito y a 49,8 de otra distinta, y su vecino más cercano está a 16,9. Con datos aleatorios de 64 dimensiones el contraste entre el vecino más cercano y el más lejano casi desaparece (0,62 frente a 3,13 en los dígitos), así que el método depende de que los datos tengan esa estructura.

**26. ¿Cuánto depende de cuántas imágenes se guardan?**
Mucho: con 143 imágenes en la base Precision@5 es 80,3 %; con 359, 91,2 %; con 718, 95,8 %; con 1.437, 97,7 %.

**27. ¿Qué harían con millones de imágenes?**
La fuerza bruta compara con toda la base y su costo crece con ella. Se usan búsquedas aproximadas (por ejemplo, FAISS o grafos HNSW) y, para fotos, una representación aprendida (por ejemplo, con una red neuronal) en lugar de los píxeles.

**28. ¿Qué es el sesgo y la varianza aquí?**
Con k pequeño el resultado depende de una sola imagen (varianza alta, sobreajuste); con k grande se mezclan dígitos (sesgo alto, subajuste).
