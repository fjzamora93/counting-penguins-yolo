# 01 — Entorno virtual

## Crear el entorno

Desde la raíz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Para notebooks en Cursor/VS Code, instala también el kernel:

```bash
pip install ipykernel jupyter
```

Selecciona como intérprete `.venv/bin/python`.

## Dependencias principales

| Paquete | Uso |
|---------|-----|
| `rasterio` | Lectura/escritura de GeoTIFF georreferenciados |
| `pandas`, `numpy` | Coordenadas y tablas |
| `ultralytics` | Entrenamiento e inferencia YOLO |
| `matplotlib`, `Pillow` | Visualización |
| `tqdm` | Barras de progreso |

En Linux, si `rasterio` falla al instalar, puede hacer falta GDAL en el sistema (`sudo apt install gdal-bin libgdal-dev`).

## Exportar dependencias (opcional)

```bash
pip freeze > requirements-lock.txt
```

## Siguiente paso

[02 — Recorte de tiles](02_recorte_tiles.md)
