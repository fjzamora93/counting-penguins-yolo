"""Alias de compatibilidad. Usar ``scripts/04_verify_image_label_pairs.py``."""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(
        str(Path(__file__).resolve().parent / "04_verify_image_label_pairs.py"),
        run_name="__main__",
    )
