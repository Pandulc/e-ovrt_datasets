# `bench_v3`: el banco de imágenes

> Las menciones a «docs/operacion», «doc N» o a una ADR sin enlace son del cuaderno interno del equipo, que no se publica. No
> hacen falta para entender esta página.

**En pocas palabras.** Son 6.477 fotos de tres fuentes, con las cajas de cada persona, casco, chaleco y cabeza descubierta. Sirven
para medir qué ve un detector en una foto suelta, antes de pasar al video. Está congelado desde el 23 de julio de 2026: con su
huella se comprueba que es el mismo con el que se midió.

| Si querés… | Andá a |
|---|---|
| saber qué tiene | [Composición](#composición) |
| entender por qué son tres fuentes | [Qué anota cada una](#qué-anota-cada-fuente-y-cómo-se-agrega) |
| medir un modelo | [Uso](#uso) |
| saber qué cuidado pide cada cifra | [Salvedades](#salvedades-por-estrato) |
| bajarlo, comprobarlo o rehacerlo | [Cómo se arma](#cómo-se-arma) |

**Lo que más se confunde.** El chaleco se mide casi solo con CHV, y la cabeza descubierta, casi solo con SHEL5K. Por eso el total nunca
se cita solo. Y cada fuente se corre y se evalúa por separado: juntarlas en una sola corrida cuenta como errores detecciones que no
lo son.

Ampliación de `bench_obra` (147 imgs) con dos fuentes independientes auditadas: **CHV**
(académica, obra real) y **SHEL5K** (Mendeley, CC BY 4.0). Objetivo: reducir el intervalo de
confianza de las métricas por clase (`docs/operacion/66` del repo `docs`, plan de
ampliación) sin perder la trazabilidad de qué imagen viene de dónde.

## Composición

| Estrato | Origen | Imágenes | Aporta |
|---|---|---|---|
| `bench_obra_test` + `bench_obra_val` | `construction_site_safety` curado (doc 63) | 147 | núcleo con pasada visual muestral, todas las clases con negativos explícitos |
| `chv` | CHV (académico, GitHub ZijianWang; grant "open for free use" de los autores, SIN licencia formal — cita obligatoria `wang2021ppe`, imágenes no redistribuibles; verificado 2026-07-29, ver `license_registry.md`) | 1.330 | 2ª fuente person/helmet/vest; AP de chaleco de 0,55 (Grounding DINO tiny) a 0,58 (base) con las cuatro frases del banco |
| `shel5k` | SHEL5K (Mendeley 9rcv8mm682 v4, CC BY 4.0) | 5.000 | 3ª fuente; **bare_head nativo** (6.120 instancias vs 61 del núcleo) + `person_gt_shel5k.json` (5.248 violadores CR-01) |
| **Total** | | **6.477** | |

En los archivos, `stratum` tiene **cuatro** valores y no tres, porque la parte de obra va en dos: `bench_obra_val` (85),
`bench_obra_test` (62), `chv` (1.330) y `shel5k` (5.000). Cuando esta ficha o el informe hablan de tres estratos, están
juntando los dos de obra.

**Ninguna imagen de CHV se usó para entrenar.** El ajuste fino que probó el proyecto (`finetuning_v1`) la dejó afuera porque sus
1.330 imágenes están en este banco. Se entrenó con 2.203 imágenes de Construction Site Safety y 743 de PPE Siabar.

## Qué anota cada fuente y cómo se agrega

Las tres fuentes **no anotan las mismas clases** ni en cantidades parecidas. Eso define cómo
se lee cualquier número del bench.

| Clase | `bench_obra` (147) | `chv` (1.330) | `shel5k` (5.000) | Imágenes donde se evalúa | Fuente que domina |
|---|---|---|---|---|---|
| `person` | 262 | 3.887 | 20.023 | 6.477 | `shel5k`, 83 % |
| `helmet` | 159 | 3.538 | 19.252 | 6.477 | `shel5k`, 84 % |
| `vest` | 79 | 1.784 | — | 1.477 | `chv`, 96 % |
| `bare_head` | 61 | — | 6.120 | 5.147 | `shel5k`, 99 % |
| violadores CR-01 (`person_gt`) | 60 | — | 5.248 | — | `shel5k`, 99 % |

**Por qué tres fuentes.** Ninguna alcanza sola. `bench_obra` anota las cuatro clases, pero
con 79 `vest` y 61 `bare_head`. `chv` suma 1.784 `vest` y no anota `bare_head`. `shel5k`
suma 6.120 `bare_head` y no anota `vest`.

**Cómo se evalúa.** Es la regla que hace válido al bench:

1. Cada estrato se corre y se evalúa **por separado**, contra su propio COCO curado.
2. Una clase que el estrato no anota da AP `None` (`n_gt = 0` en `evaluate_bench.py`). No
   cuenta como cero, y las detecciones de esa clase sobre ese estrato **no cuentan como
   falsos positivos**: la referencia no puede decir si son correctas. Es el criterio de los
   bancos de anotación federada, como LVIS (Gupta et al., 2019): cada categoría se mide solo
   donde está anotada.
3. El AP de cada clase en el bench es el promedio de los estratos que la anotan, ponderado
   por `n_gt` (`curate/bench_v3_report.py`, `weighted_map50`).
4. El mAP50 agregado es la media simple de las cuatro clases.

**Qué es entonces el agregado.** Clase por clase, casi una sola fuente: el AP de `vest` del
bench es el de `chv`, y el de `bare_head` y el recall CR-01 son los de `shel5k`. `bench_obra`
pesa entre el 0,7 % y el 4,2 % según la clase. El «n = 6.477» vale para `person` y `helmet`;
`vest` se mide sobre 1.477 imágenes y `bare_head` sobre 5.147. Por eso el agregado nunca se
cita solo.

**Por qué no evaluar todo junto.** Medido con la combinación de referencia
(`gdino-tiny-560`): con una sola curva por clase sobre los estratos que la anotan, `vest` da
0,551 y `bare_head` 0,110. Si entraran los cuatro estratos sin distinguir, darían 0,331 y
0,076. La diferencia son 6.193 detecciones de `vest` sobre `shel5k` y 2.192 de `bare_head`
sobre `chv`, que pasarían a ser falsos positivos solo porque esa fuente no anota la clase.

**El orden de las combinaciones no depende de la regla** (mAP50):

| Regla de agregación | `gdino-tiny-560` | `gdino-base-560` | `yoloe-26x` |
|---|---|---|---|
| Oficial: ponderado por `n_gt` | 0,551 | 0,525 | 0,442 |
| Cada fuente pesa lo mismo | 0,545 | 0,496 | 0,437 |
| Una sola curva por clase, en los estratos que la anotan | 0,535 | 0,519 | 0,436 |
| Solo `bench_obra` (147) | 0,503 | 0,464 | 0,405 |

**La cifra de `bench_obra` usa otra regla.** El mAP50 de `bench_obra` que se publica (0,503
para la combinación de referencia) es el promedio de sus dos particiones ponderado por
**imágenes** (62 y 85), no por `n_gt` como el agregado. Con las 147 imágenes en una sola
curva da 0,511; el orden es el mismo. Al citar esa cifra, decir la regla.

El análisis, sus intervalos de confianza y el script que lo reproduce están en el repo `docs`:
`operacion/147` y `operacion/datos/147-banco-de-imagenes-agregacion/`.

## Salvedades por estrato

- **El mAP50 por estrato no se compara entre estratos** (✎ 2026-11-23): promedia cuatro
  clases en `bench_obra` y tres, distintas, en los otros dos (`chv` sin `bare_head`, que es
  la clase más difícil; `shel5k` sin `vest`). Con la combinación de referencia da 0,503 ·
  0,767 · 0,537. Con las dos clases que anotan los tres (`person` y `helmet`) da 0,733 ·
  0,874 · 0,739: en `bench_obra` y en `shel5k` rinde parecido, y en `chv` mejor.
- `bench_obra`: pasada visual **muestral**, no exhaustiva. Se miraron 36 de las 196 imágenes originales y el
  recorte a 147 se hizo por el nombre del archivo — mismo GT desde Sprint 2.
  ✎ 2026-12-25: después miramos las 147 y **18 no son de obra**. Tienen 26 de las 60 personas sin casco y 29 de las 142
  sin chaleco. El banco no se modifica. Sin esas fotos, ni el orden de los modelos ni la conclusión sobre cómo pedir la
  infracción cambian ([detalle](curation_bench_obra.md#qué-quedó-adentro)).
- `bench_obra` · **la persona a la que no se le marcó una falta figura con casco y con chaleco** (✎ 2026-12-25). El estado
  por persona sale de las marcas `NO-Hardhat` y `NO-Safety Vest` de la fuente. De las 202 personas «con casco», 56 no
  tienen ninguna caja de casco encima; de las 120 «con chaleco», 42 no tienen una de chaleco. Ahí entran personas a las
  que no se les ve la cabeza o el torso, y otras que la fuente no marcó. Si el sistema señala una falta en una de ellas,
  cuenta como error, así que la precisión por persona en estas fotos queda subestimada. Sin contarlas, la F1 de «sin casco»
  en [PER-01](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/tree/main/results/gen2/PER-01) pasa de
  0,408 a 0,488 y la de «sin chaleco», de 0,479 a 0,493; la conclusión es la misma. En `shel5k` no pasa: la fuente marca a
  cada persona con casco o sin casco.
- `bench_obra` · **la caja de `bare_head` no es la misma que en `shel5k`** (✎ 2026-11-23). La
  clase `NO-Hardhat` de la fuente cubre la parte superior de la cabeza; la clase `head` de
  SHEL5K, la cabeza entera, que es lo que dibujan los modelos. Medido sobre la referencia: el
  alto de la caja es 0,12 del alto de la persona en `bench_obra` (menos que el de su caja de
  casco, 0,14) y 0,18 en `shel5k` (más que el de su casco, 0,15). Medido sobre las
  detecciones centradas en una caja de referencia: su área es 1,85 a 1,99 veces la de la
  referencia en `bench_obra` y 1,01 a 1,09 veces en `shel5k`. Consecuencia: el AP@0,5 de
  `bare_head` en `bench_obra` (≈ 0,02) **subestima** lo que se detecta. Con la combinación de
  referencia, de 61 cajas hay 8 aciertos y otras 11 con una detección de IoU entre 0,3 y 0,5.
  El recall CR-01 no depende de esa caja (usa el centro de la detección en la región de
  cabeza) y da 24 de 60.
- `bench_obra` · **una de las 60 personas sin casco lo lleva puesto** (✎ 2026-12-25). En la
  foto `ppe_0665` (partición `val`), la marca de cabeza descubierta de una persona cae también
  en la región de la cabeza de la que está atrás, y el programa se la asigna a las dos. Serían
  59. No se corrige porque el banco está congelado. Con la combinación de referencia, el recall
  de CR-01 pasaría de 24 de 60 a 24 de 59. La comparación entre deducir la falta y pedirla
  (pruebas PER-01 y PER-02) no cambia: esa foto está en la mitad con que se ajustan los umbrales.
- `chv`: dominio mixto obra/industrial-adyacente (scoring original: "parcial"); algunas
  imágenes de stock con watermark. Sin negativos explícitos ⇒ no aporta CR-01/CR-02.
- `shel5k`: resolución uniforme 416×416 (✎ 2026-08-28: **aproximado, no literal** — medido
  sobre el JSON: 416×415 en 2.461 imgs · 416×416 en 2.192 · 415×416 en 324 · 415×415 en 23;
  `docs/operacion/130`) (preprocesado Roboflow — objetos gruesos, "obra" en
  sentido amplio: incluye industria/mantenimiento, no solo construcción civil);
  mirror-padding horneado en ~2–10% de las imágenes con GT sobre las franjas espejadas;
  `has_vest` no anotado (person_gt_shel5k solo cubre CR-01, nunca CR-02).
- `shel5k` · **`person` no está anotada de forma exhaustiva** (✎ 2026-11-23). 4.395 de sus
  25.372 cabezas anotadas (`helmet` o `bare_head`), el 17,3 %, no tienen caja de persona; en
  `bench_obra` son el 4,5 % y en `chv` el 3,1 %. Una persona real sin caja convierte en falso
  positivo a la detección que la encuentra, así que el AP de `person` en `shel5k` es una cota
  inferior. Afecta a todas las combinaciones por igual: de las detecciones de `person` lejos
  de toda persona anotada, caen sobre una de esas cabezas 779 de 3.160 con `gdino-tiny-560` y
  707 de 2.825 con `yoloe-26x`. Tampoco entran al `person_gt`: los 5.248 violadores CR-01 son
  las personas anotadas sin casco, no las 6.120 cabezas descubiertas.

## Uso

Reportar SIEMPRE por estrato y agregado (nunca solo el agregado): un modelo puede rendir
distinto en 416×416 uniforme que en `bench_obra` de resolución variable. El agregado
ponderado por n es el número de cierre; el desglose por estrato es el diagnóstico.

Se evalúa desde el [plano de medios](https://github.com/simonll4/e-ovrt-vdp-media-plane), **una
corrida por estrato, nunca una sola con todas las imágenes**. Por ejemplo, una corrida sobre
las 62 imágenes de `test` del núcleo de obra:

```bash
BENCH=../e-ovrt_datasets/datasets/processed/coco/bench/curated
python -m eovrt_media.tools.evaluate --run runs/<run_id> \
  --bench-coco $BENCH/construction_site_safety_bench_obra_test.json \
  --person-gt  $BENCH/person_gt_bench_obra.json
```

| La corrida procesó | `--bench-coco` | `--person-gt` (para el recall de CR-01) |
|---|---|---|
| `bench_obra`, partición `test` (62) | `construction_site_safety_bench_obra_test.json` | `person_gt_bench_obra.json` |
| `bench_obra`, partición `val` (85) | `construction_site_safety_bench_obra_val.json` | `person_gt_bench_obra.json` |
| `shel5k` (5.000) | `bench_stratum_shel5k.json` | `person_gt_shel5k.json` |
| `chv` (1.330) | `bench_stratum_chv.json` | `person_gt_bench_obra.json`: no tiene personas de estas imágenes, así que el recall sale vacío |

**Pasar siempre las dos opciones.** Sin ellas, el evaluador toma el primer banco del
proyecto, que no se usa para medir (ver el recuadro del final).

> **Por qué una corrida por estrato.** El evaluador restringe la referencia a
> las imágenes de la corrida, así que con un solo estrato da lo mismo usar su COCO o
> `bench_v3.json`. Una corrida que mezcle estratos y se evalúe contra `bench_v3.json`
> cuenta como falsos positivos las detecciones de `vest` sobre `shel5k` y las de `bare_head`
> sobre `chv` (ver «Qué anota cada fuente y cómo se agrega»). Las cifras publicadas salen de
> cuatro corridas, una por estrato, cada una contra su COCO curado, agregadas con
> `curate/bench_v3_report.py`.

Para CR-01 con GT persona-nivel, usar `curated/person_gt_bench_obra.json` (núcleo, 262
personas / 60 violadores CR-01) o `person_gt_shel5k.json` según qué imágenes procesó el
run — **no existe un person_gt fusionado** (los formatos son compatibles pero el runner ya
restringe por basename del run, así que evaluar cada fuente por separado y sumar
violadores/detectados es más trazable que fusionar de antemano).

**Para CR-02**, la referencia es `curated/person_gt_bench_obra_v2.json`: 142 personas sin chaleco, sacadas de las que la fuente
marca explícitamente así. No sirve `person_gt_bench_obra.json`, que da a todas por «con chaleco» y vale solo para CR-01. Solo
se puede medir en la parte de obra: ni CHV ni SHEL5K anotan a quién le falta el chaleco.

Las dos referencias con que se puntúa el estado por persona se rehacen así, desde la raíz del
repositorio. La primera necesita las anotaciones originales de Construction Site Safety, que se
bajan con `download_construction_site_safety.sh`; las de SHEL5K están en git. El segundo programa
no tiene opciones y escribe directamente sobre el archivo del banco.

```bash
python3 datasets/scripts/bench/person_gt_cr02.py \
  --coco datasets/processed/coco/bench/curated/construction_site_safety_bench_obra_val.json \
         datasets/processed/coco/bench/curated/construction_site_safety_bench_obra_test.json \
  --raw-root datasets/raw/construction_site_safety \
  --out datasets/processed/coco/bench/curated/person_gt_bench_obra_v2.json
python3 datasets/scripts/bench/build_person_gt_shel5k.py
git status --short datasets/processed/coco/bench/     # no muestra nada: quedaron iguales
```

> **PROHIBIDO para evaluación: `processed/coco/bench/person_gt.json` (18-jun) es
> HISTÓRICO.** Se construyó sobre el BENCH contaminado de 196 imágenes: 46 de sus 111
> violadores CR-01 (41%) viven en las 49 imágenes que la curación del 23-jul excluyó
> (selfies COVID, PASCAL VOC, …) — usarlo reintroduce la inflación ≈2× del recall CR-01
> que la curación corrigió. El GT vigente del núcleo es
> `curated/person_gt_bench_obra.json`, regenerable con:
>
> ```bash
> python3 datasets/scripts/bench/build_person_gt.py \
>   --coco datasets/processed/coco/bench/curated/construction_site_safety_bench_obra_val.json \
>          datasets/processed/coco/bench/curated/construction_site_safety_bench_obra_test.json \
>   --out datasets/processed/coco/bench/curated/person_gt_bench_obra.json
> ```
>
> (60 y no 65 violadores: además de las 49 imágenes, la curación removió 4 `bare_head`
> sub-pixel en 2 imágenes conservadas — `curation_bench_obra.md` §2; verificado en
> `datasets/tests/test_person_gt_bench_obra.py`.)

## Cómo se arma

**No hace falta armarlo para medir**: `bench_v3.json` está en git, y alcanza con bajar las imágenes. Los comandos para bajarlas,
comprobarlas y rehacer el banco desde sus fuentes están en
[el README](../../README.md#cómo-se-rearma-bench_v3).

Es una cadena. Cada archivo sale del anterior:

| Artefacto | Generador | Fuente |
|---|---|---|
| `construction_site_safety_bench_obra_{test,val}.json` (147) | `curate/build_bench_obra.py` | `processed/coco/bench/construction_site_safety_bench.json` |
| `bench_stratum_chv.json` (1.330) | `curate/build_bench_strata.py` | `processed/coco/canonical_v2/chv/{train,val,test}.json` |
| `bench_stratum_shel5k.json` (5.000) | `curate/build_bench_strata.py` | `processed/coco/canonical_v2/shel5k/{train,val,test}.json` |
| `bench_v3.json` + manifest (6.477) | `curate/build_bench_v3.py` | los 4 anteriores |

`build_bench_v3.py`, el último paso, junta los cuatro archivos de `processed/coco/bench/curated/`: renumera las imágenes y las
anotaciones, le deja a cada imagen su `stratum` y escribe `bench_v3.json` y `bench_v3_manifest.json`, con los conteos y la
huella de cada parte. Antes de la cadena están las vistas `canonical_v2`, que arma `convert_datasets.py` desde las imágenes
bajadas ([guía de conversiones](../documentation/guia_conversiones.md)).

### Comprobar que es el mismo

```bash
sha256sum datasets/processed/coco/bench/curated/bench_v3.json      # tiene que dar el `bench_v3_sha256` de bench_v3_manifest.json
python3 datasets/scripts/curate/build_bench_strata.py --verify     # las partes de CHV y SHEL5K salen iguales de sus fuentes
python3 datasets/scripts/curate/check_primer_banco.py              # el primer banco, del que sale la parte de obra, también
```

El primero anda en un clon recién bajado; los otros dos necesitan las fuentes convertidas. Las huellas y los conteos están
además en `datasets/tests/test_bench_v3_freeze.py` y `datasets/tests/test_bench_strata.py`, que se saltean lo que no esté en
disco.

### De qué está hecha cada parte

- **La de obra** sale de `construction_site_safety_bench.json`, el primer banco, de 196 imágenes. Es la unión de `val` y `test` de
  Construction Site Safety, en ese orden. Quedaron 147, elegidas por el nombre del archivo
  ([por qué](curation_bench_obra.md)).
- **CHV y SHEL5K** entran completas: cada una es la concatenación de sus tres particiones, en el orden `train`, `val`, `test`. Son
  1.064 + 133 + 133 = 1.330 imágenes con 9.209 anotaciones, y 3.500 + 750 + 750 = 5.000 con 45.395. No hay filtro ni muestreo. La
  semilla 42 que aparece en el código es la del reparto de SHEL5K, en `convert_datasets.py`.
- **La huella depende de cómo se escribe el archivo.** Los de cada parte van con `json.dumps` sin opciones, y `bench_v3.json`, con
  `sort_keys=True`. Emprolijar uno cambia su huella aunque el contenido sea el mismo.

## Historial

Notas de cuando se armó y se fue corrigiendo la ficha. No hacen falta para usar el banco.

- **2026-07-23.** Se arma `bench_v3`.
- **2026-07-29.** Hasta ese día el JSON estaba escrito sin `sort_keys` y `sha256sum` NO reproducía el `bench_v3_sha256` (había que re-serializar ordenado); el freeze era válido igual — las fuentes coincidían byte a byte — pero no verificable directo. El contenido del bench no cambió al alinearlo (mismos conteos, mismo `bench_v3_sha256`: `4557024e…`), solo el orden de claves del archivo.
- **2026-08-19.** Las partes de CHV y SHEL5K, que se habían armado sin guardar el programa, pasan a tener uno:
  `build_bench_strata.py`. Las rehace byte por byte, con las huellas congeladas (`chv` `6d15ff9b…`, `shel5k` `bf35f63b…`). El
  programa escribe en una carpeta temporal y se niega a hacerlo dentro de `curated/`, salvo con `--allow-frozen-overwrite`.
- **2026-08-28.** Se aclara que `stratum` tiene cuatro valores, que CHV figuraba como fuente de entrenamiento solo en una vista
  archivada el 15 de agosto (`train_v2`) y qué referencia corresponde a CR-02.
- **2026-11-23.** Se escribe qué anota cada fuente y cómo se agrega, con el análisis que lo respalda, y se corrigen las salvedades.
- **2026-12-25.** Se miran las 147 imágenes de obra, y 18 no lo son. Se agrega `check_primer_banco.py`.
