# GIS QA Pipeline

Pipeline ligero en Python para aplicar verificación y validación (QA) sobre capas geoespaciales antes de cruzarlas, publicarlas o generar prescripciones.

## Qué valida
- **Esquema:** presencia de columnas obligatorias definidas en `config/schema.yml`.
- **CRS:** coincidencia con el sistema de coordenadas esperado (ej. `EPSG:4326`).
- **Geometría:** detección de polígonos vacíos, nulos o topológicamente inválidos.
- **Dominio / rangos:** detección de valores fuera de rango o nulos críticos (ej. dosis).
- **Trazabilidad:** generación de reporte de incidencias (`JSON`) sin modificar silenciosamente los archivos originales.

## Uso rápido

```bash
pip install -r requirements.txt
python src/validate_layers.py --input datos/sample_lotes.geojson --out reports/qa_report.json
