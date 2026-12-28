#!/usr/bin/env python3
"""Genera una imagen recoloreada dinámicamente a partir de base.webp + dynamic.webp."""
from __future__ import annotations

import argparse
from pathlib import Path

from vehicle_images import recolor_from_files, recolor_generation, IMAGES_DIR


def main() -> None:
    p = argparse.ArgumentParser(description="Recolorea una generación usando base.webp + dynamic.webp y un hex OEM.")
    p.add_argument("--make")
    p.add_argument("--model")
    p.add_argument("--generation")
    p.add_argument("--hex", required=True, help="Color destino #RRGGBB")
    p.add_argument("--out", required=True)
    p.add_argument("--base", help="Ruta explícita a base.webp")
    p.add_argument("--dynamic", help="Ruta explícita a dynamic.webp")
    p.add_argument("--root", default=str(IMAGES_DIR))
    args = p.parse_args()

    if args.base or args.dynamic:
        if not (args.base and args.dynamic):
            p.error("--base y --dynamic deben ir juntos")
        image = recolor_from_files(args.base, args.dynamic, args.hex)
    else:
        if not (args.make and args.model and args.generation):
            p.error("Indica --make/--model/--generation o --base/--dynamic")
        image = recolor_generation(args.make, args.model, args.generation, args.hex, root=Path(args.root))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    suffix = out.suffix.lower()
    if suffix in (".jpg", ".jpeg"):
        image.convert("RGB").save(out, quality=94, subsampling=0)
    else:
        image.save(out)
    print(out)

if __name__ == "__main__":
    main()
