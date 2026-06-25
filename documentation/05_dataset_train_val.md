# 05 — Dataset train / val (fase 04)

## Objetivo

Organizar pares **imagen + etiqueta** en la estructura que exige Ultralytics.

## Estructura requerida

```
datasets/
├── penguin_dataset.yaml
└── penguin_dataset/
    ├── images/
    │   ├── train/
    │   └── val/
    └── labels/
        ├── train/
        └── val/
```

Cada imagen en `images/train/foo.tiff` debe tener `labels/train/foo.txt` con el **mismo nombre base**.

## Configuración YAML

Archivo `datasets/penguin_dataset.yaml`:

```yaml
path: /ruta/absoluta/a/datasets/penguin_dataset
train: images/train
val: images/val
nc: 1
names:
  0: penguin
```

## Cómo se reparte train/val

En el notebook [04_dataset_train_val.ipynb](../notebooks/04_dataset_train_val.ipynb) se copian subrecortes desde `cut_tiles/` y etiquetas desde `coords/labels_normalized/`, alternando aproximadamente **90 % train / 10 % val**.

Solo se copian muestras cuyo `.txt` **no está vacío** (tienen al menos un pingüino).

## Verificar pares imagen–etiqueta

Elimina huérfanos (imagen sin `.txt` o viceversa):

```bash
python scripts/04_verify_image_label_pairs.py
python scripts/04_verify_image_label_pairs.py --split val --dry-run
```

## Script de pipeline completo

Si prefieres automatizar fases 01–04 de una vez:

```bash
export ORTOMOSAICO_ROOT="/tu/ruta/al/ortomosaico"
python scripts/00_pipeline_completo.py
```

## Siguiente paso

[06 — Entrenamiento YOLO](06_entrenamiento_yolo.md)
