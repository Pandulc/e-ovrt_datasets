# Cómo se anotó el banco de video

Para saber si la plataforma avisa cuando corresponde hace falta una respuesta correcta contra la cual compararla: en qué
segundo empieza y en cuál termina cada falta de casco o de chaleco. Esa respuesta es la **referencia**, y no venía hecha.
Hubo que armarla mirando los 47 videos, persona por persona. Esta página cuenta qué se hizo, cuánto trabajo fue y qué límites tiene.

| Si querés… | Andá a |
|---|---|
| los criterios con los que se decidió cada caso | [`etiquetado-cvat.md`](etiquetado-cvat.md) |
| el paso a paso en CVAT, el programa de anotación | [`GUIA-CVAT.md`](../GUIA-CVAT.md) |
| los comandos de cada etapa | [`README.md`](../README.md) del laboratorio |
| la ficha del banco: clips, procedencia y límites | [`clip_bench.md`](../../datasets/registry/clip_bench.md) |

## El trabajo, en números

| | Rodaje | Obra real | Total |
|---|---:|---:|---:|
| Clips | 34 | 13 | 47 |
| Duración | 17 min 53 s | 15 min 4 s | 32 min 57 s |
| Cuadros | 32.182 | 27.123 | 59.305 |
| Trayectorias de persona | 52 | 222 | 274 |
| Tiempo-persona | 20 min 47 s | 90 min 37 s | 111 min 25 s |
| Cajas de persona | 37.423 | 163.120 | 200.543 |
| Cajas en un fotograma clave | 9.284 | 14.935 | 24.219 |
| Episodios de infracción | 33 | 2 | 35 |
| Faltas más cortas que el mínimo | 21 | 90 | 111 |

- Una **trayectoria** es una persona seguida a lo largo del video. Si sale del cuadro y vuelve puede tener más de una: son
  274 trayectorias, no 274 personas distintas.
- El **tiempo-persona** suma cuánto se siguió a cada una: diez personas durante un minuto son diez minutos.
- Las **faltas más cortas que el mínimo** no son 111 infracciones a la vista: la mitad dura 0,13 segundos o menos, y 36 son un
  solo cuadro. Solo 13 llegan a un segundo. Si la plataforma alerta durante una, se cuenta aparte: no es acierto ni falsa alarma.
- De las 274 trayectorias, 20 tienen un solo cuadro y 8 ninguno. De las de un cuadro, 18 son iguales a una caja del borrador:
  restos que quedaron sin borrar. No forman ningún episodio.
- Las cajas no se dibujaron una por una. Se fijan en algunos cuadros, los **fotogramas clave**, y CVAT completa los del
  medio. Son claves el 12 % de las cajas, y no todas las puso una persona: muchas son cajas del borrador que
  quedaron como estaban.

**La obra real llevó la mayor parte.** Es menos de la mitad del video y más de cuatro quintos de las cajas, porque hay muchas
personas a la vez, chicas y que se tapan entre sí. Un solo clip, `v06_c01`, de seis minutos, tiene 127 trayectorias y la mitad
de las cajas del banco: llevó más de una jornada. Y no tiene ninguna infracción que alcance el mínimo. Para afirmar eso hay que
seguir a todos durante todo el video, no alcanza con mirarlo una vez.

**Cuántas horas fueron.** Del orden de 50 horas de trabajo entre todos. Es una estimación hecha después, a partir de las fechas
que guarda CVAT, y no un registro de tiempos. CVAT exporta cuándo se grabó cada clip por última vez, no cuánto se trabajó en él.
Los intervalos entre una grabación y la siguiente, sin contar las noches, suman 57 horas: ese número incluye las pausas y deja
afuera las pasadas anteriores sobre un mismo clip. No sale del script de abajo: solo 13 de los 47 archivos publicados conservan
esas fechas.

## Qué se hizo, paso a paso

1. **Preparar el video.** Se recorta, se lleva a 30 cuadros por segundo fijos y se guarda su huella. Sin eso no se puede pasar
   de número de cuadro a tiempo. La cámara IP grabó a 15: en sus 8 clips, cada cuadro queda dos veces.
2. **Un borrador automático.** Un detector, Grounding DINO base, propuso las cajas y si había casco y chaleco; ByteTrack las
   unió en trayectorias. No se usó el modelo del perfil operativo, para no medirlo contra sus propias cajas. Es de la misma
   familia y también se evalúa, como contraste: el sesgo se reduce, no se elimina.
3. **La corrección, en CVAT.** Una persona revisó cada clip contra el video:
   - **quién es quién:** unir los pedazos de una misma persona y separar a las que quedaron mezcladas. Es lo que más pesa,
     porque la duración de una falta se cuenta por persona;
   - **casco y chaleco**, tramo por tramo: puesto, no puesto o no se puede ver;
   - **personas que faltaban** y cajas que no eran una persona;
   - las cajas, lo justo para reconocer a cada persona, sin ajustarlas al píxel.
4. **Calcular los episodios.** Un script busca los tramos sin casco o sin chaleco. Los de al menos 4 segundos sin casco, o 7
   sin chaleco, son episodios. Los más cortos se guardan aparte: ahí la plataforma no tiene que avisar. Con la misma
   anotación da siempre el mismo resultado.
5. **Revisar y congelar.** Se validan el formato y los tiempos, y la huella de cada archivo queda en `clip_bench.sha256`.

## Cuánto cambió del borrador

| | Rodaje | Obra real | Total |
|---|---:|---:|---:|
| Trayectorias | 336 → 52 | 598 → 222 | 934 → 274 |
| Cajas del borrador que se sacaron | 493 de 8.846 (6 %) | 1.292 de 12.485 (10 %) | 1.785 de 21.331 (8 %) |
| Cajas que el borrador no tenía | 4.151 | 26.068 | 30.219 |
| Misma persona, con otro casco o chaleco | 670 de 8.353 (8 %) | 4.019 de 11.193 (36 %) | 4.689 de 19.546 (24 %) |
| Episodios que salen | 48 → 33 | 55 → 2 | 103 → 35 |

Con el borrador sin corregir, la obra real tendría 55 episodios en vez de 2: casi todas las faltas que proponía el modelo no
lo eran o no se podían ver. Tres aclaraciones para leer la tabla:

- El borrador solo tiene cajas en uno de cada tres cuadros (uno de cada seis en dos clips). Las tres filas de cajas comparan
  esos cuadros; por eso no suman las 200.543.
- La referencia incluye las correcciones posteriores, que se cuentan abajo. No todo el cambio es de la primera pasada.
- En 5 de los 13 clips de obra real (`v01_c02`, `v02_c01`, `v04_c03`, `v07_c01` y `v09_c01`) la referencia no conserva
  ninguna caja idéntica al borrador guardado. No consta que se haya partido de ese archivo.

## Las decisiones difíciles

- **Cuando no se puede ver.** Si no se distingue si alguien lleva el casco o el chaleco, se marca «no se puede ver», no una
  falta. Pasa en 31.170 cajas, casi todas de obra real.
- **Cuando la persona queda tapada en medio de una falta.** En 8 clips del rodaje se decidió, con firma y motivo, que la falta
  seguía: 6 en agosto y 2 en la revisión de octubre
  ([punto L3](../../datasets/registry/clip_bench.md#l3--seis-clips-con-huecos-unknown-adjudicados-f-gt1)).
- **Cuando la anotación estaba mal.** Corregir un valor que ya había puesto una persona exige firma, motivo y comprobar el
  valor anterior. Se hizo en 4 clips de obra real, en agosto, y en 8 del rodaje, en octubre. Cada caso está en la ficha del
  clip, `<clip_id>.clip.yaml`.

Un error que no avisa: si se exporta de CVAT el proyecto entero, los cuadros se numeran de corrido y todos los clips salen sin
infracciones. Se detectó antes de usarlo, y `split_cvat_project.py` los separa y comprueba cada caja.

## Cuándo

| Fecha (2026) | Qué se hizo |
|---|---|
| 11 de julio | Las herramientas y un primer clip de prueba, que después se retiró |
| 17 de julio | Los criterios de anotación, por escrito |
| 18 de julio | Piloto: 4 clips de obra real de 12 segundos. Mostró que ese largo no alcanza para medir alertas. No están en el banco, pero se usan para medir el estado por persona |
| 20 de julio al 9 de agosto | Los 13 clips de obra real |
| 28 de julio al 3 de agosto | Los 34 clips del rodaje, filmado el 25 de julio |
| 9 de agosto | Revisión a ciegas de las infracciones de obra real: tres eran errores de anotación |
| 26 de octubre | Revisión dirigida de 8 clips del rodaje, antes de la campaña final. La asistió una IA y la validó una persona ([constancia](../../datasets/registry/revision_dirigida_2026-10/README.md)) |

Las fechas salen del historial de git y de los datos que CVAT guarda en cada archivo. Son de principio a fin; no quiere decir
que se haya trabajado todos esos días.

## Lo que esta referencia no tiene

- **Una segunda anotación independiente.** Cada clip lo anotó una sola persona, y los clips se repartieron entre los
  integrantes del equipo. No hay un coeficiente de acuerdo. Qué se hizo en su lugar está en el
  [punto L2](../../datasets/registry/clip_bench.md#l2--sin-doble-anotación-al-azar-revisión-dirigida-en-su-lugar-sin-kappa).
- **La garantía de que estén todas las personas.** Se buscaron las que faltaban, pero la prioridad fueron la identidad y los
  tiempos. Por eso no se usa para medir la calidad del seguimiento.
- **Cajas ajustadas.** Alcanzan para reconocer a cada persona, no para medir la precisión de una caja.

## Volver a sacar las cifras

El borrador y la referencia están en git, así que cualquiera puede compararlos sin los videos:

```bash
python3 datasets/scripts/videogt/medir_anotacion.py            # las dos tablas
python3 datasets/scripts/videogt/medir_anotacion.py --por-clip # además, un renglón por clip
```
