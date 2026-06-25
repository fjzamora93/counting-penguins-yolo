"""
Procesamiento de ortomosaicos GeoTIFF para el pipeline de conteo de pingüinos.

Fase del pipeline: **01 — Recorte de tiles** (y opcionalmente **02 — Negativos**).

Este módulo se encarga de:
- Leer metadatos geoespaciales de tiles grandes del ortomosaico.
- Recortar ventanas de 640×640 px con solapamiento.
- Filtrar subrecortes que contienen al menos una anotación.
- Exportar TIFF en RGB (3 bandas), requisito de YOLO.

Salidas típicas:
- ``cut_tiles/`` — subrecortes con pingüinos.
- ``negatives/`` — subrecortes sin anotaciones (entrenamiento con fondos).
"""

from __future__ import annotations

import os
from typing import Tuple

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window


def ensure_rgb_channels(array: np.ndarray, profile: dict) -> Tuple[np.ndarray, dict]:
    """
    Reduce GeoTIFF de 4+ bandas a RGB (3 bandas).

    YOLO y los pesos preentrenados esperan tensores ``[B, 3, H, W]``. Los
    ortomosaicos suelen tener 4 bandas (RGBA u ortofoto multibanda).

    Args:
        array: Matriz ``(bandas, alto, ancho)`` leída con ``src.read()``.
        profile: Perfil rasterio del GeoTIFF de salida.

    Returns:
        Tupla ``(array_rgb, profile_actualizado)``.
    """
    if array.ndim != 3:
        return array, profile
    out_profile = profile.copy()
    if array.shape[0] > 3:
        array = array[:3, :, :].copy()
        out_profile["count"] = 3
    return array, out_profile


def get_img_info(img_path: str) -> dict:
    """
    Lee un GeoTIFF y devuelve metadatos y esquinas geográficas.

    Imprime en consola el perfil rasterio y las coordenadas de las esquinas
    superior izquierda e inferior derecha.

    Args:
        img_path: Ruta al archivo ``.tif`` / ``.tiff``.

    Returns:
        Diccionario con ``width``, ``height``, ``crs``, esquinas, ``transform``
        y el resto de claves del perfil rasterio.
    """
    img_dict: dict = {}

    with rasterio.open(img_path) as src:
        transform = src.transform
        top_left = (transform.c, transform.f)
        top_right = transform * (src.width, 0)
        bottom_left = transform * (0, src.height)
        bottom_right = transform * (src.width, src.height)
        width, height = src.width, src.height
        crs = src.crs

        print("Metadata:")
        print("---------")
        for key, value in src.profile.items():
            print(f"{key}: {value}")

        print("\nCoordenadas de las esquinas de la imagen:")
        print("TOP LEFT:", top_left)
        print("BOTTOM RIGHT:", bottom_right)

        img_dict["metadata"] = src.meta
        img_dict["top_left"] = top_left
        img_dict["top_right"] = top_right
        img_dict["bottom_left"] = bottom_left
        img_dict["bottom_right"] = bottom_right
        img_dict["width"] = width
        img_dict["Height"] = height
        img_dict["crs"] = crs
        for key, value in src.profile.items():
            img_dict[key] = value

    return img_dict


def crop_tile_into_subrecortes(
    tiff_file: str,
    output_dir: str,
    coords_csv: str = "./coords/yolo_coords.csv",
    tile_size: int = 640,
    overlap: int = 128,
    is_negative: bool = False,
) -> None:
    """
    Recorta un tile del ortomosaico en subrecortes cuadrados con solapamiento.

    Modo positivo (``is_negative=False``): guarda solo ventanas 640×640 que
    contienen al menos una coordenada del CSV y descarta el resto.

    Modo negativo (``is_negative=True``): guarda ventanas **sin** coordenadas
    y crea un ``.txt`` vacío en ``coords/negatives/`` por cada una.

    Args:
        tiff_file: Ruta al tile grande (GeoTIFF).
        output_dir: Carpeta de salida (p. ej. ``cut_tiles`` o ``negatives``).
        coords_csv: CSV con columnas ``class, x_center, y_center, width, height``
            en coordenadas geográficas (CRS del raster).
        tile_size: Lado del recorte en píxeles (por defecto 640).
        overlap: Solapamiento entre ventanas adyacentes en píxeles.
        is_negative: Si ``True``, extrae muestras de fondo sin pingüinos.
    """
    coords_df = pd.read_csv(
        coords_csv,
        header=None,
        names=["class", "x_center", "y_center", "width", "height"],
    )
    coords_df["x_center"] = pd.to_numeric(coords_df["x_center"], errors="coerce")
    coords_df["y_center"] = pd.to_numeric(coords_df["y_center"], errors="coerce")
    coords_df = coords_df.dropna(subset=["x_center", "y_center"])

    with rasterio.open(tiff_file) as src:
        height = src.height
        transform = src.transform

    step = tile_size - overlap
    os.makedirs(output_dir, exist_ok=True)

    with rasterio.open(tiff_file) as src:
        for upper in range(0, height, step):
            for left in range(0, src.width, step):
                lower = min(upper + tile_size, height)
                right = min(left + tile_size, src.width)

                window = Window(left, upper, right - left, lower - upper)
                cropped_image = src.read(window=window)

                top_left_coords = rasterio.transform.xy(transform, upper, left, offset="ul")
                min_x, max_y = top_left_coords

                filtered_coords = coords_df[
                    (coords_df["x_center"] >= min_x)
                    & (coords_df["x_center"] <= min_x + (right - left) * transform.a)
                    & (coords_df["y_center"] <= max_y)
                    & (coords_df["y_center"] >= max_y - (lower - upper) * abs(transform.e))
                ]

                cropped_meta = src.meta.copy()
                cropped_meta.update(
                    {
                        "height": lower - upper,
                        "width": right - left,
                        "transform": rasterio.windows.transform(window, src.transform),
                    }
                )

                imagename = os.path.splitext(os.path.basename(tiff_file))[0]
                filename = f"{imagename}_{min_x}_{max_y}.tiff"
                output_path = os.path.join(output_dir, filename)

                if is_negative:
                    txt_output_dir = os.path.join("coords", "negatives")
                    os.makedirs(txt_output_dir, exist_ok=True)
                    if filtered_coords.empty:
                        cropped_image, cropped_meta = ensure_rgb_channels(cropped_image, cropped_meta)
                        with rasterio.open(output_path, "w", **cropped_meta) as dst:
                            dst.write(cropped_image)
                        txt_file_path = os.path.join(
                            txt_output_dir,
                            os.path.basename(output_path).replace(".tiff", ".txt"),
                        )
                        with open(txt_file_path, "w", encoding="utf-8"):
                            pass
                else:
                    if (
                        filtered_coords.empty
                        or cropped_image.shape[1] != tile_size
                        or cropped_image.shape[2] != tile_size
                    ):
                        continue

                    cropped_image, cropped_meta = ensure_rgb_channels(cropped_image, cropped_meta)
                    with rasterio.open(output_path, "w", **cropped_meta) as dst:
                        dst.write(cropped_image)


def crop_tile_horizontal_flip(
    tiff_file: str,
    output_dir: str,
    coords_csv: str = "./coords/yolo_coords.csv",
    tile_size: int = 640,
    overlap: int = 256,
    is_negative: bool = False,
) -> None:
    """
  Variante alternativa de recorte (nomenclatura distinta en nombres de archivo).

    Usa ``{tile}_{fila}_{columna}.tiff`` en lugar de coordenadas geográficas
    en el nombre. Conservada por compatibilidad con experimentos antiguos.

    Preferir :func:`crop_tile_into_subrecortes` en flujos nuevos.
    """
    coords_df = pd.read_csv(
        coords_csv,
        header=None,
        names=["class", "x_center", "y_center", "width", "height"],
    )
    coords_df["x_center"] = pd.to_numeric(coords_df["x_center"], errors="coerce")
    coords_df["y_center"] = pd.to_numeric(coords_df["y_center"], errors="coerce")
    coords_df = coords_df.dropna(subset=["x_center", "y_center"])

    with rasterio.open(tiff_file) as src:
        width = src.width
        height = src.height
        transform = src.transform

    step = tile_size - overlap
    os.makedirs(output_dir, exist_ok=True)

    with rasterio.open(tiff_file) as src:
        for upper in range(0, height, step):
            for left in range(0, width, step):
                lower = min(upper + tile_size, height)
                right = min(left + tile_size, width)
                window = Window(left, upper, right - left, lower - upper)
                cropped_image = src.read(window=window)

                min_x, min_y, max_x, max_y = src.bounds
                filtered_coords = coords_df[
                    (coords_df["x_center"] >= min_x)
                    & (coords_df["x_center"] <= min_x + (right - left) * transform.a)
                    & (coords_df["y_center"] <= max_y)
                    & (coords_df["y_center"] >= max_y - (lower - upper) * abs(transform.e))
                ]

                print(f"Recorte: ({upper}, {left}), Coordenadas encontradas: {len(filtered_coords)}")

                cropped_meta = src.meta.copy()
                cropped_meta.update(
                    {
                        "height": lower - upper,
                        "width": right - left,
                        "transform": rasterio.windows.transform(window, src.transform),
                    }
                )

                imagename = os.path.splitext(os.path.basename(tiff_file))[0]
                filename = f"{imagename}_{upper}_{left}.tiff"
                output_path = os.path.join(output_dir, filename)

                if is_negative:
                    if filtered_coords.empty:
                        cropped_image, cropped_meta = ensure_rgb_channels(cropped_image, cropped_meta)
                        with rasterio.open(output_path, "w", **cropped_meta) as dst:
                            dst.write(cropped_image)
                else:
                    if not filtered_coords.empty:
                        cropped_image, cropped_meta = ensure_rgb_channels(cropped_image, cropped_meta)
                        with rasterio.open(output_path, "w", **cropped_meta) as dst:
                            dst.write(cropped_image)
                    else:
                        print(f"Recorte vacío: {filename}")
