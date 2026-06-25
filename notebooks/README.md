# Notebooks del pipeline

Ejecutar siempre con el **directorio de trabajo en la raíz del repositorio** (donde está este README de proyecto), para que rutas como `coords/` y `cut_tiles/` resuelvan correctamente.

| Archivo | Fase | Descripción |
|---------|------|-------------|
| `00_pipeline_completo.ipynb` | 00 | Todas las fases de preparación en un solo cuaderno |
| `01_recorte_tiles.ipynb` | 01 | Recorte 640×640 del ortomosaico |
| `02_obtencion_negativos.ipynb` | 02 | Muestras de fondo (opcional) |
| `03_etiquetas_yolo.ipynb` | 03 | Generar y normalizar `.txt` YOLO |
| `04_dataset_train_val.ipynb` | 04 | Copiar a `datasets/penguin_dataset/` |
| `05_entrenamiento_yolo.ipynb` | 05 | Comandos y notas de entrenamiento |
| `06_denormalizar_coordenadas.ipynb` | 06 | De YOLO a coordenadas geográficas |
| `07_test_inferencia.ipynb` | 07 | Prueba de inferencia |

Documentación detallada: [documentation/00_guia_general.md](../documentation/00_guia_general.md)
