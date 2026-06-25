#!/usr/bin/env python3
"""
Fase 05 — Convertir imágenes del dataset de entrenamiento a RGB (3 bandas).

YOLO espera tensores ``[B, 3, H, W]``. Los GeoTIFF del ortomosaico suelen
tener 4 bandas; sin esta conversión el entrenamiento falla con::

    RuntimeError: expected input to have 3 channels, but got 4 channels instead

Uso (desde la raíz del repositorio):
    python scripts/05_convert_dataset_to_rgb.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.tiff_rgb import convert_tiff_to_rgb_file  # noqa: E402

IMAGE_ROOT = ROOT / "datasets" / "penguin_dataset" / "images"
LABELS_ROOT = ROOT / "datasets" / "penguin_dataset" / "labels"


def main() -> int:
    if not IMAGE_ROOT.is_dir():
        print(f"No existe {IMAGE_ROOT}", file=sys.stderr)
        return 1

    tiffs = [
        p
        for split in ("train", "val")
        for p in (IMAGE_ROOT / split).iterdir()
        if p.suffix.lower() in (".tif", ".tiff")
    ]
    if not tiffs:
        print(f"No hay TIFF en {IMAGE_ROOT}/{{train,val}}")
        return 0

    n_changed = 0
    for path in tqdm(tiffs, desc="RGB (3 bandas)"):
        if convert_tiff_to_rgb_file(path):
            n_changed += 1
    print(f"Archivos convertidos (4+ → 3 bandas): {n_changed} / {len(tiffs)}")

    if LABELS_ROOT.is_dir():
        for cache in LABELS_ROOT.rglob("*.cache"):
            cache.unlink(missing_ok=True)
            print(f"Eliminado caché: {cache.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
