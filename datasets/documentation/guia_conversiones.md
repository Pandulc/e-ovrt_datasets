# Cómo se convierten las imágenes

Cada fuente trae sus anotaciones con sus propias clases y en su propio formato. `convert_datasets.py` las lleva a un
vocabulario común y las escribe en los tres formatos que usan los detectores: COCO, YOLO y ODVG. No copia ni modifica las
imágenes.

## Convertir

```bash
# las cuatro fuentes
python3 datasets/scripts/convert/convert_datasets.py \
    --datasets construction_site_safety chv ppe_siabar shel5k --views canonical_v2

# una sola
python3 datasets/scripts/convert/convert_datasets.py --datasets chv --views canonical_v2
```

Hay que [bajar las imágenes](../scripts/download/README.md) antes. Las cuatro fuentes juntas tardan menos de un minuto.

`--views` elige con qué clases se escribe:

| Vista | Qué clases deja | Para qué |
|---|---|---|
| `canonical_v2` | `person` (persona), `helmet` (casco), `vest` (chaleco) y `bare_head` (cabeza descubierta) | armar el banco de imágenes y el ajuste fino |
| `original` | las de la fuente, sin cambios | comparar con la fuente |

`bare_head` solo se escribe si en la fuente alguien marcó esa cabeza como descubierta. Nunca se deduce de que falte un casco.
A qué clase común va cada clase original está en [las fuentes de imágenes](datasets_reference.md).

## Qué escribe y dónde

```text
datasets/processed/
├── coco/canonical_v2/<fuente>/{train,val,test}.json
├── yolo/canonical_v2/<fuente>/
│   ├── data.yaml
│   ├── labels/{train,val,test}/<imagen>.txt
│   └── image_lists/{train,val,test}.txt
├── odvg/canonical_v2/<fuente>/{train,val,test}.jsonl y label_map.json
└── reports/<fuente>_conversion_report.json
```

De todo eso, en git solo están los reportes: lo demás se vuelve a generar con el mismo comando.

En los tres formatos las clases se numeran igual: 0 `person`, 1 `helmet`, 2 `vest`, 3 `bare_head`.

| Formato | Cómo escribe una caja | Cómo nombra la imagen |
|---|---|---|
| COCO | `[x, y, ancho, alto]`, en píxeles | con la ruta desde la raíz del repositorio |
| YOLO | `clase x y ancho alto`: el centro y el tamaño, como fracción de la imagen | con la ruta completa en la máquina donde se convirtió |
| ODVG | `[x1, y1, x2, y2]`, en píxeles; una imagen por línea | con la ruta desde la raíz del repositorio |

**No hay que entrenar directamente con la carpeta `yolo/`.** Ultralytics busca las etiquetas al lado de cada imagen, y las
listas apuntan a las imágenes originales: tomaría las etiquetas de la fuente, con otras clases, o ninguna. Antes hay que
copiar las imágenes y las etiquetas convertidas a una carpeta nueva. Así se hizo para el
[ajuste fino](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/finetuning/README.md).

## Cómo se reparten en `train`, `val` y `test`

| Fuente | De dónde sale el reparto |
|---|---|
| `construction_site_safety`, `ppe_siabar` y `chv` | es el que trae la fuente |
| `shel5k` | la fuente no trae ninguno: se sortea con una semilla fija (42), 3.500, 750 y 750 imágenes |

El banco de imágenes usa las tres partes de CHV y de SHEL5K, y solo `val` y `test` de Construction Site Safety.

## Comprobar que salió bien

Cada reporte dice cuántas imágenes y cuántas cajas de cada clase quedaron en cada formato: los tres tienen que dar lo mismo.
Los valores esperados están en el [reporte de conversión](../registry/conversion_report.md).

**Si faltan las anotaciones de una fuente, el script no avisa:** termina bien y escribe cero cajas. Si un reporte da cero, hay
que revisar que la descarga esté completa.

`reports/conversion_summary.json` junta las fuentes de la última corrida. Si se convierte una sola, queda esa sola.

## Agregar una fuente

Se declara en la función `configs()` de `convert_datasets.py`: dónde están sus archivos, qué clases tiene y a qué clase común va
cada una. Lo mismo se anota en [`class_mapping.yaml`](../registry/class_mapping.yaml), que es la copia para leer.
