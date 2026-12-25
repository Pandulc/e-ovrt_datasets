# Revisar una descarga

Antes de convertir una fuente conviene contar lo que se bajó:

```bash
datasets/scripts/validate/summarize_raw_dataset.sh chv
```

El nombre es el de la carpeta dentro de `datasets/raw/`. El script muestra cuántas imágenes hay, cuántos archivos de anotaciones
de cada tipo y cuánto ocupa todo. Los valores esperados están en
[las fuentes de imágenes](../../documentation/datasets_reference.md).

Si se agrega una fuente nueva, sus datos se copian al [registro de descargas](../../registry/download_log.md) y a
[`datasets_metadata.yaml`](../../registry/datasets_metadata.yaml).
