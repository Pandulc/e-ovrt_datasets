# Laboratorio de anotación de video

Acá se anota cada video: se parte de una grabación y se llega a la lista de tramos en que alguien está sin casco (CR-01) o
sin chaleco (CR-02). Esos tramos se llaman *episodios*. Cuando un clip está listo se copia al
[banco de video](../datasets/registry/clip_bench.md), que vive en `datasets/processed/clip_bench/`.

| Si querés… | Andá a |
|---|---|
| saber qué clips tiene el banco, cuántos episodios y con qué límites | [`clip_bench.md`](../datasets/registry/clip_bench.md) |
| corregir un clip en CVAT, paso a paso | [`GUIA-CVAT.md`](GUIA-CVAT.md) |
| saber cómo se anotó el banco y cuánto trabajo fue | [`docs/como-se-anoto.md`](docs/como-se-anoto.md) |
| saber con qué criterio se anota | [`docs/etiquetado-cvat.md`](docs/etiquetado-cvat.md) |
| leer el diseño original del laboratorio, de julio de 2026 (archivo) | [`video-gt-lab-design`](../docs/_archive/superpowers/specs/2026-07-11-video-gt-lab-design.md) |

## Qué hay en la carpeta

En git están las fichas y las guías. Los videos no, porque muestran personas y son archivos grandes; tampoco los pasos
intermedios. La anotación final de cada clip está en el banco, y esa sí se versiona.

| Carpeta o archivo | Qué tiene | En git |
|---|---|---|
| `<clip_id>.clip.yaml` | la ficha de cada clip, suelta en esta carpeta | sí |
| `docs/` | los criterios de anotación y los documentos del rodaje | sí |
| `raw/` | los videos como se grabaron, en cualquier formato | no |
| `clips/` | los videos preparados y sus datos técnicos, `<clip_id>.info.json` | no |
| `preann/` | la primera anotación, automática, y un video para mirarla | no |
| `corrected/` | la anotación corregida por una persona en CVAT | no |
| `gt/` | los episodios calculados, en formato `clip_gt.v2` | no |
| `review/` | los cuadros que se extraen para volver a mirar un clip | no |

### Por qué las fichas están sueltas

Dos programas las buscan exactamente en esta carpeta. Moverlas a una subcarpeta rompe los dos:

| Quién | Cómo las busca |
|---|---|
| `datasets/scripts/bench/promote_clip.py` | `<clip_id>.clip.yaml`; sin la ficha no copia el clip al banco |
| La consola web de [e-ovrt-vdp-experimental-setup](https://github.com/simonll4/e-ovrt-vdp-experimental-setup) | todas las `*.clip.yaml`, sin entrar en subcarpetas; y escribe acá las nuevas |

### Qué dice la ficha

```yaml
clip_id: v01_c01      # nombre del clip
block: B              # A = rodaje propio, con guion | B = obra real
scenario: P5          # qué pasa en el clip: la tabla está en clip_bench.md, punto 1
source_id: v01_c01    # con este nombre se cruzan alertas y episodios (ver abajo)
level: scene          # scene | subject: episodios de toda la escena o de cada persona
master: raw/1.1.mp4   # de qué video salió; lo usa la consola
```

`derive_clip_gt.py` exige solo `clip_id`, `block` y `scenario`. Lo demás tiene un valor por defecto, y las claves que no
conoce (`master`, `episode_draft`) las ignora. Sin ficha no corre.

**El campo que más pesa es `source_id`.** Una alerta solo se compara con un episodio si los dos tienen el mismo `source_id`.
Si no coinciden, todas las alertas cuentan como falsas y todos los episodios como perdidos, aunque la plataforma haya
funcionado bien. Por eso la corrida que mide el clip tiene que usar este mismo valor (`ingest.config.source_id`).

Los otros campos sirven para leer los resultados: `block` separa la obra real del rodaje, `scenario` permite ver en qué
situación falla, y `level` dice si los episodios se agrupan por escena o por persona. Todo se copia al archivo de episodios.

### Los clips de obra real

Los clips `v01_c01` a `v10_c01` son tramos de videos de un canal público de YouTube, que se citan y
[no se redistribuyen](../datasets/registry/license_registry.md). En el laboratorio se usan enteros: el tiempo en que todos
cumplen también mide, porque ahí toda alerta es falsa. Por eso las fichas de los que están en el banco dicen `NO regenerar
desde la consola`: la herramienta de recorte es para el rodaje propio.

Trece están en el banco, todos corregidos por una persona:

- dos tienen un episodio sin casco: `v01_c02` y `v04_c01`;
- once son negativos, sin ningún episodio. `v06_c01`, de más de seis minutos, es el único que sirve para calcular falsas
  alarmas por hora;
- tres son nocturnos: `v04_c01`, `v04_c02` y `v04_c03`.

El que falta, `v08_c01`, quedó afuera por decisión; la causa está en su ficha (`excluded_reason`). Las fichas
`video02_clip07`, `video15_clip01`, `video16_clip10` y `video16_clip14` son de un piloto de julio de 2026 y tampoco están en
el banco: [por qué](../datasets/processed/clip_bench/_retired/piloto_2026-07-18/MOTIVO.md).

**La anotación que vale es la del banco, no la de CVAT.** Después de anotar se corrigieron algunos clips, con firma y motivo
en su ficha, y esas correcciones no vuelven a CVAT. Un clip corregido que se exporta de nuevo llega sin ellas. Para
comprobarlo, `apply_attribute_corrections.py --check` y `apply_identity_corrections.py --check`
([punto 2.2 de la ficha del banco](../datasets/registry/clip_bench.md)).

## Las etapas

Los comandos se corren desde la raíz del repositorio, salvo la etapa 1.

### Etapa 0: preparar el clip

```bash
datasets/scripts/videogt/prepare_clip.sh <video> <clip_id> [--ss T] [--to T] [--fps N] [--scale WxH]
```

Recorta el video, lo deja con una cantidad fija de cuadros por segundo (30 si no se indica otra), le saca el audio y calcula
su huella (sha256). Necesita `ffmpeg`. El nombre del clip solo admite letras, números, `_` y `-`. Escribe
`clips/<clip_id>.mp4` y `clips/<clip_id>.info.json`.

**`--to` es cuánto dura el recorte, no en qué segundo termina.** Para quedarse con lo que va del segundo 10 al 15 se escribe
`--ss 10 --to 5`. Con `--ss 10 --to 15` sale un clip de 15 segundos, sin ningún aviso.

Nunca se anota sobre el video original: los de celular tienen cuadros por segundo variables, y con eso no se puede pasar de
número de cuadro a tiempo.

### Etapa 1: primera anotación, automática

La hace el [plano de medios](https://github.com/simonll4/e-ovrt-vdp-media-plane), en una máquina con GPU:

```bash
cd ../e-ovrt_media-plane
python -m eovrt_media.tools.preannotate_video <clip_id>.mp4 \
  --out <clip_id>.xml [--preview] [--sample-fps 10] [--device cuda]
```

Detecta a las personas con Grounding DINO base, les pone una trayectoria con ByteTrack y propone si llevan casco y chaleco.
Escribe un archivo que CVAT puede importar («CVAT for video 1.1»).

### Etapa 2: corrección en CVAT

1. Crear la tarea con `clips/<clip_id>.mp4` y las etiquetas de `datasets/scripts/videogt/cvat_labels.json`: una etiqueta,
   `person`, con dos atributos, `has_helmet` y `has_vest`, que valen `unknown`, `true` o `false`. El valor inicial es
   `unknown`: lo que nadie tocó nunca se convierte en una infracción.
2. Importar la anotación de la etapa 1 (**Upload annotations**, «CVAT for video 1.1»).
3. Corregir cajas y trayectorias, y pasar cada atributo a `true` o `false` según lo que se ve, con los
   [criterios de anotación](docs/etiquetado-cvat.md).
4. Exportar la tarea en el mismo formato y guardarla en `corrected/<clip_id>.xml`.

Si se exporta el **proyecto** entero en lugar de una tarea, hay que separarlo antes con
`datasets/scripts/videogt/split_cvat_project.py`: en ese archivo los cuadros se numeran de corrido, y sin separarlo todos los
clips salen sin episodios y sin ningún aviso.

### Etapa 3: calcular los episodios

Si la ficha tiene decisiones firmadas, primero se aplican, en este orden: `apply_adjudications.py`,
`apply_identity_corrections.py` y `apply_attribute_corrections.py`, los tres en `datasets/scripts/videogt/`. Después:

```bash
python3 datasets/scripts/videogt/derive_clip_gt.py \
  --xml datasets-videos/corrected/<clip_id>.xml \
  --clip-yaml datasets-videos/<clip_id>.clip.yaml \
  --info datasets-videos/clips/<clip_id>.info.json \
  --out datasets-videos/gt/<clip_id>.json \
  [--pattern-set "CR-01=4000,CR-02=7000"] [--allow-empty]
```

Una falta es un episodio si dura al menos 4 s sin casco o 7 s sin chaleco. Son los mismos tiempos de la regla que usa la
plataforma, `cr01_cr02_v2`; si una corrida usa otra regla, hay que pasar sus tiempos en `--pattern-set`, y quedan guardados
en el archivo. Las faltas más cortas también se guardan, como `sub_threshold_events`: ahí la plataforma no tiene que avisar.

El script muestra los episodios en pantalla para compararlos con el video. Es la última revisión humana.

Un archivo sin personas hace fallar el cálculo, en lugar de dar un clip negativo sin avisar. `--allow-empty` lo permite, solo
para un clip en el que de verdad no aparece nadie.

### Etapa 4: validar

```bash
python3 datasets/scripts/bench/validate_clip_gt.py --gt-dir datasets-videos/gt
```

Comprueba el formato, que los episodios entren en la duración del clip, que no se superpongan dos de la misma falta y que un
clip negativo no tenga ninguno.

`datasets/scripts/videogt/compare_annotations.py` compara dos anotaciones independientes del mismo clip y calcula cuánto
coinciden. No se usó sobre el banco: en su lugar se hizo una revisión dirigida (punto L2 de la
[ficha del banco](../datasets/registry/clip_bench.md)).

### Etapa 5: pasar al banco

```bash
python3 datasets/scripts/bench/promote_clip.py --clip-id <clip_id>
python3 datasets/scripts/bench/build_clip_bench.py
```

`promote_clip.py` comprueba la huella del video antes de copiar nada. Copia el video, sus datos técnicos, la ficha y la
primera anotación, que son obligatorios, y la anotación corregida y los episodios si ya están. Con eso decide el estado del
clip: `preannotated`, `corrected` o `gt_ready`. Repetirlo no duplica la fila en `manifest.yaml`: la actualiza.
`build_clip_bench.py` rehace el resumen y las huellas del banco.

```text
datasets/raw/clip_bench/clips/<clip_id>.mp4     # el video: no está en git
datasets/processed/clip_bench/                  # todo lo demás: sí está en git
├── manifest.yaml                # la lista de clips, con la huella de cada video
├── clip_bench_manifest.json     # el resumen del banco: clips, episodios y duraciones
├── clip_bench.sha256            # las huellas de la lista, las fichas, las anotaciones y los episodios
├── meta/                        # la ficha y los datos técnicos de cada clip
├── preann/                      # la primera anotación
├── annotations/                 # la anotación corregida: la que vale
└── gt/                          # los episodios
```

Para comprobar el banco completo:

```bash
python3 datasets/scripts/bench/validate_clip_gt.py \
  --manifest datasets/processed/clip_bench/manifest.yaml \
  --base-dir datasets/processed/clip_bench
```

Sin los videos también corre: avisa cuáles faltan y que no pudo comprobar su huella.
