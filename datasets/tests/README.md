# Pruebas

Corren en cualquier máquina, sin bajar imágenes ni videos: usan datos sintéticos o lo que está en git. Desde la raíz del
repositorio:

```bash
pip install -r requirements.txt pytest
python3 -m pytest datasets/tests/ -q
```

Las que leen las anotaciones originales de una fuente se saltean solas si no están, y pytest las cuenta como `skipped`. Con las
fuentes [descargadas](../scripts/download/README.md) corren todas.

## Qué se prueba

| Qué | Dónde |
|---|---|
| Que el banco de imágenes se arma igual y no cambió | `test_bench_v3*.py`, `test_bench_strata.py`, `test_bench_obra.py`, `test_person_gt*.py` |
| Que cada fuente se convierte bien al vocabulario común | `test_contract.py`, `test_label_path.py`, `test_bare_head_guard.py`, `test_shel5k_mapping.py` |
| La anotación de video, de CVAT al banco | `test_cvat_xml.py`, `test_split_cvat_project.py`, `test_apply_*.py`, `test_derive_clip_gt.py`, `test_compare_annotations.py`, `test_promote_clip.py`, `test_validate_clip_gt.py`, `test_build_clip_bench.py` |
| Las cuentas de la evaluación | `test_evaluate_bench.py`, `test_geometry.py`, `test_score_*.py`, `test_fuse_ehyb.py`, `test_merge_dual_run.py`, `test_aggregate_clip_campaign*.py` |
| Herramientas sueltas | `test_quality_sample.py`, `test_leakage.py`, `test_audit_kit.py`, `test_balance.py` |
