#!/usr/bin/env python3
"""Mide el trabajo de anotación del banco de video: cuánto hay anotado y cuánto cambió del borrador.

Compara, clip por clip, la primera anotación (`preann/`, la que propuso el modelo) con la
vigente (`annotations/`, la que corrigió una persona). Lee solo archivos que están en git: no
necesita los videos. De acá salen las cifras de `datasets-videos/docs/como-se-anoto.md`.

    python3 datasets/scripts/videogt/medir_anotacion.py            # las dos tablas
    python3 datasets/scripts/videogt/medir_anotacion.py --por-clip # además, un renglón por clip

Cómo se compara el borrador con la referencia:

- El borrador tiene cajas en uno de cada tres cuadros (uno de cada seis en dos clips). Se
  comparan solo esos cuadros; en los demás la referencia tiene cajas interpoladas.
- Dos cajas del mismo cuadro son «la misma persona» si se superponen al menos la mitad
  (IoU >= 0,5), de a una con una, de mayor a menor superposición.
- Una caja del borrador sin pareja se sacó; una de la referencia sin pareja se agregó.
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from videogt.derive_clip_gt import derive  # noqa: E402

BANCO = Path(__file__).resolve().parents[3] / "datasets/processed/clip_bench"
ATRIBUTOS = ("has_helmet", "has_vest")
PERSISTENCIA_MS = {"CR-01": 4000, "CR-02": 7000}
IOU_MISMA_PERSONA = 0.5


def leer(xml: Path) -> list[dict]:
    """Una lista de trayectorias; cada una, {cuadro: caja}. Las marcas de salida se cuentan aparte."""
    trayectorias = []
    for track in ET.parse(xml).getroot().iter("track"):
        cajas, salidas = {}, 0
        for b in track.iter("box"):
            if b.get("outside") == "1":
                salidas += 1
                continue
            cajas[int(b.get("frame"))] = {
                "xy": tuple(float(b.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")),
                "clave": b.get("keyframe") == "1",
                **{a.get("name"): (a.text or "").strip() for a in b.iter("attribute")},
            }
        trayectorias.append({"cajas": cajas, "salidas": salidas})
    return trayectorias


def iou(a: tuple, b: tuple) -> float:
    ancho = min(a[2], b[2]) - max(a[0], b[0])
    alto = min(a[3], b[3]) - max(a[1], b[1])
    if ancho <= 0 or alto <= 0:
        return 0.0
    comun = ancho * alto
    return comun / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - comun)


def comparar(borrador: list[dict], final: list[dict]) -> Counter:
    pasos = Counter()
    for t in borrador:
        cuadros = sorted(t["cajas"])
        pasos.update(b - a for a, b in zip(cuadros, cuadros[1:]))
    paso = pasos.most_common(1)[0][0]
    antes, despues = defaultdict(list), defaultdict(list)
    for origen, destino in ((borrador, antes), (final, despues)):
        for t in origen:
            for cuadro, caja in t["cajas"].items():
                if cuadro % paso == 0:
                    destino[cuadro].append(caja)
    r = Counter()
    for cuadro in antes.keys() | despues.keys():
        p, f = antes[cuadro], despues[cuadro]
        pares = sorted(((iou(a["xy"], b["xy"]), i, j) for i, a in enumerate(p) for j, b in enumerate(f)),
                       reverse=True)
        usadas_p, usadas_f = set(), set()
        for valor, i, j in pares:
            if valor < IOU_MISMA_PERSONA or i in usadas_p or j in usadas_f:
                continue
            usadas_p.add(i)
            usadas_f.add(j)
            r["misma_persona"] += 1
            r["cambio_epp"] += any(p[i].get(a) != f[j].get(a) for a in ATRIBUTOS)
        r["borrador_cajas"] += len(p)
        r["sacadas"] += len(p) - len(usadas_p)
        r["agregadas"] += len(f) - len(usadas_f)
    return r


def medir(clip: str, banco: Path) -> tuple[str, Counter]:
    borrador, final = leer(banco / f"preann/{clip}.xml"), leer(banco / f"annotations/{clip}.xml")
    info = json.loads((banco / f"meta/{clip}.info.json").read_text())
    gt = json.loads((banco / f"gt/{clip}.json").read_text())
    gt_borrador = derive(banco / f"preann/{clip}.xml", banco / f"meta/{clip}.clip.yaml",
                         banco / f"meta/{clip}.info.json", PERSISTENCIA_MS, allow_empty=True)
    r = comparar(borrador, final)
    r["clips"] = 1
    r["cuadros"] = info["n_frames"]
    r["segundos"] = info["n_frames"] / info["fps"]
    r["trayectorias"], r["borrador_trayectorias"] = len(final), len(borrador)
    r["episodios"], r["borrador_episodios"] = len(gt["episodes"]), len(gt_borrador["episodes"])
    r["faltas_cortas"] = len(gt["sub_threshold_events"])
    for t in final:
        r["cajas"] += len(t["cajas"])
        r["salidas"] += t["salidas"]
        for caja in t["cajas"].values():
            r["claves"] += caja["clave"]
            r["sin_poder_ver"] += any(caja.get(a) == "unknown" for a in ATRIBUTOS)
    r["segundos_persona"] = r["cajas"] / info["fps"]
    propias = {(c, caja["xy"]) for t in borrador for c, caja in t["cajas"].items()}
    r["sin_caja_del_borrador"] = not any((c, caja["xy"]) in propias for t in final for c, caja in t["cajas"].items())
    return clip, r


def miles(n: float) -> str:
    return f"{round(n):,}".replace(",", ".")


def minutos(s: float) -> str:
    return f"{int(round(s)) // 60} min {int(round(s)) % 60} s"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--banco", type=Path, default=BANCO)
    ap.add_argument("--por-clip", action="store_true")
    args = ap.parse_args(argv)
    clips = sorted(p.stem for p in (args.banco / "annotations").glob("*.xml"))
    with ProcessPoolExecutor(max_workers=4) as ex:
        por_clip = dict(ex.map(partial(medir, banco=args.banco), clips))
    grupos = {"Rodaje": Counter(), "Obra real": Counter(), "Total": Counter()}
    for clip, r in por_clip.items():
        grupos["Rodaje" if clip.startswith("a_") else "Obra real"].update(r)
        grupos["Total"].update(r)

    def tabla(titulo, filas):
        print(f"\n{titulo}\n\n| | " + " | ".join(grupos) + " |\n|---|" + "---:|" * len(grupos))
        for nombre, celda in filas:
            print(f"| {nombre} | " + " | ".join(celda(g) for g in grupos.values()) + " |")

    def pct(a, b):
        return lambda g: f"{miles(g[a])} de {miles(g[b])} ({100 * g[a] / g[b]:.0f} %)"

    tabla("Qué hay anotado", [
        ("Clips", lambda g: miles(g["clips"])),
        ("Duración", lambda g: minutos(g["segundos"])),
        ("Cuadros", lambda g: miles(g["cuadros"])),
        ("Trayectorias de persona", lambda g: miles(g["trayectorias"])),
        ("Tiempo-persona", lambda g: minutos(g["segundos_persona"])),
        ("Cajas de persona", lambda g: miles(g["cajas"])),
        ("Cajas en un fotograma clave", lambda g: miles(g["claves"])),
        ("Marcas de salida del cuadro", lambda g: miles(g["salidas"])),
        ("Cajas con el casco o el chaleco en «no se puede ver»", lambda g: miles(g["sin_poder_ver"])),
        ("Episodios", lambda g: miles(g["episodios"])),
        ("Faltas más cortas que el mínimo", lambda g: miles(g["faltas_cortas"])),
    ])
    tabla("Qué cambió del borrador", [
        ("Trayectorias", lambda g: f"{miles(g['borrador_trayectorias'])} → {miles(g['trayectorias'])}"),
        ("Cajas del borrador que se sacaron", pct("sacadas", "borrador_cajas")),
        ("Cajas que el borrador no tenía", lambda g: miles(g["agregadas"])),
        ("Misma persona, con otro casco o chaleco", pct("cambio_epp", "misma_persona")),
        ("Episodios que salen", lambda g: f"{miles(g['borrador_episodios'])} → {miles(g['episodios'])}"),
        ("Clips sin ninguna caja idéntica al borrador", lambda g: miles(g["sin_caja_del_borrador"])),
    ])
    if args.por_clip:
        campos = ("trayectorias", "cajas", "claves", "episodios", "faltas_cortas", "borrador_trayectorias",
                  "sacadas", "agregadas", "cambio_epp", "borrador_episodios", "sin_caja_del_borrador")
        print("\n| Clip | " + " | ".join(campos) + " |\n|---|" + "---:|" * len(campos))
        for clip, r in por_clip.items():
            print(f"| `{clip}` | " + " | ".join(miles(r[c]) for c in campos) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
