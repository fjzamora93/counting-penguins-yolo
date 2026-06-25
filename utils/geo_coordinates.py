"""
Conversión inversa: de etiquetas YOLO normalizadas a coordenadas geográficas.

Fase del pipeline: **06 — Denormalizar coordenadas**.

Tras la inferencia, las detecciones de YOLO están en coordenadas normalizadas
relativas a cada subrecorte. Este módulo revierte esa transformación para
obtener posiciones en el CRS del ortomosaico (p. ej. EPSG:4326).
"""

from __future__ import annotations

import os

import pandas as pd
import rasterio


def denormalize_yolo_coords(
    tiff_file: str,
    coords_normalizadas: pd.DataFrame,
    output_file: str,
) -> None:
    """
    Convierte coordenadas YOLO ``[0, 1]`` de vuelta a unidades geográficas.

    Es la operación inversa de :func:`utils.yolo_labels.normalize_yolo_coords`.

    Args:
        tiff_file: GeoTIFF de referencia (mismo subrecorte usado al entrenar).
        coords_normalizadas: DataFrame con columnas
            ``[class, x_center, y_center, width, height]`` normalizadas.
        output_file: Ruta del CSV/TXT de salida en coordenadas geográficas.
    """
    with rasterio.open(tiff_file) as src:
        transform = src.transform
        width, height = src.width, src.height
        top_left = transform * (0, 0)
        bottom_right = transform * (src.width, src.height)
        min_x, max_y = top_left
        max_x, min_y = bottom_right

    coords_denormalizadas = coords_normalizadas.copy()
    coords_denormalizadas.iloc[:, 1] = (
        coords_normalizadas.iloc[:, 1] * (max_x - min_x) + min_x
    )
    coords_denormalizadas.iloc[:, 2] = max_y - (
        coords_normalizadas.iloc[:, 2] * (max_y - min_y)
    )
    coords_denormalizadas.iloc[:, 3] = coords_normalizadas.iloc[:, 3] * width
    coords_denormalizadas.iloc[:, 4] = coords_normalizadas.iloc[:, 4] * height

    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    coords_denormalizadas.to_csv(output_file, index=False, header=False, sep=" ")
