# Documentación

Un *banco* es el material con que se mide la plataforma: imágenes o videos, más la referencia de lo que hay en cada uno. Lo
primero que conviene leer son las fichas de los dos bancos:

| Si querés… | Andá a |
|---|---|
| conocer el banco de imágenes | [`bench_v3.md`](../registry/bench_v3.md) |
| conocer el banco de video | [`clip_bench.md`](../registry/clip_bench.md) |

Los demás documentos están abajo, en tres listas: los que describen cómo funciona hoy, los que explican una decisión y los
que quedaron como archivo.

## Cómo funciona hoy

**En general**

| Documento | Qué dice |
|---|---|
| [`estructura-repositorio.md`](estructura-repositorio.md) | Qué hay en cada carpeta, qué hace cada script y qué recorrido hacen los datos, de la descarga al banco |
| [`license_registry.md`](../registry/license_registry.md) | Con qué licencia se usan las imágenes, los videos y los pesos de los modelos |
| [`tests/README.md`](../tests/README.md) | Cómo se corren las pruebas |

**Imágenes**

| Documento | Qué dice |
|---|---|
| [`bench_v3.md`](../registry/bench_v3.md) | El banco: qué aporta cada fuente, qué límites tiene y cómo se comprueba que no cambió |
| [`datasets_reference.md`](datasets_reference.md) | Cada fuente: versión, licencia, clases originales y a qué clase común va cada una |
| [`scripts/download/README.md`](../scripts/download/README.md) | Cómo se baja cada fuente y cómo se comprueba la descarga |
| [`scripts/validate/README.md`](../scripts/validate/README.md) | Cómo se revisa una descarga antes de convertirla |
| [`guia_conversiones.md`](guia_conversiones.md) | Cómo se convierte cada fuente al vocabulario común, en qué formatos y dónde queda |
| [`conversion_report.md`](../registry/conversion_report.md) | Cuántas imágenes y cajas dio cada conversión |
| [`download_log.md`](../registry/download_log.md) | Qué se descargó, cuándo y con qué huella |
| [`annotation_contract_v2.yaml`](../registry/annotation_contract_v2.yaml) | Qué se anota en cada clase y qué fuentes la anotan completa |
| [`class_mapping.yaml`](../registry/class_mapping.yaml) | A qué clase común va cada clase original |
| [`datasets_metadata.yaml`](../registry/datasets_metadata.yaml) | Los datos de cada fuente: origen, versión, licencia y huella del archivo descargado |

**Video**

| Documento | Qué dice |
|---|---|
| [`clip_bench.md`](../registry/clip_bench.md) | El banco: qué clips tiene, cuántos episodios y desde cuándo, qué límites tiene y cómo se rearma |
| [`datasets-videos/README.md`](../../datasets-videos/README.md) | El laboratorio de anotación: las etapas, de la grabación al banco |
| [`como-se-anoto.md`](../../datasets-videos/docs/como-se-anoto.md) | Cómo se anotó el banco de video: qué se hizo, cuánto trabajo fue y qué límites tiene |
| [`datasets-videos/GUIA-CVAT.md`](../../datasets-videos/GUIA-CVAT.md) | Paso a paso para corregir un clip en CVAT, la herramienta de anotación |
| [`etiquetado-cvat.md`](../../datasets-videos/docs/etiquetado-cvat.md) | Con qué criterio se anota: qué se marca, qué no y cómo se resuelve un caso dudoso |

## Decisiones

| Documento | Qué decide |
|---|---|
| [`2026-06-17-reinicio-seleccion-datasets-design.md`](2026-06-17-reinicio-seleccion-datasets-design.md) | Por qué se volvieron a elegir las fuentes y por qué el vocabulario tiene cuatro clases (junio de 2026; la composición final del banco cambió en julio) |
| [`2026-06-18-metodologia-seleccion.md`](2026-06-18-metodologia-seleccion.md) | Con qué criterios se eligió cada fuente (junio de 2026; la composición final del banco cambió en julio) |
| [`selection_scoring.csv`](../registry/selection_scoring.csv) | El puntaje de cada candidata |
| [`investigacion-roboflow-universe.md`](investigacion-roboflow-universe.md) | Las candidatas de Roboflow Universe que se compararon |
| [`evaluation_ppe_dataset.md`](../registry/evaluation_ppe_dataset.md) | Por qué se rechazó una candidata, `ppe-dataset` |
| [`curation_bench_obra.md`](../registry/curation_bench_obra.md) | Por qué la parte de obra de `bench_v3` se quedó con 147 de las 196 imágenes del primer banco |
| [`DEPRECATED.md`](../splits/DEPRECATED.md) | Por qué ya no se usa el reparto de imágenes en entrenamiento, evaluación y demostración |
| [`revision_dirigida_2026-10/`](../registry/revision_dirigida_2026-10/README.md) | Qué se corrigió en la referencia de video al revisar ocho clips, en octubre de 2026 |

## Archivo

Cuentan cómo se llegó hasta acá. No describen cómo funciona hoy.

| Documento | Qué fue |
|---|---|
| [`estado_avance.md`](estado_avance.md) | El estado del trabajo en junio de 2026 |
| [`2026-06-18-protocolo-experimental-ausencia.md`](2026-06-18-protocolo-experimental-ausencia.md) | El plan de junio de 2026 para medir la falta de casco y de chaleco sobre el primer banco |
| [`bench_gt_audit.md`](../registry/bench_gt_audit.md) | El plan de una revisión manual de la referencia del primer banco, que quedó sin hacer |
| [`plantilla-consentimiento-audiovisual.md`](../registry/plantilla-consentimiento-audiovisual.md) | Un modelo de consentimiento para grabar personas |
| [`ficha-eventos-rodaje.md`](../../datasets-videos/docs/ficha-eventos-rodaje.md) | Los tiempos que se marcaron al recortar los clips del rodaje, en julio de 2026 |
| [`sesion-cvat-cb_b01_p7.md`](../../datasets-videos/docs/sesion-cvat-cb_b01_p7.md) | Las notas para anotar un clip de prueba que después se retiró |
| [`cb_b01_p7`](../processed/clip_bench/_retired/cb_b01_p7/MOTIVO.md) y [`piloto_2026-07-18`](../processed/clip_bench/_retired/piloto_2026-07-18/MOTIVO.md) | Por qué se retiraron esos clips del banco de video |
| [`docs/finetuning/`](../../docs/finetuning/2026-08-12-estado-y-plan-finetuning-yoloe-gdino.md) | Un plan de agosto de 2026 para el ajuste fino de los detectores; ese trabajo está cerrado |
| [`docs/_archive/`](../../docs/_archive/superpowers/specs/2026-07-11-video-gt-lab-design.md) | El diseño inicial del laboratorio de video, de julio de 2026 |
| [`legacy/`](../../legacy/README.md) | La primera versión de los datos y los scripts que dejaron de usarse |
