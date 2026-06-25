# 08 — Denormalizar coordenadas (fase 06)

## Objetivo

Tras la inferencia, YOLO devuelve cajas en **coordenadas normalizadas** relativas a cada subrecorte. Este paso las convierte de vuelta a **coordenadas geográficas** (CRS del ortomosaico) para mapas, GIS o conteo por colonia.

## Operación inversa

La normalización en fase 03 hace:

1. Escalar `x, y` al rango del subrecorte en CRS.
2. Invertir el eje Y (origen arriba en imagen).

La denormalización revierte exactamente eso.

## API

```python
import pandas as pd
from utils import geo_coordinates

df = pd.read_csv("prediccion.txt", sep=" ", header=None)
geo_coordinates.denormalize_yolo_coords(
    tiff_file="cut_tiles/tile_13_subrecorte_316.tiff",
    coords_normalizadas=df,
    output_file="salida/coords_geograficas.txt",
)
```

## Notebook

[notebooks/06_denormalizar_coordenadas.ipynb](../notebooks/06_denormalizar_coordenadas.ipynb)

## Módulo

`utils/geo_coordinates.py` — función `denormalize_yolo_coords`.

## Alias legado

`utils/reverse_pixel.py` reexporta el mismo módulo.
