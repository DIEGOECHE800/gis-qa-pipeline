import argparse
import json
from pathlib import Path
import geopandas as gpd
import yaml


def load_config(config_path: Path) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_qa(layer_path: Path, config: dict) -> dict:
    gdf = gpd.read_file(layer_path)
    issues = []

    # 1. Validar esquema (columnas obligatorias)
    required_cols = set(config.get("required_columns", []))
    missing = sorted(required_cols - set(gdf.columns))
    if missing:
        issues.append(f"Columnas faltantes: {missing}")

    # 2. Validar CRS
    expected_epsg = config.get("expected_epsg")
    actual_epsg = gdf.crs.to_epsg() if gdf.crs else None
    if expected_epsg and actual_epsg != expected_epsg:
        issues.append(f"CRS invalido: EPSG:{actual_epsg} (esperado EPSG:{expected_epsg})")

    # 3. Validar geometrias vacias o corruptas
    invalid_mask = (~gdf.geometry.is_valid) | gdf.geometry.is_empty
    if invalid_mask.any():
        issues.append(f"Geometrias invalidas o vacias: {int(invalid_mask.sum())}")

    # 4. Validar rangos numericos
    for col, bounds in config.get("numeric_ranges", {}).items():
        if col in gdf.columns:
            bad_mask = gdf[col].isna() | (gdf[col] < bounds["min"]) | (gdf[col] > bounds["max"])
            if bad_mask.any():
                bad_ids = gdf.loc[bad_mask, "lote_id"].tolist() if "lote_id" in gdf.columns else []
                issues.append(f"Valores fuera de rango en '{col}' ({int(bad_mask.sum())} registros): {bad_ids}")

    return {
        "file": layer_path.name,
        "total_features": int(len(gdf)),
        "status": "PASS" if not issues else "FAIL",
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description="Pipeline de QA para capas geoespaciales")
    parser.add_argument("--input", required=True, type=Path, help="Ruta a la capa GIS")
    parser.add_argument("--config", default=Path("config/schema.yml"), type=Path, help="Ruta al schema YAML")
    parser.add_argument("--out", default=Path("reports/qa_report.json"), type=Path, help="Ruta del reporte JSON")
    args = parser.parse_args()

    config = load_config(args.config)
    report = run_qa(args.input, config)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
