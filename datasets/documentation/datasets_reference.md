# Las fuentes de imágenes

De dónde sale cada conjunto de imágenes, qué anota y a qué clase común va cada una de sus clases. Las clases comunes son
cuatro: `person` (persona), `helmet` (casco), `vest` (chaleco) y `bare_head` (cabeza descubierta).

| Fuente | Imágenes | Qué anota | Para qué se usa |
|---|---:|---|---|
| [Construction Site Safety](#construction-site-safety) | 2.799 | las cuatro clases | 147 son la parte de obra de `bench_v3`, el banco de imágenes; las de entrenamiento se usaron en el ajuste fino |
| [CHV](#chv) | 1.330 | persona, casco y chaleco | todas, en `bench_v3` |
| [SHEL5K](#shel5k) | 5.000 | persona, casco y cabeza descubierta | todas, en `bench_v3` |
| [PPE Siabar](#ppe-siabar) | 1.607 | persona, casco y chaleco | en el ajuste fino |

Las imágenes no están en git: [cómo se bajan](../scripts/download/README.md). Las licencias completas están en el
[registro de licencias](../registry/license_registry.md) y las carpetas de cada una, en
[cómo está organizado el repositorio](estructura-repositorio.md). El ajuste fino se hizo en el
[repositorio de experimentos](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/finetuning/README.md).

## Construction Site Safety

| | |
|---|---|
| Nombre en el repositorio | `construction_site_safety` |
| Origen | [Roboflow Universe](https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety), versión 27 |
| Licencia | CC BY 4.0 |
| Formato | YOLO |
| Reparto | 2.603 `train`, 114 `val`, 82 `test` |

| Clase común | Clase original | Cajas |
|---|---|---:|
| `person` | `Person` | 10.031 |
| `helmet` | `Hardhat` | 3.551 |
| `vest` | `Safety Vest` | 3.258 |
| `bare_head` | `NO-Hardhat` | 2.428 |

No se convierten `Mask`, `NO-Mask`, `NO-Safety Vest`, `Safety Cone`, `machinery` ni `vehicle`.

- **Es la única fuente que marca quién no lleva chaleco** (`NO-Safety Vest`). Esa clase no entra al vocabulario común, pero de
  ahí sale la referencia de personas sin chaleco, `person_gt_bench_obra_v2.json`.
- **Mezcla imágenes que no son de obra.** Por eso solo 147 de las 196 de `val` y `test` entraron al banco:
  [qué se sacó y por qué](../registry/curation_bench_obra.md).
- **Las imágenes de `train` son variantes** que generó Roboflow con recortes, giros y cambios de brillo. Las de `val` y `test`
  no están modificadas de esa forma. Todas miden 640 × 640.

## CHV

| | |
|---|---|
| Nombre en el repositorio | `chv` (*Color Helmet and Vest*) |
| Origen | [ZijianWang-ZW/PPE_detection](https://github.com/ZijianWang-ZW/PPE_detection), en GitHub; tiene una sola versión |
| Licencia | Sin licencia formal. Los autores la declaran de uso libre y piden que se los cite: Wang et al. (2021). Las imágenes no se redistribuyen |
| Formato | YOLO |
| Reparto | 1.064 `train`, 133 `val`, 133 `test` |

| Clase común | Clase original | Cajas |
|---|---|---:|
| `person` | `person` | 3.887 |
| `helmet` | `blue helmet` (508), `red helmet` (536), `white helmet` (1.195), `yellow helmet` (1.299) | 3.538 |
| `vest` | `vest` | 1.784 |
| `bare_head` | no la anota | — |

- **No marca quién está sin casco o sin chaleco:** sirve para medir si se detecta cada cosa, no si se detecta la falta.
- **Las imágenes tienen muchos tamaños distintos**, a diferencia de las otras tres fuentes.

## SHEL5K

| | |
|---|---|
| Nombre en el repositorio | `shel5k` |
| Origen | [Mendeley Data, `9rcv8mm682`](https://data.mendeley.com/datasets/9rcv8mm682/4), versión 4 |
| Licencia | CC BY 4.0 |
| Formato | Pascal VOC (un XML por imagen) |
| Reparto | la fuente no trae uno: 3.500 `train`, 750 `val`, 750 `test`, sorteados con semilla fija |

| Clase común | Clase original | Cajas |
|---|---|---:|
| `person` | `person_with_helmet` (14.767), `person_no_helmet` (5.248), `person` (8) | 20.023 |
| `helmet` | `helmet` | 19.252 |
| `vest` | no la anota | — |
| `bare_head` | `head` | 6.120 |

No se convierten `head_with_helmet`, porque repite la caja del casco, ni `face`.

- **Es la que más cabezas descubiertas aporta al banco**, y distingue a las personas con casco de las que no lo llevan. De ahí
  sale su referencia por persona, `person_gt_shel5k.json`: 20.015 personas, 5.248 sin casco.
- **No anota chalecos**, así que no permite medir la falta de chaleco.
- **Las imágenes son chicas**, de unos 416 × 416 píxeles.

## PPE Siabar

| | |
|---|---|
| Nombre en el repositorio | `ppe_siabar` |
| Origen | [Roboflow Universe](https://universe.roboflow.com/siabar/ppe-dataset-for-workplace-safety), versión 1 |
| Licencia | CC BY 4.0 |
| Formato | YOLO |
| Reparto | 1.120 `train`, 326 `val`, 161 `test` |

| Clase común | Clase original | Cajas |
|---|---|---:|
| `person` | `Person` | 1.442 |
| `helmet` | `Helmet` | 1.386 |
| `vest` | `Vest` | 1.944 |
| `bare_head` | no la anota | — |

`Boots` no se convierte.

- **No es parte del banco.** Aporta sobre todo chalecos.
- **Tiene muchas tomas casi iguales** de unas pocas personas que posan, además de talleres, interiores y prendas sueltas. Para
  el ajuste fino se eligió una sola imagen de cada grupo parecido.
- Todas las imágenes miden 640 × 640.

## Las que no quedaron

- `construction_safety_hardhat`, de Kaggle, se eligió en junio de 2026 porque marcaba a las personas sin casco, pero la
  descarga ya no existía. Nunca se bajó.
- MOCS, en una copia de Roboflow que solo anota personas, se usó en una prueba piloto con una clase nueva. No es parte del
  banco.
- Las demás candidatas y sus puntajes están en la [metodología de selección](2026-06-18-metodologia-seleccion.md), y la primera
  versión de los datos, en [`legacy/`](../../legacy/README.md).

## Cómo se juntan en el banco

Cada fuente anota cosas distintas, así que se mide cada una por separado y después se juntan los resultados. Qué aporta cada
una, cómo se agrega y qué límites tiene está en la [ficha de `bench_v3`](../registry/bench_v3.md).
