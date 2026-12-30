# Cómo está organizado el repositorio

Qué recorrido hacen los datos, qué hay en cada carpeta y qué hace cada script. La vista corta está en el
[README](../../README.md). Todos los comandos se corren desde la raíz del repositorio.

## El recorrido de los datos

### Imágenes

```text
fuentes públicas
    │   datasets/scripts/download/
    ▼
datasets/raw/<fuente>/                                       las imágenes y anotaciones originales
    │   datasets/scripts/convert/convert_datasets.py
    ▼
datasets/processed/{coco,yolo,odvg}/canonical_v2/<fuente>/   lo mismo, con un vocabulario común
    │   datasets/scripts/curate/
    ▼
datasets/processed/coco/bench/curated/bench_v3.json          el banco de imágenes
```

`canonical_v2` es el vocabulario común, con cuatro clases: `person` (persona), `helmet` (casco), `vest` (chaleco) y
`bare_head` (cabeza descubierta). La conversión se explica en la [guía de conversiones](guia_conversiones.md) y el banco en
[su ficha](../registry/bench_v3.md).

### Video

```text
una grabación
    │   datasets/scripts/videogt/prepare_clip.sh
    ▼
datasets-videos/clips/            el clip preparado
    │   primera anotación automática (plano de medios) y corrección a mano (CVAT)
    ▼
datasets-videos/corrected/        la anotación corregida
    │   datasets/scripts/videogt/derive_clip_gt.py
    ▼
datasets-videos/gt/               los episodios: en qué tramos alguien está sin casco o sin chaleco
    │   datasets/scripts/bench/promote_clip.py y build_clip_bench.py
    ▼
datasets/processed/clip_bench/    el banco de video
```

Cada etapa, con su comando, está en el [README del laboratorio de video](../../datasets-videos/README.md), y el banco en
[su ficha](../registry/clip_bench.md).

## Qué está en git y qué no

En git está lo que hace falta para comprobar o repetir una medición. No están las imágenes ni los videos, porque son de
terceros o muestran personas, ni lo que un comando vuelve a generar.

| Carpeta | En git | Fuera de git |
|---|---|---|
| `datasets/raw/` | las anotaciones de SHEL5K, las listas de reparto de CHV y los textos que acompañan a las dos fuentes de Roboflow | las imágenes, los videos, los archivos comprimidos y las demás anotaciones originales |
| `datasets/processed/coco/bench/` | el banco de imágenes completo | — |
| `datasets/processed/clip_bench/` | el banco de video completo: anotaciones, episodios y fichas | — (los videos van en `datasets/raw/clip_bench/clips/`) |
| `datasets/processed/reports/` | los conteos de cada conversión | — |
| `datasets/processed/{coco,yolo,odvg}/canonical_v2/` | — | todo: lo genera `convert_datasets.py` |
| `datasets-videos/` | las fichas de los clips y las guías | los videos y los pasos intermedios de la anotación |

## `datasets/raw/`: lo que se descarga

Se guarda tal como lo entrega cada fuente y no se modifica.

```text
datasets/raw/
├── construction_site_safety/{train,valid,test}/{images,labels}/
├── ppe_siabar/{train,valid,test}/{images,labels}/
├── chv/CHV_dataset/{images,annotations,data split}/
├── shel5k/9rcv8mm682-4/Safety Helmet Wearing Dataset/{Images,Annotations}/
├── clip_bench/clips/      los videos del banco, uno por clip
├── MOCS/                  una fuente que se usó en una prueba piloto y no es parte del banco
└── coco_val2017/          la usa el ajuste fino, que vive en el repositorio de experimentos
```

## `datasets/processed/`: los bancos y las conversiones

```text
datasets/processed/
├── coco/bench/curated/
│   ├── bench_v3.json                          el banco de imágenes
│   ├── bench_v3_manifest.json                 cuántas imágenes aporta cada parte, y sus huellas
│   ├── construction_site_safety_bench_obra_{val,test}.json, bench_stratum_{chv,shel5k}.json
│   │                                          las partes, cada una por separado
│   ├── bench_obra_manifest.json               qué imágenes se sacaron de la parte de obra, y por qué
│   └── person_gt_{bench_obra,bench_obra_v2,shel5k}.json
│                                              qué persona tiene casco y cuál no; en `bench_obra_v2`, también chaleco
├── coco/bench/construction_site_safety_bench.json y person_gt.json
│                                              el primer banco, de 196 imágenes: es historia, no se usa para medir
├── clip_bench/                                el banco de video
├── reports/                                   los conteos de cada conversión
└── {coco,yolo,odvg}/canonical_v2/<fuente>/    las conversiones
```

## `datasets/scripts/`: qué hace cada uno

### Conseguir y convertir las imágenes

| Script | Qué hace |
|---|---|
| `download/download_*.sh` | Bajan cada fuente: [cómo se usan](../scripts/download/README.md) |
| `validate/summarize_raw_dataset.sh <fuente>` | Cuenta las imágenes y las anotaciones de una descarga |
| `selection/quality_sample.py` | Sortea imágenes de una fuente y les dibuja sus cajas, para mirar la calidad antes de elegirla |
| `convert/convert_datasets.py` | Lleva cada fuente al vocabulario común. Su función `configs()` dice, para cada una, dónde están los archivos y a qué clase común va cada clase: ahí se agrega una fuente nueva |

### Armar el banco de imágenes

| Script | Qué hace |
|---|---|
| `curate/check_primer_banco.py` | Comprueba que el primer banco, del que sale la parte de obra, se rehace igual desde su fuente |
| `curate/build_bench_obra.py` | Arma la parte de obra: se queda con 147 de las 196 imágenes del primer banco ([por qué](../registry/curation_bench_obra.md)) |
| `curate/build_bench_strata.py` | Arma las partes de CHV y SHEL5K. Con `--verify` solo comprueba que salen idénticas |
| `curate/build_bench_v3.py` | Junta las partes en `bench_v3.json` y anota sus conteos y huellas |
| `curate/leakage_check.py` | Avisa si dos carpetas de imágenes comparten algún nombre, para no evaluar con imágenes de entrenamiento |
| `bench/build_person_gt.py`, `person_gt_cr02.py`, `build_person_gt_shel5k.py` | Arman la referencia por persona: quién lleva casco y quién lleva chaleco |
| `bench/build_audit_kit.py` | Dibuja 24 imágenes con su referencia, para revisarlas a mano |

### Evaluar con imágenes

| Script | Qué hace |
|---|---|
| `bench/evaluate_bench.py` | Compara las detecciones de una corrida con la referencia: precisión media (AP50) por clase y cuántas personas sin casco se encontraron |
| `curate/bench_v3_report.py` | Junta los resultados de las partes en uno solo; lo usa el repositorio de experimentos |
| `bench/score_person_state.py`, `run_fase_d_nivel_a.py` | Miden si se acierta, persona por persona, quién está sin casco o sin chaleco |
| `bench/fuse_ehyb.py` | Combina las dos maneras de preguntarlo: la indirecta (detectar personas y cascos, y deducir quién no tiene) y la directa (pedir «persona sin casco») |
| `bench/geometry.py` | Las cuentas de superposición entre cajas que usan los demás |

Cómo se evalúa una corrida, con el comando completo, está en el punto «Uso» de la [ficha de `bench_v3`](../registry/bench_v3.md).

### Anotar video y armar su banco

| Script | Qué hace |
|---|---|
| `videogt/prepare_clip.sh` | Recorta el video y lo deja con una cantidad fija de cuadros por segundo |
| `videogt/cvat_labels.json`, `cvat_xml.py` | Las etiquetas para CVAT y el lector de sus archivos |
| `videogt/split_cvat_project.py` | Separa por clip una exportación de CVAT que trae el proyecto entero |
| `videogt/apply_adjudications.py`, `apply_identity_corrections.py`, `apply_attribute_corrections.py` | Aplican las decisiones firmadas en la ficha del clip: cómo se resuelve un tramo dudoso, quién es cada persona y qué lleva puesto |
| `videogt/derive_clip_gt.py` | Calcula los episodios a partir de la anotación corregida |
| `videogt/medir_anotacion.py` | Mide cuánto hay anotado y cuánto cambió del borrador; de ahí salen las cifras de [cómo se anotó](../../datasets-videos/docs/como-se-anoto.md) |
| `videogt/compare_annotations.py` | Compara dos anotaciones del mismo clip |
| `videogt/revision/` | La página local con la que se hizo la [revisión de octubre de 2026](../registry/revision_dirigida_2026-10/README.md) |
| `bench/validate_clip_gt.py` | Comprueba que los episodios estén bien formados y coincidan con la lista de clips |
| `bench/promote_clip.py` | Copia un clip terminado del laboratorio al banco |
| `bench/build_clip_bench.py` | Rehace el resumen y las huellas del banco |
| `bench/score_clip_person_state.py` | Mide, cuadro a cuadro, si se acierta quién está sin casco o sin chaleco |
| `bench/merge_dual_run.py` | Junta las detecciones de dos corridas sobre un mismo clip, la indirecta y la directa |
| `bench/aggregate_clip_campaign.py` | Junta las evaluaciones de todos los clips en un solo resultado |

## Lo demás

| Carpeta | Qué tiene |
|---|---|
| `datasets/registry/` | Las fichas de los bancos, las licencias, el contrato de anotación, las descargas y las huellas de las imágenes |
| `datasets/tests/` | Las pruebas: [cómo se corren](../tests/README.md) |
| `datasets/documentation/` | Las guías y el [índice de toda la documentación](README.md) |
| `datasets/splits/`, `docs/`, `legacy/` | Archivo: no describen cómo funciona hoy. Una prueba, `test_balance.py`, todavía lee un script de `legacy/`: no hay que borrarlo |

## Con los otros repositorios

Los repositorios se buscan entre sí por su nombre, un nivel más arriba. Tienen que estar uno al lado del otro:

```text
<una carpeta>/
├── e-ovrt_datasets/
├── e-ovrt_media-plane/
└── e-ovrt_experimental-setup/
```

- El [plano de medios](https://github.com/simonll4/e-ovrt-vdp-media-plane) lee las imágenes desde
  `../e-ovrt_datasets/datasets/raw/…`. Lee solo la carpeta que se le indica, sin entrar en sus subcarpetas: hay que darle la
  que tiene las imágenes adentro. En Docker ve este repositorio en `/e-ovrt_datasets`.
- El [repositorio de experimentos](https://github.com/simonll4/e-ovrt-vdp-experimental-setup) evalúa con los scripts y las
  referencias de acá. Su consola web muestra los clips y los episodios del banco, y lee las fichas de `datasets-videos/`.
