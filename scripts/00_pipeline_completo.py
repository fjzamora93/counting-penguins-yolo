#!/usr/bin/env python3
"""
Script monolítico del pipeline de preparación del dataset (fases 01–04).

Equivalente al notebook ``notebooks/00_pipeline_completo.ipynb``. Ejecuta en
secuencia: recorte → etiquetas sin normalizar → normalización → copia a
``datasets/penguin_dataset/``.

**Antes de ejecutar**, configura ``ORTOMOSAICO_ROOT`` con la ruta a tus tiles.

Uso:
    python scripts/00_pipeline_completo.py

Recomendación: para aprendizaje y depuración, usar los notebooks numerados
``notebooks/01_`` … ``notebooks/04_`` en lugar de este script.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pandas as pd
from rasterio.errors import RasterioIOError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils import image_processing, yolo_labels  # noqa: E402

# --- Configuración: ajustar a tu entorno ---
ORTOMOSAICO_ROOT = os.environ.get(
    "ORTOMOSAICO_ROOT",
    r"G:\.shortcut-targets-by-id\1pYgV5EIk4-LapLNhlCwpQaDAzuqNffXG\doctorado_albert\conteo_pinguinos",
)
TILE_RANGE = range(14, 99)
TRAIN_VAL_RATIO = 9  # cada 10 muestras, 1 va a val

ORTOMOSAIC_COORDS = ROOT / "coords" / "yolo_coords.csv"
COORDS_SIN_NORM = ROOT / "coords" / "labels_sin_normalizar"
COORDS_NORM = ROOT / "coords" / "labels_normalized"
CUT_TILES = ROOT / "cut_tiles"
DATASET_IMG_TRAIN = ROOT / "datasets" / "penguin_dataset" / "images" / "train"
DATASET_IMG_VAL = ROOT / "datasets" / "penguin_dataset" / "images" / "val"
DATASET_LBL_TRAIN = ROOT / "datasets" / "penguin_dataset" / "labels" / "train"
DATASET_LBL_VAL = ROOT / "datasets" / "penguin_dataset" / "labels" / "val"


def fase_01_recorte() -> None:
    """Recorta tiles del ortomosaico y genera etiquetas por subrecorte."""
    COORDS_SIN_NORM.mkdir(parents=True, exist_ok=True)
    CUT_TILES.mkdir(parents=True, exist_ok=True)

    for n_tile in TILE_RANGE:
        try:
            print(f"\n\nRecortando tile {n_tile}...")
            print("_________________________________________________________")
            tiff_file = os.path.join(ORTOMOSAICO_ROOT, "recortes", f"recorte_{n_tile}.tif")
            if not os.path.isfile(tiff_file):
                continue

            img_info = image_processing.get_img_info(tiff_file)
            min_x, max_y = img_info["top_left"]
            max_x, min_y = img_info["bottom_right"]

            image_processing.crop_tile_into_subrecortes(
                tiff_file, str(CUT_TILES), coords_csv=str(ORTOMOSAIC_COORDS)
            )

            df = pd.read_csv(ORTOMOSAIC_COORDS, encoding="ISO-8859-1")
            filtered = df[
                (df["x_center"] >= min_x)
                & (df["x_center"] <= max_x)
                & (df["y_center"] >= min_y)
                & (df["y_center"] <= max_y)
            ]
            per_tile = ROOT / "coords" / "coords_per_tile"
            per_tile.mkdir(parents=True, exist_ok=True)
            filtered.to_csv(per_tile / f"coords_{n_tile}.csv", index=False)

            yolo_labels.generar_txt_yolo(subrecorte_dir=str(CUT_TILES))
        except (RasterioIOError, FileNotFoundError) as e:
            print(f"Omitido tile {n_tile}: {e}")
        except Exception as e:
            print(f"Error en tile {n_tile}: {e}")


def fase_03_normalizar() -> None:
    """Normaliza etiquetas geográficas al formato YOLO."""
    COORDS_NORM.mkdir(parents=True, exist_ok=True)
    for file in os.listdir(COORDS_SIN_NORM):
        df = pd.read_csv(COORDS_SIN_NORM / file, sep=" ", header=None)
        stem = os.path.splitext(file)[0]
        subrecorte = CUT_TILES / f"{stem}.tiff"
        print(f"Normalizando {file}...")
        yolo_labels.normalize_yolo_coords(
            tiff_file=str(subrecorte),
            coords_sin_normalizar=df,
            output_file=str(COORDS_NORM / file),
        )


def fase_04_train_val() -> None:
    """Copia pares imagen/etiqueta a train y val (90/10 aprox.)."""
    for d in (DATASET_IMG_TRAIN, DATASET_IMG_VAL, DATASET_LBL_TRAIN, DATASET_LBL_VAL):
        d.mkdir(parents=True, exist_ok=True)

    counter = 0
    for img in os.listdir(CUT_TILES):
        stem = os.path.splitext(img)[0]
        txt_path = COORDS_NORM / f"{stem}.txt"
        if not txt_path.is_file() or txt_path.stat().st_size == 0:
            print(f"Omitido {img}: etiqueta vacía o inexistente.")
            continue

        img_src = CUT_TILES / img
        if counter >= TRAIN_VAL_RATIO:
            shutil.copy(img_src, DATASET_IMG_VAL / img)
            shutil.copy(txt_path, DATASET_LBL_VAL / f"{stem}.txt")
            counter = 0
        else:
            shutil.copy(img_src, DATASET_IMG_TRAIN / img)
            shutil.copy(txt_path, DATASET_LBL_TRAIN / f"{stem}.txt")
            counter += 1


def main() -> int:
    print("=== Fase 01: Recorte ===")
    fase_01_recorte()
    print("\n=== Fase 03: Normalización ===")
    fase_03_normalizar()
    print("\n=== Fase 04: Train/Val ===")
    fase_04_train_val()
    print("\nListo. Ejecuta después: python scripts/05_convert_dataset_to_rgb.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
