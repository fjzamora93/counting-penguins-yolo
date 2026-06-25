"""
Conversión de GeoTIFF multibanda a RGB (3 bandas) para YOLO.

Usado en:
- Fase **04** — dataset de entrenamiento (``scripts/05_convert_dataset_to_rgb.py``).
- Fase **07** — inferencia sobre imágenes nuevas (``inferencia/01_convert_to_rgb.py``).
"""

from __future__ import annotations

from pathlib import Path

import rasterio


def convert_tiff_to_rgb_file(input_path: Path, output_path: Path | None = None) -> bool:
    """
    Convierte un TIFF de 4+ bandas a RGB de 3 bandas.

    Args:
        input_path: Archivo de entrada.
        output_path: Destino. Si es ``None``, sobrescribe ``input_path`` in-place.

    Returns:
        ``True`` si se realizó conversión; ``False`` si ya tenía ≤3 bandas.
    """
    target = output_path or input_path

    with rasterio.open(input_path) as src:
        if src.count <= 3:
            if output_path and output_path != input_path:
                data = src.read()
                profile = src.profile.copy()
                with rasterio.open(target, "w", **profile) as dst:
                    dst.write(data)
            return False

        data = src.read()[:3]
        profile = src.profile.copy()
        profile["count"] = 3
        profile["photometric"] = "RGB"

    if output_path is None or output_path == input_path:
        tmp = input_path.with_name(input_path.name + ".rgb_tmp")
        try:
            with rasterio.open(tmp, "w", **profile) as dst:
                dst.write(data)
            tmp.replace(input_path)
        except Exception:
            if tmp.exists():
                tmp.unlink()
            raise
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        try:
            with rasterio.open(tmp, "w", **profile) as dst:
                dst.write(data)
            tmp.replace(target)
        except Exception:
            if tmp.exists():
                tmp.unlink()
            raise

    return True
