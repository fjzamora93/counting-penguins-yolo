# Inferencia (fase 07)

Carpeta para ejecutar el modelo entrenado sobre imágenes nuevas.

| Archivo / carpeta | Descripción |
|-------------------|-------------|
| `best.pt` | Pesos del mejor modelo entrenado |
| `imgs/` | TIFF de entrada (suelen tener 4 bandas) |
| `imgs_rgb/` | TIFF convertidos a 3 bandas (salida del paso 1) |
| `01_convert_to_rgb.py` | Convierte `imgs/` → `imgs_rgb/` |
| `runs/` | Resultados de predicción de Ultralytics |

**Documentación completa:** [documentation/07_inferencia.md](../documentation/07_inferencia.md)

## Inicio rápido

```bash
# 1. Copiar recortes a inferencia/imgs/
# 2. Convertir a RGB
python inferencia/01_convert_to_rgb.py

# 3. Predecir (desde la raíz del repo)
yolo detect predict \
  model=inferencia/best.pt \
  source=inferencia/imgs_rgb \
  imgsz=512 \
  conf=0.30 \
  save=True \
  project=inferencia/runs \
  name=prediccion \
  exist_ok=True
```
