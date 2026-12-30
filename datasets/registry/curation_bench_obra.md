# Curación `bench_obra` — sub-splits depurados del BENCH v2 (2026-07-23)

> Las menciones a «docs/operacion», «doc N» o a una ADR sin enlace son del cuaderno interno del equipo, que no se publica. No
> hacen falta para entender esta página.

**El original NO se modifica.** `processed/coco/bench/construction_site_safety_bench.json`
queda intacto como instrumento histórico (comparabilidad con Sprint 2). La curación es un
artefacto derivado aparte en `processed/coco/bench/curated/`, regenerable con:

```bash
python3 datasets/scripts/curate/build_bench_obra.py
```

## Por qué

Auditoría S0 del plan maestro de experimentos (`docs/operacion/63` del repo `docs`,
2026-07-23): el dataset Roboflow `construction_site_safety` mezcla fuentes que no son obra —
selfies indoor con barbijo COVID (con `bare_head` anotado sobre el pelo), imágenes de PASCAL
VOC (incl. un `vest` mal etiquetado sobre una camisa a cuadros), aeropuerto, casino, karting —
y trae 4 bboxes `bare_head` de ~2×2,5 px (indetectables por diseño). Medido: la contaminación
**inflaba el recall CR-01 ≈2×** (los selfies sin casco eran "violadores" triviales) y
**deprimía el AP de vest** (`docs/operacion/64`).

## Qué se ajustó exactamente respecto del original

Reglas (codificadas en el script, testeadas en `datasets/tests/test_bench_obra.py`):

1. **Exclusión por prefijo de archivo** (12 prefijos, tabla completa en el script y en
   `curated/bench_obra_manifest.json` con la lista imagen-por-imagen y su causa):
   `IMG_`, `Movie-on`, `Mask2`, `RPReplay`, `YouTube_FreeStock`, `airport_inside`, `casino`,
   `bookstore`, `Inside-merge`, `autox`, `2008_`, `2009_` → **49 imágenes excluidas**.
2. **Área mínima de bbox 9 px²** → **4 anotaciones `bare_head` sub-pixel excluidas**.

| | Original | `bench_obra` | Δ |
|---|---|---|---|
| Imágenes | 196 (82 test + 114 val) | **147** (62 test + 85 val) | −49 (−25%) |
| person | 340 | 262 | −78 |
| helmet | 189 | 159 | −30 |
| vest | 102 | 79 | −23 |
| bare_head | 110 | **61** | −49 (−45%) |

Nota: casi la mitad del GT de `bare_head` era contaminación (selfies) o sub-pixel — la
debilidad de la clase debe leerse contra el n depurado (61), no contra 110.

## Qué quedó adentro

✎ 2026-12-25. La exclusión se hizo por el nombre del archivo, después de mirar una muestra, y no alcanzó a todas. En diciembre de
2026 miramos las 147 una por una: **en 18 no se ve una obra, ni trabajo, ni maquinaria**. En otras 2 hay solo conos en
la calle.

Once de las 18 tienen gente: peatones, una jornada médica, una terminal, retratos, una plaza, una pista de carreras, un
joven en un cuarto. Las otras siete no: librerías, un pasillo de hospital, un edificio, unos colibríes.

| | En las 147 | En las 18 que no son de obra |
|---|---|---|
| Personas | 262 | 37 |
| Personas sin casco | 60 | 26 |
| Personas sin chaleco | 142 | 29 |

**El banco no se modifica**: está congelado y con él se midió todo. Lo que hicimos fue volver a calcular los resultados sin
esas fotos, con las mismas detecciones:

- **El orden de los modelos es el mismo.** El mAP50 en obra pasa de 0,503 a 0,514 con Grounding DINO tiny, de 0,464 a 0,469
  con base y de 0,405 a 0,417 con YOLOE-26x.
- **Deducir la falta sigue dando mejor que pedirla con una frase.** Con Grounding DINO tiny
  ([PER-01](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/tree/main/results/gen2/PER-01)), la F1 de «sin casco» pasa de 0,408 contra 0,189 a 0,333 contra 0,150, y la de
  «sin chaleco», de 0,479 contra 0,418 a 0,492 contra 0,426. Con base
  ([PER-02](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/tree/main/results/gen2/PER-02)) pasa lo mismo: 0,324 contra 0,143 y 0,557 contra 0,355.

Lo que sí cambia es cuánto pesan estas fotos en la cabeza descubierta: 26 de los 60 casos no son de obra. En la mitad con que
se informa el estado por persona quedan 17, en lugar de 28.

## Uso

Los resultados finales se informan sobre [`bench_v3`](bench_v3.md), por fuente y en conjunto; estas 147 fotos son una
de sus tres fuentes. El banco original de 196 imágenes queda solo como historia. Para evaluar una corrida del plano de
medios contra una de las dos partes:

```bash
python -m eovrt_media.tools.evaluate --run runs/<run_id> \
  --bench-coco ../e-ovrt_datasets/datasets/processed/coco/bench/curated/construction_site_safety_bench_obra_test.json \
  --person-gt ../e-ovrt_datasets/datasets/processed/coco/bench/curated/person_gt_bench_obra.json
```

Usar el archivo del split que corresponda al run (`_test` o `_val`) y pasar siempre las dos opciones: sin `--person-gt`, el
evaluador toma la referencia por persona del primer banco, que no se usa para medir.
