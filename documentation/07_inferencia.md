# 07 — Inferencia (fase 07)

## Objetivo

Aplicar el modelo entrenado (`best.pt`) sobre **nuevos subrecortes** del ortomosaico y obtener cajas de detección.

## Carpeta `inferencia/`

```
inferencia/
├── best.pt                 # copiar aquí el mejor peso del entrenamiento
├── imgs/                   # TIFF de entrada (4 bandas)
├── imgs_rgb/               # TIFF RGB generados por el script
├── 01_convert_to_rgb.py
└── runs/                   # salida de Ultralytics
```

## Pasos

### 1. Copiar imágenes

Coloca los recortes (640×640 aprox.) en `inferencia/imgs/`.

### 2. Convertir a RGB

```bash
python inferencia/01_convert_to_rgb.py
```

### 3. Predecir

```bash
yolo detect predict \
  model=inferencia/best.pt \
  source=inferencia/imgs_rgb \
  imgsz=512 \
  conf=0.30 \
  save=True \
  save_txt=True \
  project=inferencia/runs \
  name=prediccion \
  exist_ok=True \
  line_thickness=3 \
  show_labels=False \
  show_conf=False
```

### Parámetros de inferencia

| Parámetro | Valor típico | Efecto |
|-----------|--------------|--------|
| `conf` | 0.25–0.35 | Umbral de confianza; bajar = más detecciones (más falsos positivos) |
| `imgsz` | 512 o 640 | Debe coincidir con el entrenamiento |
| `save_txt` | True/False | Exportar etiquetas YOLO por imagen |
| `iou` | 0.45–0.51 | NMS; relevante en bordes de cajas |

## Resultados

Las imágenes anotadas aparecen en `inferencia/runs/detect/prediccion/` (o la ruta que indiques en `project`/`name`).

## Notebook de prueba

[notebooks/07_test_inferencia.ipynb](../notebooks/07_test_inferencia.ipynb)

## Siguiente paso

Si necesitas coordenadas geográficas de las detecciones: [08 — Denormalizar coordenadas](08_denormalizar_coordenadas.md)
