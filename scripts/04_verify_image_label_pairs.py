#!/usr/bin/env python3
"""
Fase 04 — Verificar pares imagen/etiqueta en el dataset YOLO.

Elimina archivos huérfanos: imágenes sin ``.txt`` correspondiente o etiquetas
sin imagen. Útil tras copiar manualmente a ``datasets/penguin_dataset/``.

Uso:
    python scripts/04_verify_image_label_pairs.py
    python scripts/04_verify_image_label_pairs.py --split val
    python scripts/04_verify_image_label_pairs.py --dry-run
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "datasets" / "penguin_dataset"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}


def verify_and_clean(
    img_dir: Path,
    label_dir: Path,
    *,
    dry_run: bool = False,
) -> tuple[int, int]:
    """
    Sincroniza carpetas de imágenes y etiquetas por nombre base.

    Returns:
        Tupla ``(imágenes_eliminadas, etiquetas_eliminadas)``.
    """
    img_files = [f for f in img_dir.iterdir() if f.suffix.lower() in IMAGE_EXTENSIONS]
    label_files = list(label_dir.glob("*.txt"))

    img_names = {f.stem for f in img_files}
    label_names = {f.stem for f in label_files}

    removed_images = 0
    removed_labels = 0

    for img_file in img_files:
        if img_file.stem not in label_names:
            if dry_run:
                print(f"[dry-run] Eliminaría imagen sin etiqueta: {img_file}")
            else:
                img_file.unlink()
                print(f"Eliminada imagen sin etiqueta: {img_file}")
            removed_images += 1

    for label_file in label_files:
        if label_file.stem not in img_names:
            if dry_run:
                print(f"[dry-run] Eliminaría etiqueta sin imagen: {label_file}")
            else:
                label_file.unlink()
                print(f"Eliminada etiqueta sin imagen: {label_file}")
            removed_labels += 1

    return removed_images, removed_labels


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        choices=("train", "val", "both"),
        default="both",
        help="Partición del dataset a revisar (por defecto: ambas).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Solo mostrar qué se eliminaría, sin borrar archivos.",
    )
    args = parser.parse_args()

    splits = ("train", "val") if args.split == "both" else (args.split,)
    total_img = total_lbl = 0

    for split in splits:
        img_dir = DATASET / "images" / split
        label_dir = DATASET / "labels" / split
        if not img_dir.is_dir() or not label_dir.is_dir():
            print(f"Omitido {split}: no existen {img_dir} o {label_dir}")
            continue
        n_img, n_lbl = verify_and_clean(img_dir, label_dir, dry_run=args.dry_run)
        total_img += n_img
        total_lbl += n_lbl
        print(f"{split}: {n_img} imágenes, {n_lbl} etiquetas sin par.")

    print(f"Total: {total_img} imágenes, {total_lbl} etiquetas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
