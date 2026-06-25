# 02 — Recorte de tiles (fase 01)

## Objetivo

Partir de **tiles grandes** del ortomosaico (p. ej. `recorte_52.tif`) y generar **subrecortes 640×640 px** con solapamiento, guardando solo los que contienen al menos un pingüino anotado.

## Entradas

| Recurso | Ubicación típica |
|---------|------------------|
| Tiles del ortomosaico | Ruta local o red (`ORTOMOSAICO_ROOT/recortes/`) |
| Coordenadas maestras | `coords/yolo_coords.csv` |

Formato del CSV: `class, x_center, y_center, width, height` en **coordenadas geográficas** (CRS del raster, p. ej. EPSG:4326).

## Salidas

| Carpeta | Contenido |
|---------|-----------|
| `cut_tiles/` | GeoTIFF 640×640 con pingüinos (3 bandas RGB) |
| `coords/coords_per_tile/` | *(opcional)* CSV filtrado por tile grande |

## Cómo ejecutarlo

**Notebook recomendado:** [notebooks/01_recorte_tiles.ipynb](../notebooks/01_recorte_tiles.ipynb)

**API Python:**

```python
from utils import image_processing

image_processing.crop_tile_into_subrecortes(
    tiff_file="ruta/al/recorte_52.tif",
    output_dir="cut_tiles",
    coords_csv="coords/yolo_coords.csv",
    tile_size=640,
    overlap=128,
)
```

### Parámetros clave

- `tile_size=640` — tamaño de ventana (compatible con YOLO).
- `overlap=128` — solapamiento para no perder pingüinos en bordes.
- `is_negative=False` — solo recortes **con** anotaciones (ver fase 02 para negativos).

## Notas técnicas

- Se usa **rasterio** para conservar georreferenciación en cada subrecorte.
- Los TIFF se exportan en **RGB (3 bandas)**; YOLO no acepta 4 canales.
- Ajusta `path_doctorado` / `ORTOMOSAICO_ROOT` en el notebook a tu disco (las rutas `G:\...` son de Google Drive en Windows).

## Módulo relacionado

`utils/image_processing.py` — funciones `get_img_info`, `crop_tile_into_subrecortes`, `ensure_rgb_channels`.

## Siguiente paso

- Con pingüinos: [04 — Etiquetas YOLO](04_etiquetas_yolo.md)
- Sin pingüinos (opcional): [03 — Negativos](03_negativos.md)
