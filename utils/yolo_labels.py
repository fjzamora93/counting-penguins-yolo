"""
Generación y normalización de etiquetas YOLO a partir de coordenadas geográficas.

Fase del pipeline: **03 — Etiquetas YOLO**.

Flujo:
1. :func:`generar_txt_yolo` — asigna anotaciones geográficas a cada subrecorte
   y escribe ``coords/labels_sin_normalizar/*.txt``.
2. :func:`normalize_yolo_coords` — convierte a formato YOLO normalizado
   ``[class, cx, cy, w, h]`` con valores en ``[0, 1]`` en
   ``coords/labels_normalized/*.txt``.
"""

from __future__ import annotations

import os

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import pandas as pd
import rasterio
from PIL import Image
from tqdm import tqdm


def generar_txt_yolo(
    subrecorte_dir: str,
    csv_file: str = "coords/yolo_coords.csv",
    coords_dir: str = "coords/labels_sin_normalizar",
) -> None:
    """
    Crea un ``.txt`` por subrecorte con anotaciones en coordenadas geográficas.

    Para cada imagen en ``subrecorte_dir``, filtra las filas del CSV cuyo
    ``(x_center, y_center)`` cae dentro del ``bounds`` del GeoTIFF y guarda
    las columnas ``class, x_center, y_center, width, height`` sin normalizar.

    Args:
        subrecorte_dir: Carpeta con subrecortes (``cut_tiles/``).
        csv_file: CSV maestro de anotaciones. Puede incluir columna ``tile``;
            si el CSV tiene cabecera, se omite la primera fila.
        coords_dir: Carpeta de salida para los ``.txt`` sin normalizar.
    """
    data = pd.read_csv(
        csv_file,
        names=["class", "x_center", "y_center", "width", "height", "tile"],
        skiprows=1,
    )
    data["x_center"] = pd.to_numeric(data["x_center"])
    data["y_center"] = pd.to_numeric(data["y_center"])
    data["width"] = pd.to_numeric(data["width"])
    data["height"] = pd.to_numeric(data["height"])

    os.makedirs(coords_dir, exist_ok=True)

    image_files = [
        f
        for f in os.listdir(subrecorte_dir)
        if f.endswith((".tif", ".png", ".tiff", ".jpg"))
    ]
    if not image_files:
        print("No se encontraron imágenes en el directorio especificado.")
        return

    for image_file in tqdm(image_files, desc="Generando archivos .txt"):
        image_path = os.path.join(subrecorte_dir, image_file)
        with rasterio.open(image_path) as src:
            xmin, ymin, xmax, ymax = src.bounds

        filtered_data = data[
            (data["x_center"] >= xmin)
            & (data["x_center"] <= xmax)
            & (data["y_center"] >= ymin)
            & (data["y_center"] <= ymax)
        ]

        if not filtered_data.empty:
            output_path = os.path.join(coords_dir, f"{os.path.splitext(image_file)[0]}.txt")
            filtered_data[["class", "x_center", "y_center", "width", "height"]].to_csv(
                output_path, sep=" ", index=False, header=False
            )

    print(f"Archivos .txt generados en {coords_dir}")


def normalize_yolo_coords(
    tiff_file: str,
    coords_sin_normalizar: pd.DataFrame,
    output_file: str,
) -> None:
    """
    Normaliza coordenadas geográficas al formato YOLO ``[0, 1]``.

    Aplica corrección del eje Y (origen arriba en imagen vs. geográfico) antes
    de escribir el archivo de etiquetas listo para entrenar.

    Args:
        tiff_file: Subrecorte GeoTIFF de referencia (define extensión y CRS).
        coords_sin_normalizar: DataFrame con columnas
            ``[class, x_center, y_center, width, height]`` en unidades del CRS.
        output_file: Ruta del ``.txt`` normalizado de salida.
    """
    with rasterio.open(tiff_file) as src:
        transform = src.transform
        width, height = src.width, src.height
        top_left = transform * (0, 0)
        bottom_right = transform * (src.width, src.height)
        min_x, max_y = top_left
        max_x, min_y = bottom_right

    coords_sin_normalizar = coords_sin_normalizar[
        (coords_sin_normalizar[1] >= min_x)
        & (coords_sin_normalizar[1] <= max_x)
        & (coords_sin_normalizar[2] >= min_y)
        & (coords_sin_normalizar[2] <= max_y)
    ]

    coords_sin_normalizar.iloc[:, 1] = (coords_sin_normalizar.iloc[:, 1] - min_x) / (
        max_x - min_x
    )
    coords_sin_normalizar.iloc[:, 2] = (max_y - coords_sin_normalizar.iloc[:, 2]) / (
        max_y - min_y
    )
    coords_sin_normalizar.iloc[:, 3] = coords_sin_normalizar.iloc[:, 3] / width
    coords_sin_normalizar.iloc[:, 4] = coords_sin_normalizar.iloc[:, 4] / height

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    coords_sin_normalizar.to_csv(output_file, index=False, header=False, sep=" ")


def visualizar_cajas(
    imagen_path: str,
    coords_normalizadas: pd.DataFrame,
    ancho_imagen: int,
    alto_imagen: int,
) -> None:
    """
    Dibuja cajas YOLO normalizadas sobre una imagen (depuración visual).

    Nota: función experimental; puede requerir ajustes según el formato TIFF.
    """
    imagen = Image.open(imagen_path)
    _, ax = plt.subplots(1)
    ax.imshow(imagen)

    for _, row in coords_normalizadas.iterrows():
        x_center, y_center, width, height = row[0], row[1], row[2], row[3]
        x_center_px = x_center * ancho_imagen
        y_center_px = y_center * alto_imagen
        width_px = width * ancho_imagen
        height_px = height * alto_imagen
        top_left_x = x_center_px - (width_px / 2)
        top_left_y = y_center_px - (height_px / 2)
        rect = patches.Rectangle(
            (top_left_x, top_left_y),
            width_px,
            height_px,
            linewidth=2,
            edgecolor="red",
            facecolor="none",
        )
        ax.add_patch(rect)

    plt.show()


def draw_boxes(
    image_path: str,
    coords_df: pd.DataFrame,
    box_width: int = 30,
    box_height: int = 30,
) -> None:
    """
    Dibuja cajas de tamaño fijo en coordenadas de píxel (depuración).

    Nota: función experimental para validar correspondencia imagen–etiqueta.
    """
    img = plt.imread(image_path)
    _, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(img)
    img_height, img_width, _ = img.shape

    for _, row in coords_df.iterrows():
        x_center = row[1]
        y_center = row[2]
        x = x_center - (box_width / 2)
        y = y_center - (box_height / 2)
        top_left_x = x
        top_left_y = y
        bottom_right_x = x + box_width
        bottom_right_y = y + box_height

        print("Esquinas de la caja:")
        print(f"  - Esquina superior izquierda: ({top_left_x}, {top_left_y})")
        print(f"  - Esquina inferior derecha: ({bottom_right_x}, {bottom_right_y})")

        if (
            top_left_x >= 0
            and top_left_y >= 0
            and bottom_right_x <= img_width
            and bottom_right_y <= img_height
        ):
            print("La caja está dentro de la imagen.")
        else:
            print("¡La caja está fuera de los límites de la imagen!")

        box = patches.Rectangle(
            (x, y), box_width, box_height, linewidth=1, edgecolor="red", facecolor="none"
        )
        ax.add_patch(box)

    plt.axis("off")
    plt.show()
