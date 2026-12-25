"""Comprueba que el primer banco de imágenes sale igual de su fuente. No escribe nada.

`construction_site_safety_bench.json`, de 196 imágenes, es el punto de partida de la parte de obra de `bench_v3`. Está en
git, y el programa que lo armó en junio de 2026 ya no está. Es la unión de `val` y `test` de Construction Site Safety, en
ese orden, con los identificadores corridos para que no se repitan. Este programa la rehace en memoria y la compara, byte
por byte, con el archivo guardado.

Antes hay que convertir la fuente: `convert/convert_datasets.py --datasets construction_site_safety --views canonical_v2`.

Uso:
    python3 datasets/scripts/curate/check_primer_banco.py
"""
import json
import sys
from pathlib import Path

COCO = Path(__file__).resolve().parents[2] / "processed/coco"
BANCO = COCO / "bench/construction_site_safety_bench.json"


def rehacer(val: dict, test: dict) -> dict:
    """La unión de los dos COCO, con los identificadores de `test` a continuación de los de `val`."""
    di = max(i["id"] for i in val["images"]) + 1
    da = max(a["id"] for a in val["annotations"]) + 1
    return {
        "images": val["images"] + [{**i, "id": i["id"] + di} for i in test["images"]],
        "annotations": val["annotations"]
        + [{**a, "id": a["id"] + da, "image_id": a["image_id"] + di} for a in test["annotations"]],
        "categories": val["categories"],
    }


def main() -> int:
    partes = [COCO / f"canonical_v2/construction_site_safety/{p}.json" for p in ("val", "test")]
    if faltan := [str(p) for p in partes if not p.exists()]:
        print(f"falta convertir la fuente: {', '.join(faltan)}")
        return 2
    igual = json.dumps(rehacer(*(json.loads(p.read_text()) for p in partes)), indent=2) == BANCO.read_text()
    print("igual" if igual else "distinto")
    return 0 if igual else 1


if __name__ == "__main__":
    sys.exit(main())
