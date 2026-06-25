# Guía general del proyecto

Pipeline para **conteo de pingüinos** en ortomosaicos de dron usando **YOLO** (Ultralytics).

## Orden de ejecución

| Fase | Qué hace | Notebook | Script | Documentación |
|------|----------|----------|--------|---------------|
| **00** | Pipeline completo (preparación del dataset) | [00_pipeline_completo.ipynb](../notebooks/00_pipeline_completo.ipynb) | [00_pipeline_completo.py](../scripts/00_pipeline_completo.py) | Esta guía |
| **01** | Recortar tiles del ortomosaico en subrecortes 640×640 | [01_recorte_tiles.ipynb](../notebooks/01_recorte_tiles.ipynb) | — | [02_recorte_tiles.md](02_recorte_tiles.md) |
| **02** | *(Opcional)* Imágenes negativas (sin pingüinos) | [02_obtencion_negativos.ipynb](../notebooks/02_obtencion_negativos.ipynb) | — | [03_negativos.md](03_negativos.md) |
| **03** | Generar y normalizar etiquetas YOLO | [03_etiquetas_yolo.ipynb](../notebooks/03_etiquetas_yolo.ipynb) | — | [04_etiquetas_yolo.md](04_etiquetas_yolo.md) |
| **04** | Montar dataset train/val | [04_dataset_train_val.ipynb](../notebooks/04_dataset_train_val.ipynb) | [04_verify_image_label_pairs.py](../scripts/04_verify_image_label_pairs.py) | [05_dataset_train_val.md](05_dataset_train_val.md) |
| **05** | Convertir TIFF a RGB (3 bandas) | — | [05_convert_dataset_to_rgb.py](../scripts/05_convert_dataset_to_rgb.py) | [06_entrenamiento_yolo.md](06_entrenamiento_yolo.md) |
| **05b** | Entrenar YOLO | [05_entrenamiento_yolo.ipynb](../notebooks/05_entrenamiento_yolo.ipynb) | CLI `yolo train` | [06_entrenamiento_yolo.md](06_entrenamiento_yolo.md) |
| **06** | Denormalizar coordenadas tras inferencia | [06_denormalizar_coordenadas.ipynb](../notebooks/06_denormalizar_coordenadas.ipynb) | — | [08_denormalizar_coordenadas.md](08_denormalizar_coordenadas.md) |
| **07** | Inferencia sobre imágenes nuevas | [07_test_inferencia.ipynb](../notebooks/07_test_inferencia.ipynb) | [inferencia/](../inferencia/) | [07_inferencia.md](07_inferencia.md) |

## Estructura de carpetas

```
counting-penguins-yolo/
├── notebooks/          # Cuadernos numerados por fase
├── scripts/            # Scripts ejecutables del pipeline
├── utils/              # Lógica reutilizable (Python)
├── coords/             # Coordenadas y etiquetas intermedias
├── cut_tiles/          # Subrecortes generados (fase 01)
├── datasets/           # Dataset final para YOLO
├── inferencia/         # Modelo y predicciones (fase 07)
├── runs/               # Salidas de entrenamiento Ultralytics
└── documentation/      # Esta documentación
```

## Requisitos previos

1. [Entorno virtual](01_entorno_virtual.md)
2. Ortomosaico en GeoTIFF y CSV de coordenadas en `coords/yolo_coords.csv`
3. Ajustar rutas al disco local (sustituir rutas `G:\...` de Google Drive)

## Módulos Python (`utils/`)

| Módulo | Fase | Responsabilidad |
|--------|------|-----------------|
| `image_processing` | 01–02 | Recorte de ortomosaicos, export RGB |
| `yolo_labels` | 03 | Etiquetas `.txt` YOLO |
| `geo_coordinates` | 06 | Denormalización geográfica |
| `tiff_rgb` | 05, 07 | Conversión 4→3 bandas |

Los nombres `img_fun`, `yolo_fun` y `reverse_pixel` siguen funcionando como alias.

## Inicio rápido (solo entrenar)

Si ya tienes `datasets/penguin_dataset/` montado:

```bash
python scripts/05_convert_dataset_to_rgb.py
yolo train model=yolo26n.pt data=datasets/penguin_dataset.yaml epochs=100 imgsz=640 batch=4 device=cpu
```
