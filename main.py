"""
Punto de entrada legado.

Preferir ejecutar directamente::

    python scripts/00_pipeline_completo.py
"""

from __future__ import annotations

import runpy
from pathlib import Path

if __name__ == "__main__":
    script = Path(__file__).resolve().parent / "scripts" / "00_pipeline_completo.py"
    runpy.run_path(str(script), run_name="__main__")
