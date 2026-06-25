# 06 — Entrenamiento YOLO (fase 05)

## Objetivo

Entrenar un detector de pingüinos con **Ultralytics YOLO26** (o YOLOv8) sobre `datasets/penguin_dataset/`.

## Paso obligatorio: RGB (3 bandas)

Los GeoTIFF del ortomosaico suelen tener **4 bandas**. YOLO exige **3**. Si el entrenamiento falla con:

```
RuntimeError: expected input to have 3 channels, but got 4 channels instead
```

ejecuta:

```bash
python scripts/05_convert_dataset_to_rgb.py
```

Los recortes nuevos generados con `utils/image_processing.py` ya salen en RGB.

## Comandos de entrenamiento (2026)

| Modelo | Uso | Comando |
|--------|-----|---------|
| **Nano** | Pruebas rápidas | `yolo train model=yolo26n.pt data=datasets/penguin_dataset.yaml epochs=100 imgsz=640 batch=4 device=cpu` |
| **Small** | Siguiente iteración | `yolo train model=yolo26s.pt data=datasets/penguin_dataset.yaml epochs=30 imgsz=512 batch=32 device=cpu` |
| **Medium** | Mejor equilibrio dron | `yolo train model=yolo26m.pt data=datasets/penguin_dataset.yaml epochs=100 imgsz=1024 batch=-1 device=0` |

Sustituye `device=cpu` por `device=0` si tienes GPU NVIDIA.

## Parámetros importantes

- **`imgsz`** — tamaño de entrada (divisible por 32). Debe ser coherente con el usado en inferencia.
- **`batch`** — mayor batch = más estable pero más VRAM/RAM.
- **`epochs`** — 100 épocas es un buen punto de partida; revisa si `best.pt` no es la última época.

## Salidas del entrenamiento

```
runs/detect/trainN/
├── weights/best.pt      # mejor checkpoint (usar este)
├── weights/last.pt
├── results.csv          # métricas por época
├── results.png
└── ...
```

### Interpretar `results.csv` (época final típica con nano)

| Métrica | Significado orientativo |
|---------|-------------------------|
| `metrics/precision(B)` | % detecciones correctas entre las predichas |
| `metrics/recall(B)` | % pingüinos reales detectados |
| `metrics/mAP50(B)` | calidad global con IoU ≥ 0.5 (~0.45–0.50 es razonable en nano) |
| `metrics/mAP50-95(B)` | cajas más estrictas; suele ser más baja |

## Validación y predicción de prueba

```bash
yolo val model=runs/detect/train6/weights/best.pt data=datasets/penguin_dataset.yaml
yolo detect predict model=runs/detect/train6/weights/best.pt source=datasets/test save=True
```

## Notebook

[notebooks/05_entrenamiento_yolo.ipynb](../notebooks/05_entrenamiento_yolo.ipynb)

## Siguiente paso

- Producción / nuevas imágenes: [07 — Inferencia](07_inferencia.md)
- Volver a coordenadas geográficas: [08 — Denormalizar](08_denormalizar_coordenadas.md)
