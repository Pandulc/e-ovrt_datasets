# e-ovrt_datasets

**Los datos con los que se mide la plataforma: un banco de imágenes y un banco de video, anotados, y los scripts que los
arman.**

> Es una parte de **[E-OVRT-VDP](https://github.com/simonll4/e-ovrt-vdp)**, una plataforma experimental que mira video de
> obra y avisa cuando una persona está sin casco o sin chaleco de alta visibilidad.
>
> [Qué es el proyecto](https://github.com/simonll4/e-ovrt-vdp) ·
> [Resultados finales](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/results/README.md) ·
> [Levantar la plataforma completa](https://github.com/simonll4/e-ovrt-vdp-experimental-setup/blob/main/infra/platform/README.md) ·
> [El informe](https://github.com/simonll4/e-ovrt-vdp/blob/main/informe/README.md)

Recibe conjuntos públicos de imágenes y videos propios y de obra real, los lleva a un mismo vocabulario y arma los dos
bancos de evaluación: `bench_v3`, de imágenes, y `clip_bench`, de video. Entrega la *referencia*: qué hay en cada imagen, y
en qué tramo de cada video una persona está sin casco (CR-01) o sin chaleco (CR-02). No detecta ni calcula resultados: de
eso se ocupan los otros repositorios.

## Dónde encaja

| Repositorio | Qué hace | Puerto |
|---|---|---|
| [e-ovrt-vdp](https://github.com/simonll4/e-ovrt-vdp) | La portada: qué es el proyecto, cómo funciona y qué resultados dio | — |
| [e-ovrt-vdp-media-plane](https://github.com/simonll4/e-ovrt-vdp-media-plane) | Plano de medios: recibe video o imágenes y detecta personas, cascos y chalecos | `:8080` |
| [e-ovrt_control-plane](https://github.com/Pandulc/e-ovrt_control-plane) | Plano de control: aplica las reglas y confirma la alerta cuando la falta se sostiene | `:8081` |
| [e-ovrt-vdp-alert-distribution](https://github.com/simonll4/e-ovrt-vdp-alert-distribution) | Distribución: entrega cada alerta confirmada por MQTT | `:8082` |
| [e-ovrt-vdp-experimental-setup](https://github.com/simonll4/e-ovrt-vdp-experimental-setup) | Experimentos, resultados, consola web y despliegue de la plataforma completa | `:8090` |
| **[e-ovrt_datasets](https://github.com/Pandulc/e-ovrt_datasets)** | **Datos: bancos de evaluación, anotaciones de referencia y los scripts que los arman** ← este repositorio | — |

## Probarlo

Con Python 3.11 o posterior, en Linux o WSL. No hay que descargar imágenes ni videos: alcanza con lo que está en git. Si tu equipo
tiene una versión anterior, [`uv`](https://docs.astral.sh/uv/) consigue la que hace falta: en lugar de `python3 -m venv .venv`,
`uv venv --python 3.11 --seed .venv`.

```bash
git clone https://github.com/Pandulc/e-ovrt_datasets.git && cd e-ovrt_datasets
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest

# 1. Comprobar que las anotaciones y los episodios del banco de video son los mismos con los que se midió
(cd datasets/processed/clip_bench && sha256sum -c --quiet clip_bench.sha256) && echo "sin cambios"

# 2. Volver a calcular los episodios de un clip a partir de su anotación
python3 datasets/scripts/videogt/derive_clip_gt.py \
    --xml datasets/processed/clip_bench/annotations/a_p1_c04.xml \
    --clip-yaml datasets/processed/clip_bench/meta/a_p1_c04.clip.yaml \
    --info datasets/processed/clip_bench/meta/a_p1_c04.info.json \
    --out /tmp/a_p1_c04.json
diff /tmp/a_p1_c04.json datasets/processed/clip_bench/gt/a_p1_c04.json && echo "igual al del banco"

# 3. Correr las pruebas
python3 -m pytest datasets/tests/ -q
```

El paso 2 muestra un *episodio*: una persona sin casco desde el segundo 3 hasta el 27 del clip. El paso 3 termina sin
fallas. Las pruebas que necesitan las anotaciones originales de una fuente se saltean, y pytest las cuenta como `skipped`.

**Lo que pide algo más:** bajar las imágenes (`curl`, `unzip` y una clave gratuita de Roboflow), preparar un video nuevo
(`ffmpeg`), hacer su primera anotación automática (una GPU y el
[plano de medios](https://github.com/simonll4/e-ovrt-vdp-media-plane)) y corregirla a mano (CVAT, una herramienta de anotación
de video).

## Qué hay en cada carpeta

| Carpeta | Qué tiene | Estado |
|---|---|---|
| `datasets/` | Lo principal: las imágenes, los dos bancos armados, los scripts y la documentación | vigente |
| `datasets-videos/` | El laboratorio donde se anota cada video: una ficha por clip y las guías para anotar. El clip aprobado pasa al banco, dentro de `datasets/` | vigente |
| `docs/` | Un plan de agosto de 2026 para el ajuste fino de los detectores y el diseño inicial del laboratorio de video | archivo |
| `legacy/` | La primera versión de los datos, con otro vocabulario de clases | archivo |

Y dentro de `datasets/`:

| Carpeta | Qué tiene | Estado |
|---|---|---|
| `datasets/registry/` | Las fichas de los dos bancos, las licencias, el registro de descargas y las huellas de cada imagen | vigente |
| `datasets/processed/` | Los bancos armados, en git, y los conjuntos convertidos, que se generan al correr | vigente |
| `datasets/raw/` | Las imágenes de cada fuente y los videos de los clips; en git, solo las anotaciones y los textos que vienen con algunas fuentes | se genera al correr |
| `datasets/scripts/` | Descargar, validar, convertir, armar los bancos, anotar video y evaluar | vigente |
| `datasets/tests/` | Las pruebas | vigente |
| `datasets/documentation/` | El índice de la documentación y las guías | vigente |
| `datasets/splits/` | La constancia de un reparto de imágenes que ya no se usa | archivo |

## Cómo funciona

**Los dos bancos.** Responden preguntas distintas y están congelados: cada uno tiene un archivo de huellas (sha256) para
comprobar que es el mismo con el que se midió.

| Banco | Qué pregunta responde | Qué tiene | Ficha |
|---|---|---|---|
| `bench_v3`, imágenes | ¿Qué ve el detector en una foto? | 6.477 imágenes de tres fuentes, con cajas de persona, casco, chaleco y cabeza descubierta (`person`, `helmet`, `vest`, `bare_head`); no todas las fuentes anotan las cuatro | [`bench_v3.md`](datasets/registry/bench_v3.md) |
| `clip_bench`, video | ¿La plataforma avisa cuando corresponde? | 47 clips, 34 de un rodaje propio con guion y 13 de obra real, con 35 episodios de falta de casco o de chaleco | [`clip_bench.md`](datasets/registry/clip_bench.md) |

**Quién hizo la referencia de los videos.** Un modelo propuso las cajas y una persona corrigió cada clip en CVAT, un programa de
anotación. Son 274 trayectorias de persona y unas 200.000 cajas; del borrador del modelo salían 103 episodios y en la referencia
quedaron 35. Los clips se repartieron entre los integrantes del equipo y no hubo una segunda anotación independiente. El trabajo
completo, con sus límites, está en [cómo se anotó el banco de video](datasets-videos/docs/como-se-anoto.md).

Las métricas de imágenes se dan por fuente y en conjunto, nunca solo en conjunto. El archivo
`construction_site_safety_bench.json`, de 196 imágenes, es el primer banco: se conserva como historia y no se usa para medir.

**Qué no está en git, y por qué.** Ni las imágenes ni los videos. Sí están sus anotaciones y la huella de cada archivo, para
comprobar que el que se consigue es el mismo.

| Qué falta | Por qué | Cómo se consigue |
|---|---|---|
| Las imágenes de Construction Site Safety y SHEL5K | Su licencia, CC BY 4.0, deja copiarlas con atribución; se prefiere bajarlas de su origen | Con los scripts de [`datasets/scripts/download/`](datasets/scripts/download/README.md) |
| Las de CHV y MOCS | **No se redistribuyen**: CHV no tiene una licencia formal, y la de MOCS es la que declara quien subió la copia, sin verificar en el original | Con los mismos scripts |
| Los 34 clips propios | Son archivos grandes en los que se ven personas | En la carpeta de evidencia, con acceso autorizado: [material de video](https://github.com/simonll4/e-ovrt-vdp/blob/main/evidencia/material-de-video.md) |
| Los 13 clips de obra real | Son de un canal de YouTube, con su licencia estándar: se citan y no se redistribuyen | En su fuente, enlazada en la misma página |

### Cómo se rearma `bench_v3`

Para medir alcanza con el paso 1. El 2 comprueba que cada parte sale idéntica de su fuente. De dónde sale cada una está en
[la ficha](datasets/registry/bench_v3.md#cómo-se-arma).

```bash
# 1. Bajar las tres fuentes y comprobar cada imagen
datasets/scripts/download/download_chv.sh
datasets/scripts/download/download_shel5k.sh
ROBOFLOW_API_KEY=<clave> datasets/scripts/download/download_construction_site_safety.sh
sha256sum -c --quiet datasets/registry/bench_v3_imagenes.sha256

# 2. Convertir al vocabulario común y volver a armarlo
python3 datasets/scripts/convert/convert_datasets.py \
    --datasets construction_site_safety chv shel5k --views canonical_v2
python3 datasets/scripts/curate/check_primer_banco.py      # «igual»: de ese banco sale la parte de obra
python3 datasets/scripts/curate/build_bench_obra.py
python3 datasets/scripts/curate/build_bench_strata.py --verify
python3 datasets/scripts/curate/build_bench_v3.py
git status --short datasets/processed/coco/bench/     # no muestra nada: quedó igual
```

### Cómo se rearma `clip_bench`

Se rearma desde sus anotaciones, sin los videos: está en el punto 4 de [su ficha](datasets/registry/clip_bench.md).

### Quién lo usa

El plano de medios lee las imágenes y los videos, y el repositorio de experimentos usa la referencia para
evaluar detecciones y alertas. Los dos los buscan en `../e-ovrt_datasets/`: los repositorios tienen que estar uno al lado del
otro, en la misma carpeta.

## Documentación

| Si querés… | Andá a |
|---|---|
| saber qué tiene cada banco y qué límites tiene | [`bench_v3.md`](datasets/registry/bench_v3.md) y [`clip_bench.md`](datasets/registry/clip_bench.md) |
| saber cómo se anotaron los videos | [`datasets-videos/`](datasets-videos/README.md) |
| ver todos los documentos: los vigentes, las decisiones y el archivo | [`datasets/documentation/`](datasets/documentation/README.md) |

## Licencia

El código, la documentación y los metadatos de este repositorio se distribuyen bajo licencia
MIT (ver [`LICENSE`](LICENSE)).

**La licencia MIT no alcanza a los conjuntos de datos de terceros.** Cada fuente conserva la
suya, y las imágenes crudas no se versionan acá: se descargan de su origen con los scripts de
`datasets/scripts/download/`. La procedencia, la licencia y las condiciones de uso de cada
fuente están en [`datasets/registry/license_registry.md`](datasets/registry/license_registry.md).
Antes de redistribuir cualquier derivado, verificar los términos de la fuente que lo originó.
