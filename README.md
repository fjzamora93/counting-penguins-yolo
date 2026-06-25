# Conteo de pingüinos con YOLO

Pipeline de visión por computador para **detectar y contar pingüinos** en ortomosaicos de dron, usando recortes georreferenciados y **Ultralytics YOLO**.

## Empezar aquí

1. [Configurar entorno](documentation/01_entorno_virtual.md)
2. [Guía general y orden de fases](documentation/00_guia_general.md)

## Fases del pipeline

```
Ortomosaico + CSV  →  01 Recorte  →  03 Etiquetas  →  04 Dataset  →  05 RGB  →  Entrenar YOLO  →  07 Inferencia  →  06 Denormalizar
                           ↓
                    02 Negativos (opcional)
```

| Fase | Notebook | Documentación |
|------|----------|---------------|
| 00 Pipeline completo | [notebooks/00_pipeline_completo.ipynb](notebooks/00_pipeline_completo.ipynb) | [00_guia_general.md](documentation/00_guia_general.md) |
| 01 Recorte | [01_recorte_tiles.ipynb](notebooks/01_recorte_tiles.ipynb) | [02_recorte_tiles.md](documentation/02_recorte_tiles.md) |
| 02 Negativos | [02_obtencion_negativos.ipynb](notebooks/02_obtencion_negativos.ipynb) | [03_negativos.md](documentation/03_negativos.md) |
| 03 Etiquetas | [03_etiquetas_yolo.ipynb](notebooks/03_etiquetas_yolo.ipynb) | [04_etiquetas_yolo.md](documentation/04_etiquetas_yolo.md) |
| 04 Dataset | [04_dataset_train_val.ipynb](notebooks/04_dataset_train_val.ipynb) | [05_dataset_train_val.md](documentation/05_dataset_train_val.md) |
| 05 Entrenar | [05_entrenamiento_yolo.ipynb](notebooks/05_entrenamiento_yolo.ipynb) | [06_entrenamiento_yolo.md](documentation/06_entrenamiento_yolo.md) |
| 06 Denormalizar | [06_denormalizar_coordenadas.ipynb](notebooks/06_denormalizar_coordenadas.ipynb) | [08_denormalizar_coordenadas.md](documentation/08_denormalizar_coordenadas.md) |
| 07 Inferencia | [07_test_inferencia.ipynb](notebooks/07_test_inferencia.ipynb) | [07_inferencia.md](documentation/07_inferencia.md) |

## Scripts

```bash
python scripts/00_pipeline_completo.py      # fases 01–04 automatizadas
python scripts/04_verify_image_label_pairs.py
python scripts/05_convert_dataset_to_rgb.py # antes de entrenar
python inferencia/01_convert_to_rgb.py        # antes de predecir
```

## Código Python (`utils/`)

| Módulo nuevo | Alias legado | Descripción |
|--------------|--------------|-------------|
| `image_processing` | `img_fun` | Recorte GeoTIFF |
| `yolo_labels` | `yolo_fun` | Etiquetas YOLO |
| `geo_coordinates` | `reverse_pixel` | Denormalización |
| `tiff_rgb` | — | Conversión 4→3 bandas |

## Estructura

```
notebooks/     scripts/     utils/     coords/     cut_tiles/
datasets/      inferencia/  runs/      documentation/
```

## Entrenamiento rápido

```bash
source .venv/bin/activate
pip install -r requirements.txt
python scripts/05_convert_dataset_to_rgb.py
yolo train model=yolo26n.pt data=datasets/penguin_dataset.yaml epochs=100 imgsz=640 batch=4 device=cpu
```

Los pesos quedan en `runs/detect/train*/weights/best.pt`.

## Licencia y datos

Los ortomosaicos y coordenadas de campo no se incluyen en el repositorio; configura `ORTOMOSAICO_ROOT` o las rutas en cada notebook según tu entorno.
