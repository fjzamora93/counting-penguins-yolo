#!/usr/bin/env python3
"""
Fase 07 — Convertir imágenes de inferencia de 4 bandas a RGB (3 bandas).

Coloca los TIFF en ``inferencia/imgs/``. Las versiones RGB se guardan en
``inferencia/imgs_rgb/``.

Uso:
    python inferencia/01_convert_to_rgb.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.tiff_rgb import convert_tiff_to_rgb_file  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "imgs"
OUTPUT_DIR = BASE_DIR / "imgs_rgb"


def main() -> int:
    if not IMAGE_DIR.exists():
        print(f"Error: no existe {IMAGE_DIR}")
        return 1

    OUTPUT_DIR.mkdir(exist_ok=True)
    tiffs = list(IMAGE_DIR.glob("*.tif")) + list(IMAGE_DIR.glob("*.tiff"))
    if not tiffs:
        print(f"No hay .tif/.tiff en {IMAGE_DIR}")
        return 0

    n_changed = 0
    for path in tqdm(tiffs, desc="Convirtiendo a RGB (3 bandas)"):
        out = OUTPUT_DIR / path.name
        if convert_tiff_to_rgb_file(path, out):
            n_changed += 1
        elif not out.exists():
            convert_tiff_to_rgb_file(path, out)

    print(f"\nConversión terminada: {n_changed} / {len(tiffs)} con 4→3 bandas")
    print(f"Salida: {OUTPUT_DIR.resolve()}")
    print("\nSiguiente paso — ver documentation/07_inferencia.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
