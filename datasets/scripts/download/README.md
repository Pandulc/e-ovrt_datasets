# Bajar las imágenes

Las imágenes no están en git porque son de terceros. Cada fuente se baja con su script y después se comprueba que son las
mismas con las que se midió.

| Fuente | Script | Clave | Tamaño | Para qué hace falta |
|---|---|---|---|---|
| CHV | `download_chv.sh` | no | 440 MB | `bench_v3`, el banco de imágenes |
| SHEL5K | `download_shel5k.sh` | no | 1,3 GB | `bench_v3` |
| Construction Site Safety, versión 27 | `download_construction_site_safety.sh` | de Roboflow | 157 MB | la parte de obra de `bench_v3` y el ajuste fino |
| PPE Siabar, versión 1 | `download_ppe_siabar.sh` | de Roboflow | 103 MB | el ajuste fino |
| MOCS, una copia de Roboflow | `download_mocs.sh` | de Roboflow | — | una prueba piloto con una clase nueva |

Qué anota cada una está en [las fuentes de imágenes](../../documentation/datasets_reference.md), y con qué licencia se usa, en el
[registro de licencias](../../registry/license_registry.md).

## Bajarlas

Desde la raíz del repositorio, con `curl`, `unzip` y `python3` instalados:

```bash
datasets/scripts/download/download_chv.sh
datasets/scripts/download/download_shel5k.sh

export ROBOFLOW_API_KEY=<clave>
datasets/scripts/download/download_construction_site_safety.sh
datasets/scripts/download/download_ppe_siabar.sh
datasets/scripts/download/download_mocs.sh
```

Cada script deja el archivo comprimido y las imágenes en `datasets/raw/<fuente>/`. Si el archivo ya está, no lo vuelve a bajar.

La clave de Roboflow es personal y gratuita: se crea una cuenta en roboflow.com y se copia la *Private API Key* de la
configuración del espacio de trabajo. No se escribe en ningún archivo del repositorio.

## Comprobarlas

```bash
# las 6.477 imágenes de bench_v3
sha256sum -c --quiet datasets/registry/bench_v3_imagenes.sha256

# las partes `val` y `test` completas de Construction Site Safety, y las 151 imágenes que se usan de MOCS
sha256sum -c --quiet datasets/registry/imagenes_obra_y_mocs.sha256
```

Si no muestra nada, está todo igual. El banco no modifica las imágenes: `bench_v3.json` es una lista de anotaciones que apunta a
los archivos originales, así que alcanza con que coincidan para repetir una medición.

**Si una imagen no coincide, no se mide con ella.** Puede pasar si la fuente volvió a generar el archivo. El equipo conserva una
copia de respaldo, que no se publica; si se usa, se declara la diferencia.

Para PPE Siabar no hay una lista por imagen: se compara la huella del archivo comprimido, que el script muestra al terminar, con
la del [registro de descargas](../../registry/download_log.md).

## Lo que sigue

1. [Revisar la descarga](../validate/README.md).
2. [Convertir las anotaciones al vocabulario común](../../documentation/guia_conversiones.md).

## Los videos

No se bajan con estos scripts. Dónde están los clips propios y de dónde salen los de internet se explica en
[material de video](https://github.com/simonll4/e-ovrt-vdp/blob/main/evidencia/material-de-video.md). La huella de cada uno está en
`datasets/processed/clip_bench/manifest.yaml`. Los de internet no se pueden volver a generar idénticos desde su fuente, porque
la plataforma los recodifica.

Los scripts de las fuentes que dejaron de usarse están en [`legacy/scripts/download/`](../../../legacy/scripts/download/).
