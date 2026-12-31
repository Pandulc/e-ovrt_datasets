# Registry — `clip_bench` (banco de clips con GT temporal)

> Las menciones a «docs/operacion», «doc N» o a una ADR sin enlace son del cuaderno interno del equipo, que no se publica. No
> hacen falta para entender esta página.

**En pocas palabras.** Son 47 videos cortos. En cada uno, una persona corrigió a mano quién
lleva casco y chaleco en cada cuadro, y un script calcula de ahí los *episodios*: los
tramos en que alguien está sin casco al menos 4 s (CR-01) o sin chaleco al menos 7 s
(CR-02). Contra los episodios se comparan las alertas de la plataforma: si avisó, cuánto
tardó y si avisó de más. La cuenta mira qué falta y en qué momento, no a quién señala la
alerta. Los videos no están en git; las anotaciones, los episodios y las
huellas para comprobarlos, sí.

| Palabra | Qué quiere decir en esta ficha |
|---|---|
| GT (*ground truth*) o referencia | lo que quedó anotado después de esa corrección; contra eso se mide |
| Bloque A, rodaje | 34 clips propios, actuados según un guion |
| Bloque o estrato B, obra real, lote de internet | 13 clips de un canal público de YouTube, sin guion |
| Clip negativo | no tiene ningún episodio: una alerta ahí es una falsa alarma, salvo que caiga durante una falta anotada demasiado corta para avisar, que se cuenta aparte (`sub_threshold_count`) |
| *Soak* | un clip negativo de cinco minutos o más, el único que sirve para calcular falsas alarmas por hora (FAR/hora) |
| `unknown` | en ese tramo no se alcanza a ver si la persona lleva el casco o el chaleco |
| Nivel A / Nivel B | estado de cada persona, cuadro por cuadro / alertas contra episodios |

Análogo de [`bench_v3.md`](bench_v3.md) para **video**. El bench de imágenes mide
percepción (mAP, AP@0.5); este banco mide **patrones de riesgo con GT temporal**:
precision/recall de episodios, tiempo hasta la alerta (`t_alert-system`), tiempo hasta la
primera detección (TTFD) y proporción de detección sostenida (SDR).

- **Estado:** `reportable` (los 47 clips en `gt_ready`) — **2026-08-09**. El lote de
  internet quedó CERRADO: 13 de 14 con GT; `v08_c01` excluido con causa (§1.1). La
  referencia vigente es la del **2026-10-26** (revisión dirigida, L2).
- **Huella de la referencia:** la del archivo `clip_bench.sha256`,
  `df45a01cdb99bd098e658acb7d4b28686fd11616fb432980288ddcd268bc3b57`. Cubre los
  episodios, las anotaciones y las fichas de los 47 clips: es la que hay que citar para
  decir con qué versión se midió.
- **Manifest:** `datasets/processed/clip_bench/clip_bench_manifest.json`
  (`schema_version: clip_bench_manifest.v1`)
- **Huella de la lista de clips:** la de `manifest.yaml`, `3f14f50a53c0…`. Identifica los
  clips y sus videos; **no cubre la referencia**, y por eso no cambió en octubre.
  - Versiones anteriores, verificables en git: 34 clips del rodaje, `cef5082e…` (commit
    `f7a27fe6`, el que citan T1/T2/D1/H1/G1/B1/R1–R6), y 47 clips antes de la revisión
    ciega, `299ccc19…` (commit `907d50fa`). Entre las dos hubo versiones de trabajo con 37
    clips (`6b75ac6e…`) y con 38 (`4437eb6d…`) que no llegaron a un commit.
  - La **revisión ciega del GT** del 2026-08-09 (doc 113 §B) tocó solo 2 filas, `v04_c02` y
    `v01_c01`, que pasaron a negativos por corrección firmada. Las filas del rodaje nunca
    cambiaron.
- **Campañas de la etapa de desarrollo:** las del rodaje (T1…R6) se congelaron contra la
  versión de 34 clips y **no incluyen** el estrato B, por diseño. Las del estrato B (i1/i2,
  na1) corrieron por última vez el 2026-08-09, **con los 13 clips**, y se **re-evaluaron el
  mismo día contra el GT ya revisado** (mismas detecciones; determinismo 11/11). Ver §2.1.
- **Comprobar que nada cambió:**
  `cd datasets/processed/clip_bench && sha256sum -c clip_bench.sha256`

## 1. Composición

Valores vigentes, contados en `gt/` (los episodios) y `meta/` (las fichas):

| | Banco completo | Rodaje (bloque A) | Obra real (bloque B) |
|---|---|---|---|
| Clips | **47**, todos con GT, todos `gt_ready` | 34, del 2026-07-25 | 13 de 14 |
| Escenarios | P1:13 P2:5 P3:2 P4:2 P5:13 P6:2 P7:4 P8:1 P9:5 | P1:11 P2:5 P3:2 P4:2 P5:2 P6:2 P7:4 P8:1 P9:5 | P1:2 P5:11 |
| Positivos / negativos / **soak** | 32 / **15** / **1** | 30 / 4 / 0 | 2 / 11 / 1 |
| Episodios | **35** — CR-01: 28, CR-02: 7 | **33** — CR-01: 26, CR-02: 7 | **2** — CR-01: 2 |
| Duración total | 1.976.837 ms (**32 min 57 s**) | 1.072.736 ms (17 min 53 s) | 904.101 ms (15 min 4 s) |
| Duración negativa | 981.101 ms (**0,2725 h**) | 128.834 ms (0,0358 h) | 852.267 ms (0,2367 h) |
| **Denominador FAR/hora** | **0,1027 h** (el soak `v06_c01`) | 0,0 h | 0,1027 h |

**Cuántos episodios y desde cuándo.** La cantidad cambió tres veces; cada versión está en
git (`clip_bench_manifest.json`). Un número distinto en otro documento es de una versión
anterior.

| Desde | Clips | Episodios del banco | Rodaje | Obra real | Por qué cambió |
|---|---|---|---|---|---|
| 2026-08-03 | 34 | 35 | 35 | — | primera versión, solo con el rodaje |
| 2026-08-09 | 47 | 40 | 35 | 5 | entran los 13 clips de obra real |
| 2026-08-09, tras la revisión a ciegas | 47 | 37 | 35 | 2 | tres episodios de obra real eran errores de anotación (`v04_c02`, dos, y `v01_c01`) |
| **2026-10-26 (vigente)** | **47** | **35** | **33** | **2** | la revisión dirigida reunió dos episodios del rodaje que la anotación había partido en dos (`a_p1_c05` y `a_p7_c03`) |

El 35 aparece dos veces y no cuenta lo mismo: en agosto era el rodaje solo; hoy es el
banco entero. También se lee 34: son los episodios del rodaje que entraban en el cálculo
antes de octubre, cuando uno de los 35 quedaba afuera. Hoy entran los 33.

**Qué pasa en cada escenario** (los del guion del rodaje; en obra real la etiqueta se puso
al elegir el clip y se corrigió con la anotación, §1.1):

| Escenario | Qué pasa en el clip | Clips |
|---|---|---|
| P1 | una persona se queda sin casco | 13 |
| P2 | una persona se queda sin chaleco | 5 |
| P3 | se saca el casco unos 3 s, menos de lo que pide la regla: no tiene que haber alerta | 2 |
| P4 | se vuelve a poner el casco y sigue en cuadro: la alerta tiene que cerrarse | 2 |
| P5 | todos cumplen: no tiene que haber alerta | 13 |
| P6 | la misma persona queda sin casco y sin chaleco | 2 |
| P7 | dos o más personas a la vez, una sin casco; en algunos clips se cruzan | 4 |
| P8 | la persona sin casco sale de cuadro y vuelve a entrar: son dos episodios | 1 |
| P9 | algo que se confunde con el casco puesto: gorro, gorra o el casco en la mano | 5 |

Las notas que siguen cuentan cómo se llegó a esa composición. Cada una tiene los números de
su fecha.

> **✎ 2026-08-09, revisión ciega del GT (doc 113 §B).** Los 5 episodios del estrato B se
> re-revisaron a ciegas: 3 cayeron por
> corrección firmada (`v04_c02` CR-01+CR-02: sujeto en cabina de máquina, estado no
> observable; `v01_c01` CR-01: contraluz). `v04_c02` y `v01_c01` son **negativos**
> (P5). La composición pasó de 34/13/40-episodios a **32/15/37** (32/15/35 desde
> octubre). Cuenta de calidad
> del GT del lote: **5 de 7 declaraciones de episodio eran errores**, y las cinco declaraban
> una falta de más. En cuatro el estado no se alcanzaba a ver; en la otra (`v06_c01`) el chaleco
> estaba puesto y a la vista. Tres las encontró esta revisión ciega y dos, la revisión en CVAT del
> 7 de agosto. Es la evidencia más directa de la frontera de juzgabilidad, ahora medida también en
> el anotador.
>
> ✎ 2026-12-25 — Las dos primeras correcciones se hicieron al revisar casos donde el sistema y la
> referencia discrepaban. Para no revisar sólo esos, los cinco episodios restantes se volvieron a mirar
> a ciegas, y tres resultaron errores. Las dos revisiones examinaron las faltas declaradas; no hubo una
> búsqueda a ciegas de faltas sin anotar.

> **✎ 2026-08-09 — EL LOTE DE INTERNET QUEDÓ CERRADO: 13 de 14 con GT.** Entraron 8
> clips en dos tandas (7 el 08-09 + `v02_c01`): **2 positivos** (`v01_c02` evaluable;
> `v01_c01` **censurado** por A1 — su episodio arranca a 31,6 s en un clip de 37,2 s) y
> **6 negativos**. El tiempo negativo llega a **0,2544 h**, pero el **denominador de
> FAR/hora no se mueve**: ninguno alcanza los 5 min del gate de soak, así que suman
> control de FP, no denominador. Aporte cualitativo: `v04_c03` es **el único negativo
> nocturno del banco** (desde la revisión ciega son dos, con `v04_c02`) y con él el eje
> nocturno llega a n=3.
>
> **`v08_c01` queda EXCLUIDO con causa** (decisión del equipo): el lote ya cumplió su
> función con 13 clips y anotar el 14º no cambia conclusiones. **No es un pendiente** —
> es cobertura no ejecutada con causa (doc 57 §7.6). Su `.mp4` y su pre-anotación siguen
> en disco; sin GT humano no es promovible y ninguna campaña lo toca. Ficha con el
> bloque `excluded:` en `datasets-videos/v08_c01.clip.yaml`.

> `v03_c02` (2026-08-07) **suma negativo pero no denominador**: 104.900 ms de obra real
> en cumplimiento que engordan la duración negativa (0,1548 → 0,1840 h) sin tocar el
> denominador de FAR/hora, que sigue siendo el único soak (≥5 min, doc 57 §3.2 G1).
> Su aporte es **control de falsos positivos**: cualquier alerta sobre él es un FP.

> **✎ 2026-08-07 — el banco tiene por primera vez un denominador de FAR/hora.**
> `v06_c01` (6:09,6 continuos) era el único candidato a soak por duración; su GT decía
> que tenía un episodio CR-02 y por eso no calificaba. La **revisión visual en CVAT
> determinó que ese episodio era un error de anotación** (la persona sí llevaba
> chaleco) y se corrigió con firma (`annotation.attribute_corrections`, doc 108 §6).
> El clip pasó a negativo/P5 y habilitó el denominador. **El FAR medido es malo**
> —**29,2 FA/hora en escena, 1.850,8 por sujeto**— y eso **precisa D-90.1 en vez de
> derogarla**: la cota "≤1 FA/hora" sigue exigiendo 3,0 h que el banco no tiene, pero
> ya no hace falta declarar la métrica no medible cuando el dato la refuta.

### 1.1 Estrato B — lote de internet (docs 102, 108, 110 y 111)

**Trece** de los 14 clips de obra real NO guionada (canal `@HospitalConstruction`,
§Material de VIDEO de `license_registry.md`), con GT humano de CVAT. **Levantan L4.**
El lote está **CERRADO**: el 14º (`v08_c01`) queda excluido con causa (abajo).

| clip | duración | escenario | GT | luz |
|---|---|---|---|---|
| `v01_c01` | 37.200 ms | P5 | negativo — **tras corrección firmada 08-09** (casco a contraluz no observable; el ep censurado que tenía era error) | diurna |
| `v01_c02` | 32.767 ms | P1 | 1 ep CR-01 `0 → 15.633 ms` — evaluable, **sin pre-roll** | diurna |
| `v02_c01` | 48.900 ms | P5 | negativo — sin un solo atributo en `false` en los 7 tracks | diurna |
| `v03_c01` | 22.000 ms | P5 | negativo | diurna |
| `v03_c02` | 104.900 ms | P5 | negativo — tras corrección firmada | diurna |
| `v04_c01` | 19.067 ms | P1 | 1 ep CR-01 `3.967 → 17.967 ms` | **nocturna** |
| `v04_c02` | 28.000 ms | P5 | negativo — **tras corrección firmada 08-09** (sujeto en cabina, estado no observable; sus 2 ep eran error) | **nocturna** |
| `v04_c03` | 32.133 ms | P5 | negativo — con `v04_c02`, los dos negativos nocturnos del banco | **nocturna** |
| `v05_c01` | 78.500 ms | P5 | negativo — 17 tracks | diurna |
| `v06_c01` | 369.567 ms | P5 | negativo — **el clip SOAK** — tras corrección firmada | diurna |
| `v07_c01` | 26.867 ms | P5 | negativo | diurna |
| `v09_c01` | 45.167 ms | P5 | negativo | diurna |
| `v10_c01` | 59.033 ms | P5 | negativo — fachada en altura (arnés, no chalecos) | diurna |

**2 episodios, ambos evaluables** (✎ 08-09: eran "5, 4 evaluables" antes de la revisión
ciega — cayeron los 2 de `v04_c02` y el censurado de `v01_c01`). Uno lleva aviso de
**pre-roll** (`v01_c02`, onset en t=0): su TTFD es artefacto del recorte.

**La curación de escenarios acertó 11 de 13** (✎ 08-09, corregido el 2026-12-25: decía 9; antes
todavía, "7 de 13" con el GT pre-revisión). Se fijaron antes de anotar; el GT de primera pasada los
desmintió en varios casos, pero las revisiones dejaron el saldo así:
`v04_c01` P8→**P1** y `v01_c02` P5→**P1** son las dos correcciones reales de curación;
`v06_c01`, `v03_c02`, `v04_c02` y `v01_c01` recorrieron P5→positivo→**P5** (la
expectativa original era la correcta; lo que estaba mal era la anotación, corregida con
firma). Los 7 que acertaron de entrada son negativos (`v02_c01`, `v03_c01`, `v04_c03`, `v05_c01`,
`v07_c01`, `v09_c01` y `v10_c01`). D-90.1 ya advertía que `scenario`
en este lote era expectativa, no hecho — y el saldo final le da la razón a la curación
más que al GT de primera pasada.

**El 14º clip, `v08_c01`, NO se anota — exclusión declarada (equipo, 2026-08-09).**
50,2 s diurnos, expectativa de curación `P5`. Causa: el lote ya cumplió su función
(levantar L4) con 13 clips, y el 14º no cambia conclusiones — sería más tiempo negativo
corto para un denominador que no depende de él. **No es un pendiente: es cobertura no
ejecutada con causa** (doc 57 §7.6). Su `.mp4` y su pre-anotación quedan en disco por si
alguna vez se decide anotarlo; sin GT humano no es promovible y ninguna campaña lo toca.
Su ficha lleva el bloque `excluded: true` con firma y fecha.

**Dos dudas de la primera pasada, resueltas en la revisión ciega del 2026-08-09.** El
sujeto del episodio de `v01_c01` está dentro del edificio y a contraluz —la cabeza no es
claramente observable, misma familia que `v03_c02`—: pasó a `unknown` con corrección
firmada y el episodio cayó. El de `v01_c02` aparentaba cabeza descubierta, con un
compañero con casco al lado: se confirmó y el episodio se mantiene.

**Corrección firmada de `v06_c01` (2026-08-07, doc 108 §6).** La revisión visual en
CVAT del track 110 determinó que el `has_vest: false` de los frames 10272–10665 era
**error de anotación**: la persona sí llevaba chaleco. Se corrigió con
`annotation.attribute_corrections` (mecanismo nuevo: pisa un valor explícito del
anotador, con `previous_value` verificado, `track_id` obligatorio y firma) y el clip
pasó a negativo. Los otros dos tramos que la auditoría había marcado (`unknown` en
9935–10205 y 10207–10271) quedaron **confirmados como incertidumbre legítima**: el
sujeto está al borde del plano o detrás de rejas.

**Corrección firmada de `v03_c02` (2026-08-07, doc 110).** El export crudo dejaba
**1 episodio CR-01 de 4.000 ms EXACTOS** (16.400 → 20.400 ms), sostenido por un solo
track: el **operador sentado en la cabina de la excavadora** (track 0, entra en el frame
492). La revisión visual determinó dos cosas sobre ese sujeto: lleva **chaleco naranja
de alta visibilidad** claramente visible a través del vidrio (el `has_vest: false` era
error de anotación) y su **cabeza no es observable en ningún frame** — el marco y el
reflejo de la cabina la tapan, así que el `has_helmet` venía partido en conjeturas
(`false` en 190 cajas, `true` en 12). Se corrigió con **4 entradas** de
`attribute_corrections` (una por atributo y tramo, porque el guard de `previous_value`
exige coincidencia caja por caja): vest `false→true` y helmet `false/true→unknown` en
las 202 cajas del track. El clip pasó a **negativo/P5**. Es la primera vez que el
mecanismo se usa para resolver a **`unknown`** en vez de a un valor explícito: la
incertidumbre no fabrica una violación, y tampoco un cumplimiento. **El episodio
eliminado era el positivo más frágil del banco** (4.000 ms contra un umbral de 4.000 ms,
todo él sobre atributos no observables), así que sacarlo endurece el banco.

## 2. Procedencia

Esta sección es la cadena técnica. El trabajo de anotación contado de punta a punta, con su volumen y cuánto cambió del
borrador, está en [cómo se anotó el banco de video](../../datasets-videos/docs/como-se-anoto.md).

1. **Rodaje** 2026-07-25, Bloque A, guionado (doc 69 = guion operativo; fichas por
   clip en `datasets-videos/docs/ficha-eventos-rodaje.md`). Fuentes: OAK-D PoE (26 clips) y DVR, la cámara
   IP (8), que graba a 15 cuadros por segundo: al llevarla a 30, cada cuadro queda dos veces.
   Consentimientos de los participantes: administrativo del rodaje.
2. **Etapa 0** — `prepare_clip.sh`: normalización a CFR sin audio + `.info.json`
   (fps entero, `n_frames`, sha256). Sin esto el mapeo frame↔ms no es exacto.
3. **Pre-anotación** — `preannotate_video` con Grounding DINO **base**, y no con el modelo del
   perfil operativo (tiny), para no medirlo contra sus propias cajas. Es de la misma familia y
   también se evalúa, como contraste: el sesgo se reduce, no se elimina. Seguimiento con ByteTrack.
4. **Corrección humana en CVAT** — proyecto `TFG`, en el servidor del equipo. Del **rodaje**
   el export fue a nivel PROYECTO, que numera los frames en un espacio global y
   continuo; se dividió con `split_cvat_project.py` (rebase de frames +
   `<meta><task><size>` para reactivar el guard I2). Sin ese paso el GT sale
   **negativo en silencio** (doc 80 §2). ⚠️ Del **estrato B y el piloto** los exports
   llegaron a nivel **TASK** y `split_cvat_project.py` NO se aplica: sería el error
   simétrico. **Mirar `meta/task` vs `meta/project` antes de decidir** (doc 102 §1.1).
5. **Adjudicación de huecos `unknown`** — 6 clips del rodaje (limitación L3), vía
   `apply_adjudications.py`, que **solo convierte `unknown`** y se niega a pisar
   valores explícitos del anotador.
6. **Corrección de identidad** (2026-10-26, `a_p7_c02`, `a_p7_c03` y `a_p8_c01`) —
   `apply_identity_corrections.py`: vuelve a unir a una persona que la anotación había
   partido en varias trayectorias, con firma y motivo en el `clip.yaml`. Ver L2.
7. **Corrección de valores explícitos** (desde el 2026-08-07: cuatro clips de obra real
   en agosto y ocho del rodaje en octubre) —
   `apply_attribute_corrections.py`, mecanismo aparte y con más ceremonia (9 campos,
   `track_id` obligatorio, `previous_value` verificado, idempotente). Es el único
   camino por el que un valor `true`/`false` del anotador puede cambiar, y exige firma
   + rationale en el `clip.yaml`. Ver §1.1 y L2.
8. **Derivación** — `derive_clip_gt.py`, pattern set **`cr01_cr02_v2`**
   (CR-01 4000 ms / CR-02 7000 ms). Nunca v1: produce falsos `missed`.
9. **Promoción y ensamblado** — `promote_clip.py` (el estado sale de los archivos que
   existen, salvo que se fuerce con `--state`) + `build_clip_bench.py`. ⚠️ `promote_clip` hace
   round-trip del YAML y **borra los comentarios de `manifest.yaml`** (pasó 3 veces el
   2026-08-06/07): revisar el bloque del final tras cada promoción.

### 2.1 Campañas que consumen este banco

**Los resultados finales** se midieron con los 47 clips y la referencia vigente
(`clip_bench.sha256` = `df45a01c…`): están en
[e-ovrt-vdp-experimental-setup](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/results/README.md).
La tabla que sigue es de la **etapa de desarrollo** (agosto de 2026), con la referencia
anterior; las carpetas son de ese mismo repositorio.

| estrato | Nivel B | Nivel A |
|---|---|---|
| A (rodaje, 34) | `results/clip_bench/` — T1, T2, D1, H1, G1, B1, R1–R6 (congeladas contra el freeze `cef5082e`) | — |
| B (internet, 13) | `results/clip_bench/i1_…_scene_internet` · `i2_…_subject_internet` | `results/bench_nivel_a/na1_gdinotiny560_v2short_video` |
| Piloto (4, `_retired/`) | **no aplica** (censura A1) | ídem `na1_…` |

`v03_c02` entró al banco el 2026-08-07, después de las primeras corridas de i1, i2 y na1.
Su última corrida, del 2026-08-09, ya incluye los 13 clips. La regla que se siguió: la
campaña se vuelve a correr completa contra la versión nueva del banco; nunca se mezclan
dos versiones en una tabla.

Artefactos supersedidos y por qué: `docs/operacion/datos/109-SUPERSEDIDOS.md`.

### 2.2 Fuente de verdad de las anotaciones (decisión del equipo, 2026-08-09)

**La anotación versionada en este repo es la fuente de verdad. CVAT no lo es.**

| ruta | rol |
|---|---|
| `datasets/processed/clip_bench/annotations/<clip>.xml` | **autoritativa** — versionada en git, es la que produjo el GT del banco |
| `datasets-videos/corrected/<clip>.xml` | working copy, **gitignorada**; se puede regenerar |
| CVAT (servidor propio del equipo) | herramienta de anotación; su estado **puede diverger** y no se sincroniza hacia atrás |

**Por qué la distinción importa, con un caso real.** Las correcciones de `v03_c02` se
hicieron **por decisión del equipo, sobre la anotación del repo** (`decided_by:
simonll4`); CVAT nunca se modificó. Cuando el 2026-08-09 llegó un re-export de ese
clip, vino —como corresponde— con el XML **anterior** a las correcciones
(`has_vest: false` ×202, `has_helmet` partido en 190 `false` / 12 `true`). Integrarlo
habría revertido una decisión firmada y devuelto al banco un episodio CR-01 falso
**en silencio**, porque toda la cadena aguas abajo habría quedado consistente consigo
misma. Se detectó al diffear contra el banco antes de tocar nada.

**Esto va a volver a pasar y es lo esperable**, no una anomalía: todo clip con
correcciones firmadas se re-exporta sin ellas, porque la decisión vive en el repo y no
en la herramienta de anotación. Por eso el chequeo de abajo no es opcional.

**El guard, para que no dependa de que alguien se acuerde:**

```bash
python3 datasets/scripts/videogt/apply_attribute_corrections.py \
    --xml datasets/processed/clip_bench/annotations/<clip>.xml \
    --clip-yaml datasets/processed/clip_bench/meta/<clip>.clip.yaml --check
```

No escribe nada; sale **1** si alguna corrección firmada no está aplicada. Correrlo
sobre todo clip que declare `attribute_corrections` **antes de re-derivar** cualquier
GT que venga de un export nuevo. Hoy la declaran doce clips: `v01_c01`, `v03_c02`,
`v04_c02` y `v06_c01`, de obra real, y los ocho del rodaje que corrigió la revisión
dirigida (L2). `apply_identity_corrections.py` tiene el mismo `--check`, para los tres
clips con `identity_corrections`. Los 47 clips versionados pasan los dos.

**Corolario para el flujo de trabajo:** un re-export de CVAT no es una actualización
automática. Es un **candidato** que hay que diffear contra la anotación del banco; si
difiere en un tramo corregido, manda el banco.

## 3. Limitaciones declaradas

Se declaran acá **antes** de reportar resultados, no se descubren después.

### L1 — FAR/hora: de *no reportable* a **medida y desfavorable** (D-90.1 2026-08-04, precisada 2026-08-07)

El denominador de FAR/hora exige negativos de ≥5 min (doc 57 §3.2, gate G1).

Las falsas alarmas y las tasas por hora que se citan en este punto son de la etapa de
desarrollo (agosto de 2026). Las vigentes están en los
[resultados finales](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/results/README.md).
Lo que no cambió es el límite del material: el único clip de más de cinco minutos sin
infracciones dura 6 min 10 s.

> **✎ 2026-08-07 — ESTA LIMITACIÓN CAMBIÓ DE NATURALEZA.** El banco **ya tiene** un
> clip soak (`v06_c01`, 0,1027 h) desde que la corrección de su GT lo volvió negativo
> (§1.1). FAR/hora **es medible**, y lo medido es **29,2 FA/hora en escena y 1.850,8
> por sujeto** sobre obra real en cumplimiento (cifras corregidas el 2026-08-09:
> el agregador mezclaba bases en `far_per_hour` — doc 111 §6). La determinación D-90.1 **se precisa,
> no se deroga**: su argumento —que ningún denominador alcanzable sostiene la cota
> "≤1 FA/hora", que exigiría 3,0 h— sigue en pie. Lo que ya no corresponde es
> declarar la métrica *no reportable*: se reporta el valor medido, con su denominador
> declarado y su intervalo enorme, y se dice que **refuta** la operabilidad en vez de
> quedar en silencio. Todo lo que sigue en esta sección describe el estado anterior y
> se conserva por trazabilidad.

> **⚠️ TRAMPA AL AUDITAR LA GEN. 2 PRESERVADA (anotada 2026-08-09, doc `operacion/113`
> §D3).** Los `metrics.gen2.json` de I1 e I2 conservan los valores **incorrectos**
> (48,705647 y 2.045,637192) acompañados de `far_basis: "solo clips soak (negativos >= 5
> min, doc 57 §3.2 G1)"`. **Ese string describe la fórmula CORREGIDA, no la que produjo
> el número que tiene al lado:** esos valores se computaron con el numerador de *todos*
> los negativos sobre el denominador de *solo* los soak. Quien audite la gen. 2 sin leer
> el doc 111 §6.3 leerá una base falsa. **Los archivos NO se editan** —son el registro de
> lo que la gen. 2 produjo—, por eso la advertencia vive acá y en el `provenance` de cada
> `campaign.yaml`.
>
> **Regla de cita para el informe:** el FAR declarado del estrato B es **3 FP (escena) y
> 190 (sujeto) en 6:09,6 del único clip soak**; la tasa horaria (29,2 / 1.850,8) es una
> **derivada** de esos conteos sobre 0,1027 h — no una medición de una hora de operación. Son de la etapa de desarrollo: en los
> resultados finales, con otro algoritmo de seguimiento, son 3 y 96 (29,2 / 935,1).

**Estado anterior (hasta 2026-08-06):** el banco no tenía ningún negativo de ≥5 min;
los 4 negativos sumaban 0,0358 h y **no entraban al denominador** (el manifest lo
declara explícito en `far_denominator_basis`).

**Determinación (doc 90 D-90.1 del repo `docs`):** no se trata de un pendiente sino de
un límite del material. Con 0 FP y la regla de 3 hacen falta **3,0 h** de video en
cumplimiento anotado para poder afirmar "FAR ≤ 1 FA/hora" (umbral **ilustrativo**: el
proyecto no pre-registró un objetivo de FAR — el punto es que ninguna cota alcanzable
sostiene una afirmación); el banco alcanza **0,10 h** con el clip soak previsto
(6,2 min del lote de internet) y como mucho **0,26 h** si se agregaran todos los
negativos cortos. Una cota de 11–30 falsas alarmas por hora no sostiene ninguna
afirmación operativa.

**Qué se reporta en su lugar:** el **control de negativos** por campaña. Es evidencia
**comparativa pareada** — las mismas escenas, el mismo GT, condiciones idénticas para
todas las combinaciones — y en ese rol discrimina: T1, T2, G1 y B1-eind dan **0 FP de
4 clips**; D1, H1 y B1-`bare_head` dan 2–3. Lo que NO es: una tasa absoluta de falsas
alarmas (2,1 min no cuantifican una tasa — esa pregunta queda declarada acá, como L1).
El clip soak, cuando esté, se reporta como el único con denominador temporal y **como
contexto de la incertidumbre**, nunca como rendimiento.

**Corrección al doc 57:** ese doc estima el material soak en *"≈0 anotación"*. Es falso
en la práctica: un soak de obra en cumplimiento tiene gente en cuadro y certificar que
nadie viola durante minutos exige trackear a todos frame a frame (el `--allow-empty` de
`derive_clip_gt` cubre el caso contrario: clips **sin personas**). Medido: el clip de
6 min lleva más de una jornada. Un modo "negativo atestiguado" (revisión humana con
protocolo, sin cajas) lo abarataría — queda como trabajo futuro.

### L2 — Sin doble anotación al azar: revisión dirigida en su lugar (sin kappa)

`double_annotation_ratio: 0.0` frente al objetivo ≥0,2 del doc 58 §B.3
(≈7 clips re-anotados por una segunda persona).

**Decisión del equipo: no se re-anota una muestra al azar.** Cada clip lo anotó una
sola persona; la anotación se repartió entre los integrantes. Las fichas de los 13 clips
de obra real dicen quién (`annotator`); en las de los 34 del rodaje ese dato falta. Una doble anotación
del 20 % daría una estimación del acuerdo sobre unos siete episodios, demasiado
imprecisa para cambiar ninguna conclusión: aun con acuerdo en los siete, sólo se podría
afirmar que supera el 59 % (intervalo exacto del 95 %). En su lugar (octubre de 2026):

- **revisión dirigida** de los 8 clips del rodaje donde dos registros humanos
  discrepan o la anotación tiene una señal estructural de error, elegidos con
  criterios que no miran al modelo; revisión **asistida por IA** (Claude propuso las
  respuestas leyendo los cuadros; el revisor había contestado 50 por su cuenta y aceptó el
  resto en conjunto; quedaron iguales 314 de 318, que no es un acuerdo entre dos anotadores
  independientes) y sin mostrar alertas ni métricas. Corrigió trayectorias partidas en los cruces de P7,
  bordes de chaleco y un episodio marcado antes de que la cabeza fuera visible.
  Constancia completa: [`revision_dirigida_2026-10/`](revision_dirigida_2026-10/README.md);
- **análisis de sensibilidad a los bordes** (GT-02): cuánto cambia cada conclusión
  si la referencia tuviera los bordes corridos (piloto 134 en el cuaderno interno; el
  resultado final, en
  [`results/gen2/GT-02`](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/tree/main/results/gen2/GT-02)).

**Lo que sigue sin existir:** un coeficiente de acuerdo entre anotadores. Mitigaciones
que sí existen y conviene citar:

- el GT no es de anotación libre: sale de una **pre-anotación automática
  corregida**, lo que acota la deriva subjetiva del trazado de cajas;
- las **marcas del operador** al recortar cada toma (`ficha-eventos-rodaje.md`,
  anteriores a la anotación; no son una medición independiente del video)
  concuerdan con los inicios del GT corregido: 32 de 33 dentro de 0,5 s y 33 de 33
  dentro de 1 s. Antes de la revisión de octubre eran 29 y 30; parte de la suba es por
  construcción, porque varios clips se eligieron justamente por no coincidir. Los finales
  coinciden menos: 22 de 33 dentro de 1 s, con una diferencia máxima de 3,3 s;
- el rodaje es **guionado**: qué condición ocurre en cada toma estaba decidido antes de
  filmar. Del criterio del anotador dependen los bordes y, cuando la persona queda tapada o
  hay un corte breve, si un tramo se cuenta como uno o como dos episodios.

### L3 — Seis clips con huecos `unknown` adjudicados (F-GT1)

En `a_p1_c09`, `a_p1_c10`, `a_p1_c11`, `a_p1_c12` (CR-01) y `a_p2_c04`,
`a_p2_c05` (CR-02) el anotador marcó el atributo `unknown` durante 3,4–5,9 s en
medio de una violación: el actor queda **visible pero ocluido** (en P1 mete la
cabeza detrás de una caja; en P2 la caja que carga le tapa el torso).

Frame a frame ese `unknown` es la anotación correcta. Pero el GT del banco
declara el **estado real**, y dejarlo como `unknown` partía cada episodio en dos:
el motor —que ve una persona detectada de forma continua— sostiene UNA alerta, y
el evaluador contaría el segundo tramo como `missed`, deprimiendo el recall por
un artefacto de observabilidad (misma clase que F-DR9).

Se adjudicó `false` en los 6, con firma y justificación en
`annotation.unknown_adjudications` de cada `clip.yaml` (propagado al GT del
banco, auditable). Aplicado con `apply_adjudications.py`, que **solo convierte
`unknown`** y se niega a pisar un valor explícito del anotador. Efecto: 6 clips
2→1 episodios (41→35), y 5 avisos de censura por dimensionamiento desaparecen.

**Consecuencia** (✎ corregido el 2026-12-25; decía 6): 8 de los 33 episodios del rodaje
(24 %) dependen de un juicio declarado sobre tramos en los que no se veía el casco o el
chaleco, y no solo de la imagen. Son los seis de arriba y los dos cruces de P7 (`a_p7_c02` y
`a_p7_c03`), donde la revisión de octubre completó los cuadros en que otra persona tapaba al
actor. (El «41→35» de
arriba es de agosto de 2026, con el rodaje solo; ver la tabla de §1.)

### L4 — Un solo bloque, material guionado — **PARCIALMENTE LEVANTADA (2026-08-06)**

34 de los 47 clips son Bloque A: **rodaje guionado**, un escenario controlado,
mismos actores y locación. Los otros 13 son de **obra real no
guionada** (estrato B, §1.1), con GT humano, licencia registrada, **2 episodios
evaluables** y **el único clip soak del banco**: la generalización a obra real deja de estar sin medir,
pero se mide con **n = 2 episodios**, así que la limitación se reformula en vez
de desaparecer:

> el banco mide obra real, con un intervalo de confianza que hay que declarar. Las
> campañas del estrato B se reportan **como fila aparte con desglose** (D-90.6),
> nunca fusionadas al agregado del rodaje.

El bench de imágenes `bench_v3` sí cubre 3 fuentes independientes con n grande.

El otro clip de obra real que existía (`cb_b01_p7`) fue **retirado** el 2026-08-03:
licencia/consentimiento sin registrar y GT producido por IA. Motivo completo en
`datasets/processed/clip_bench/_retired/cb_b01_p7/MOTIVO.md`. El estrato B no
hereda ese problema: licencia registrada (§Material de VIDEO de
`license_registry.md`) y GT humano de CVAT.

### L5 — Escenarios desbalanceados

P1 aporta 13 clips y P8 solo 1. Los agregados por condición están dominados por
P1/P2 (18 de los 47 clips y 18 de los 35 episodios). **Reportar por escenario además del agregado**, igual que la
regla de `bench_v3` para estratos — y, desde que hay dos bloques, **también por
bloque**.

## 4. Regenerar

**Comprobar los episodios sin tener los videos.** Alcanza con lo que está en git: las
anotaciones corregidas, la ficha y los datos técnicos de cada clip. No toca el banco; escribe
en `tmp/`, que git ignora.

```bash
mkdir -p tmp/gt; banco=datasets/processed/clip_bench
for x in $banco/annotations/*.xml; do id=$(basename "$x" .xml)
  python3 datasets/scripts/videogt/derive_clip_gt.py --xml "$x" \
      --clip-yaml $banco/meta/$id.clip.yaml --info $banco/meta/$id.info.json \
      --out tmp/gt/$id.json > /dev/null
done
diff -r tmp/gt $banco/gt && echo "los 47 iguales"
```

**Rehacer el banco desde los exports de CVAT.** Hacen falta los videos y los exports, que no
están en git. El rodaje:

```bash
cd e-ovrt_datasets
# (1) dividir el export de proyecto de CVAT — solo rodaje
python3 datasets/scripts/videogt/split_cvat_project.py \
    --xml <export-de-cvat>/annotations.xml \
    --out-dir datasets-videos/corrected --match '^a_p[0-9]+_c[0-9]+$'
# (2) aplicar las decisiones firmadas en cada clip.yaml, en este orden
#     + (3) derivar + (4) promover
for y in datasets-videos/a_p*.clip.yaml; do id=$(basename "$y" .clip.yaml)
  for paso in apply_adjudications apply_identity_corrections apply_attribute_corrections; do
    python3 datasets/scripts/videogt/$paso.py \
        --xml datasets-videos/corrected/$id.xml --clip-yaml "$y"
  done
  python3 datasets/scripts/videogt/derive_clip_gt.py --xml datasets-videos/corrected/$id.xml \
      --clip-yaml "$y" --info datasets-videos/clips/$id.info.json \
      --out datasets-videos/gt/$id.json
  python3 datasets/scripts/bench/promote_clip.py --clip-id $id
done
# (5) validar y congelar
python3 datasets/scripts/bench/validate_clip_gt.py --gt-dir datasets-videos/gt
python3 datasets/scripts/bench/build_clip_bench.py
```

Estrato B (exports a nivel **TASK**: NO pasa por `split_cvat_project.py`), con el paso
extra de corrección de valores explícitos:

```bash
cd e-ovrt_datasets
id=v03_c02
cp <export-de-cvat>/annotations.xml datasets-videos/corrected/$id.xml
python3 datasets/scripts/videogt/apply_attribute_corrections.py \
    --xml datasets-videos/corrected/$id.xml --clip-yaml datasets-videos/$id.clip.yaml
python3 datasets/scripts/videogt/derive_clip_gt.py --xml datasets-videos/corrected/$id.xml \
    --clip-yaml datasets-videos/$id.clip.yaml --info datasets-videos/clips/$id.info.json \
    --out datasets-videos/gt/$id.json
python3 datasets/scripts/bench/validate_clip_gt.py --gt-dir datasets-videos/gt
python3 datasets/scripts/bench/promote_clip.py --clip-id $id --lab-dir datasets-videos
python3 datasets/scripts/bench/build_clip_bench.py
cd datasets/processed/clip_bench && sha256sum -c clip_bench.sha256
```

Determinista: mismo export + mismos `clip.yaml` → mismo `manifest.yaml` y mismo
`clip_bench.sha256`. El
`apply_attribute_corrections` es idempotente y **falla cerrado** si el export cambió por
debajo de una corrección firmada, así que la cadena se puede re-correr entera sin miedo.
Los tres pasos de (2) son obligatorios: sin las correcciones de identidad y de atributos,
`a_p1_c05` y `a_p7_c03` vuelven a salir partidos en dos episodios.
