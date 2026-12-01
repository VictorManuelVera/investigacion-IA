# Buscador de dígitos escritos a mano con k-NN no supervisado

Exposición de **Inteligencia Artificial** · Ingeniería de Sistemas · Universidad del Pacífico · Prof. Wilman Quiñones

**Integrantes:** Víctor Manuel Vera Angulo · Andrés Fernando Fernández Riascos · Rodrigo Arturo Pérez Angulo · Walter David Estupiñán Castillo

> **Pregunta guía:** dado un dígito escrito a mano, ¿cómo encuentra una máquina las imágenes más parecidas, sin que nadie le diga qué número es?

## De qué trata

Se construye un buscador que recibe la imagen de un dígito y devuelve las **5 imágenes más parecidas** de una base, usando **solo los 64 píxeles**. El número real (la etiqueta) **no interviene en la búsqueda**: se usa únicamente al final para calificar si los vecinos son del mismo dígito. El modelo es `sklearn.neighbors.NearestNeighbors` (no `KNeighborsClassifier`).

- **Datos:** *Optical Recognition of Handwritten Digits* (Alpaydin y Kaynak, 1998), versión de scikit-learn: 1.797 imágenes de 8×8 píxeles (64 variables, valores de 0 a 16), 10 dígitos, sin faltantes ni duplicados. Es el conjunto de prueba original de la UCI, escrito por 13 personas. No hay variable objetivo.
- **Proceso:** partición estratificada 80/20 (1.437 imágenes de base y 360 consultas) → validación cruzada de 5 pliegues sobre la base para escoger preprocesamiento, métrica y *k* → prueba final una sola vez con las 360 consultas.
- **Configuración final:** sin escalar · distancia euclidiana · *k* = 5 · `algorithm="auto"` (que resuelve a fuerza bruta por tener 64 variables).
- **Métrica:** *Precision@k*, la fracción de los *k* vecinos devueltos que es del mismo dígito que la consulta.

## Resultados principales

Todos con `random_state=42`; salen del notebook ejecutado.

| Medida | Valor |
|---|---|
| **Precision@5 en 360 consultas nuevas** | **97,7 %** (IC 95 %: 96,4 % a 98,7 %) · al azar sería ≈ 10 % |
| Precision@1 / @3 / @10 | 98,6 % / 98,2 % / 96,0 % |
| Consultas con los 5 vecinos correctos | 94,2 % (98,3 % con al menos 3 de 5) |
| Preprocesamiento (CV, P@5) | Sin escalar 97,1 % · MinMax 97,0 % · StandardScaler 94,8 % → **no se escala** |
| Métrica (CV, *k* = 5) | Euclidiana 97,1 % · coseno 96,8 % · Manhattan 96,1 % → **euclidiana** |
| Curva de *k* (euclidiana, CV) | 1: 98,5 % · 3: 97,9 % · **5: 97,1 %** · 10: 94,9 % · 15: 92,9 % · 20: 91,1 % |
| Dígito más difícil | 8 (88,6 %); error típico: un 8 estrecho con vecinos «1» |

**Limitación a tener presente:** `load_digits` no indica quién escribió cada imagen, así que base y consultas pueden compartir escritores y el resultado podría ser algo menor con personas totalmente nuevas. Ver `tools/validacion_por_escritor.py` y la sección 7.5 de la investigación.

## Contenido del repositorio

| Qué | Dónde |
|---|---|
| **Notebook para Colab** (ejecutado): Markdown puro, **sin HTML ni CSS en ninguna celda**. El logo va en una celda de código con `IPython.display.Image` (sin subir archivos) | [`notebook/knn_no_supervisado_digitos.ipynb`](notebook/knn_no_supervisado_digitos.ipynb) |
| Notebook con el **diseño completo** (ejecutado): el HTML y CSS van en celdas de código ocultas (`#@title … display-mode: "form"`) porque Colab descarta los estilos de las celdas de texto | [`notebook/knn_no_supervisado_digitos_diseno.ipynb`](notebook/knn_no_supervisado_digitos_diseno.ipynb) |
| Figuras del notebook (fondo blanco) | [`notebook/figuras/`](notebook/figuras/) |
| Logo de la universidad (incrustado en los notebooks; también lo usa la portada de las diapositivas) | [`notebook/logo_up.png`](notebook/logo_up.png) |
| **Diapositivas** (10), con el guion en las notas del orador, sobre la plantilla azul | [`presentacion/Exposicion_kNN_no_supervisado.pptx`](presentacion/Exposicion_kNN_no_supervisado.pptx) |
| Plantilla original y figuras oscuras de las diapositivas | [`presentacion/plantilla_azul_IA.pptx`](presentacion/plantilla_azul_IA.pptx) · [`presentacion/figuras/`](presentacion/figuras/) |
| **Investigación** completa (fórmulas, resultados, discusión, referencias APA, verificación de fuentes) | [`docs/investigacion.md`](docs/investigacion.md) · [`.docx`](docs/investigacion.docx) |
| **Guion por persona** (texto hablado, qué señalar, cifras de memoria, respuestas, plan de recorte, lista previa) | [`docs/guiones.md`](docs/guiones.md) · [`.docx`](docs/guiones.docx) |
| Preguntas probables del profesor con respuesta corta | [`docs/preguntas_probables.md`](docs/preguntas_probables.md) |
| Scripts que regeneran todo | [`tools/`](tools/) (ver abajo) |

## Subir el notebook a Google Colab

1. Entrar a <https://colab.research.google.com> → **Archivo → Subir cuaderno** → arrastrar `notebook/knn_no_supervisado_digitos.ipynb`.
2. No hay que subir nada más: los datos se cargan con `load_digits` y el logo va incrustado.
3. Ya viene ejecutado. Para volver a correrlo: **Entorno de ejecución → Ejecutar todo** (las cifras deben coincidir; los tiempos de la sección 3.7 cambian de equipo en equipo).

**Por qué hay dos notebooks:** Colab no respeta los estilos (`style=…`, degradados, `flex`) de las celdas de texto, así que el diseño de la versión `_diseno` solo se ve si el HTML se ejecuta desde una celda de código. La versión sin HTML/CSS funciona en cualquier lugar.

## Reparto de la exposición (≈ 11 minutos de guion)

| Quién | Diapositivas | Contenido |
|---|---|---|
| Rodrigo | 1 a 3 | Portada · el problema · los datos |
| Andrés | 4 y 5 | Qué es k-NN no supervisado · cómo se evalúa sin etiquetas |
| Víctor | 6 y 7 | Ejemplo a mano de la distancia · parámetros, hiperparámetros, sobreajuste y subajuste |
| Walter | 8 a 10 | Preparación y partición · resultados e interpretación · cierre |

## Cómo reproducirlo

Requisitos: Python 3 con `scikit-learn`, `matplotlib`, `pandas`, `nbformat`, `nbconvert`, `ipykernel`, `python-pptx` y `pillow` (versión de scikit-learn usada: 1.9.1). Para los `.docx`, `pandoc`.

```bash
pip install scikit-learn matplotlib pandas nbformat nbconvert ipykernel python-pptx pillow
```

Ejecutar los scripts **desde `tools/`**, en este orden:

```bash
cd tools
python build_notebook.py limpio                            # notebook para Colab (Markdown puro)
python build_notebook.py diseno                            # notebook con el diseño completo
jupyter nbconvert --to notebook --execute --inplace ../notebook/knn_no_supervisado_digitos.ipynb
jupyter nbconvert --to notebook --execute --inplace ../notebook/knn_no_supervisado_digitos_diseno.ipynb
python make_figs_slides.py                                 # figuras oscuras para las diapositivas
python build_slides.py                                     # diapositivas + docs/guiones.md
```

Los `.docx` se generan con `pandoc` desde la carpeta `docs/`:

```bash
cd docs
pandoc investigacion.md -o investigacion.docx --resource-path=.
pandoc guiones.md -o guiones.docx --resource-path=.
```

| Script | Para qué sirve |
|---|---|
| `tools/build_notebook.py` | Escribe el notebook en dos modos: `limpio` (sin HTML/CSS en ninguna celda) y `diseno` (HTML/CSS en celdas de código ocultas) |
| `tools/make_figs_slides.py` | Versiones oscuras y transparentes de las figuras para las diapositivas |
| `tools/build_slides.py` | Construye las diapositivas sobre la plantilla y escribe `docs/guiones.md` |
| `tools/guiones.py` | Fuente única de los guiones (notas del orador y `docs/guiones.md`) |
| `tools/validacion_por_escritor.py` | **Opcional:** mide Precision@5 con la separación por escritores de la UCI (30 / 13 personas). Necesita internet; aún no se ejecutó con los datos reales |

## Antes de exponer

- [ ] Abrir el notebook en Colab una vez. **No se corre en vivo:** debe estar ya ejecutado. Use `knn_no_supervisado_digitos.ipynb`; la versión `_diseno` es opcional y no se probó en Colab.
- [ ] Abrir la presentación en el computador de la exposición. Usa las fuentes **Mokoto** y **TT Chocolates** de la plantilla; si no están instaladas, PowerPoint pondrá otras y el diseño cambiará.
- [ ] Verificar la fecha de la portada del notebook («diciembre de 2026») y llevar una copia de respaldo en PDF o USB.
- [ ] Ensayar con cronómetro y repasar la tabla de cifras de cada persona en `docs/guiones.md`.
- [ ] Confirmar las referencias marcadas como no verificadas en el Anexo A de la investigación.

## Fuentes de los datos y créditos

- Alpaydin, E., y Kaynak, C. (1998). *Optical recognition of handwritten digits* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C50P49 (licencia CC BY 4.0).
- Versión usada: [`sklearn.datasets.load_digits`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). Copia alternativa: [OpenML](https://www.openml.org/d/28).
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- Las diapositivas usan una plantilla de diseño provista por el grupo.
