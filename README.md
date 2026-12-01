# k-NN no supervisado: buscador de dígitos manuscritos

Exposición de Inteligencia Artificial (Universidad del Pacífico · Ing. de Sistemas · Prof. Wilman Quiñones).

| Qué | Dónde |
|---|---|
| Notebook ejecutado (Colab / Jupyter) | `notebook/knn_no_supervisado_digitos.ipynb` |
| Figuras (PNG) | `notebook/figuras/` |
| Diapositivas (10) con guion en las notas, sobre la plantilla azul | `presentacion/Exposicion_kNN_no_supervisado.pptx` (plantilla: `presentacion/plantilla_azul_IA.pptx`) |
| Investigación (documento completo, con fórmulas, resultados y referencias) | `docs/investigacion.md` (y `.docx`) |
| Guion por persona (texto hablado, cifras de memoria, respuestas, plan de recorte) | `docs/guiones.md` (y `.docx`) |
| Preguntas probables | `docs/preguntas_probables.md` |
| Validación por escritor (opcional, pendiente de correr con datos reales) | `tools/validacion_por_escritor.py` |
| Scripts que regeneran todo | `tools/build_notebook.py`, `tools/build_slides.py` (+ `tools/guiones.py`, `tools/make_figs_slides.py` para las figuras oscuras de `presentacion/figuras/`) |

**Antes de exponer:** guardar el logo de la universidad como `notebook/logo_up.png` (el notebook lo muestra si existe) y verificar la fecha de la portada.

Regenerar: `pip install scikit-learn matplotlib nbformat nbconvert ipykernel python-pptx`, luego
`python tools/build_notebook.py && jupyter nbconvert --to notebook --execute --inplace notebook/knn_no_supervisado_digitos.ipynb` y `python tools/build_slides.py` (ejecutar los scripts desde `tools/`).
