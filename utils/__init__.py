"""
Utilidades del pipeline de conteo de pingüinos con YOLO.

Módulos principales (usar estos nombres en código nuevo):
- ``image_processing`` — recorte de ortomosaicos (fase 01–02).
- ``yolo_labels`` — etiquetas YOLO (fase 03).
- ``geo_coordinates`` — denormalización geográfica (fase 06).
- ``tiff_rgb`` — conversión a 3 bandas para YOLO.

Los módulos ``img_fun``, ``yolo_fun`` y ``reverse_pixel`` se mantienen como
alias de compatibilidad con notebooks antiguos.
"""

from utils import geo_coordinates, image_processing, tiff_rgb, yolo_labels

__all__ = [
    "geo_coordinates",
    "image_processing",
    "tiff_rgb",
    "yolo_labels",
]
