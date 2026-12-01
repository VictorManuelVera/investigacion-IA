"""Validación independiente del escritor (OPCIONAL, no forma parte de la exposición).

El notebook usa load_digits (1.797 imágenes de 13 escritores) y reparte base/consultas al azar, de modo que un mismo
escritor puede aparecer en ambos lados. La UCI publica el conjunto original ya separado por escritores:
  optdigits.tra = 3.823 imágenes de 30 personas (base)   |   optdigits.tes = 1.797 imágenes de otras 13 personas (consultas)
Este script mide Precision@5 con esa separación y la compara con la partición aleatoria del notebook.

Uso (Colab/PC con internet):   python validacion_por_escritor.py            # descarga el .zip de la UCI
                               python validacion_por_escritor.py --dir ruta # usa optdigits.tra/.tes ya descargados
"""
import argparse, io, os, urllib.request, zipfile
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestNeighbors

URL = "https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip"

def leer(texto):
    M = np.loadtxt(io.StringIO(texto), delimiter=",", dtype=int)      # 64 píxeles + etiqueta
    return M[:, :64].astype(float), M[:, 64]

def cargar(dir_):
    if dir_:
        return [leer(open(os.path.join(dir_, f)).read()) for f in ("optdigits.tra", "optdigits.tes")]
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL, timeout=60).read()))
    return [leer(z.read(f).decode()) for f in ("optdigits.tra", "optdigits.tes")]

def p_at_k(Xb, yb, Xq, yq, k=5):
    _, i = NearestNeighbors(n_neighbors=k).fit(Xb).kneighbors(Xq)
    return (yb[i] == yq[:, None]).mean() * 100

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dir"); a = ap.parse_args()
    (Xtr, ytr), (Xte, yte) = cargar(a.dir)
    print(f"Base (tra): {Xtr.shape} · Consultas (tes): {Xte.shape}")
    print(f"Precision@5, base de 30 escritores -> consultas de 13 escritores DISTINTOS: {p_at_k(Xtr, ytr, Xte, yte):.1f} %")
    A, B, ya, yb = train_test_split(Xte, yte, test_size=0.2, stratify=yte, random_state=42)
    print(f"Precision@5, partición aleatoria 80/20 dentro de los 13 escritores (como el notebook): {p_at_k(A, ya, B, yb):.1f} %")
