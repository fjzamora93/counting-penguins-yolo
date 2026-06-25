# 04 — Etiquetas YOLO (fase 03)

## Objetivo

Convertir coordenadas geográficas del CSV en archivos de etiqueta **formato YOLO** normalizados `[class, cx, cy, w, h]` con valores en `[0, 1]`.

## Flujo en dos pasos

### Paso A — Etiquetas sin normalizar

Para cada subrecorte en `cut_tiles/`, filtra anotaciones cuyo centro cae dentro del `bounds` del GeoTIFF.

**Salida:** `coords/labels_sin_normalizar/*.txt`  
Columnas: `class x_center y_center width height` en **unidades geográficas**.

```python
from utils import yolo_labels

yolo_labels.generar_txt_yolo(
    subrecorte_dir="cut_tiles",
    csv_file="coords/yolo_coords.csv",
)
```

### Paso B — Normalización

Convierte a coordenadas relativas al subrecorte, con **flip del eje Y** (imagen vs. geográfico).

**Salida:** `coords/labels_normalized/*.txt`

```python
import pandas as pd
from utils import yolo_labels

df = pd.read_csv("coords/labels_sin_normalizar/ejemplo.txt", sep=" ", header=None)
yolo_labels.normalize_yolo_coords(
    tiff_file="cut_tiles/ejemplo.tiff",
    coords_sin_normalizar=df,
    output_file="coords/labels_normalized/ejemplo.txt",
)
```

## Formato YOLO esperado

Cada línea del `.txt` final:

```
0 0.512 0.483 0.02 0.03
```

- `0` — clase (única: pingüino)
- `cx, cy` — centro de la caja (0–1)
- `w, h` — ancho y alto (0–1)

## Notebook

[notebooks/03_etiquetas_yolo.ipynb](../notebooks/03_etiquetas_yolo.ipynb)

## Módulo

`utils/yolo_labels.py`

## Siguiente paso

[05 — Dataset train/val](05_dataset_train_val.md)
