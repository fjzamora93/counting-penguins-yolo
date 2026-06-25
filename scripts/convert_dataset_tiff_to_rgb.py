"""Alias de compatibilidad. Usar ``scripts/05_convert_dataset_to_rgb.py``."""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(
        str(Path(__file__).resolve().parent / "05_convert_dataset_to_rgb.py"),
        run_name="__main__",
    )
