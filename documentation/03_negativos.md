# 03 — Imágenes negativas (fase 02, opcional)

## Objetivo

Añadir al entrenamiento **subrecortes sin pingüinos** para que el modelo aprenda a no detectar fondo (roca, nieve, sombras) como pingüinos.

## Cuándo usarlo

Opcional pero recomendable si hay muchos **falsos positivos** en inferencia.

## Entradas / salidas

| Entrada | Salida |
|---------|--------|
| Mismo ortomosaico y `coords/yolo_coords.csv` | `negatives/` — TIFF sin anotaciones |
| | `coords/negatives/*.txt` — archivos vacíos |

## Cómo ejecutarlo

**Notebook:** [notebooks/02_obtencion_negativos.ipynb](../notebooks/02_obtencion_negativos.ipynb)

```python
from utils import image_processing

image_processing.crop_tile_into_subrecortes(
    tiff_file="ruta/al/recorte.tif",
    output_dir="negatives",
    coords_csv="coords/yolo_coords.csv",
    is_negative=True,   # guarda ventanas SIN coordenadas
)
```

Los negativos se incorporan al dataset en la **fase 04** junto con las imágenes positivas de `cut_tiles/`.

## Siguiente paso

[04 — Etiquetas YOLO](04_etiquetas_yolo.md)
