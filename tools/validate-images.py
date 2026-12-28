#!/usr/bin/env python3
"""Validate the base.webp + dynamic.webp image contract and coverage manifest."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
MANIFEST = IMAGES / "manifest.json"


def main() -> int:
    errors: list[str] = []
    if not MANIFEST.exists():
        print("ERROR: images/manifest.json no existe")
        return 1
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = manifest.get("generations", [])
    ready = [x for x in items if x.get("status") == "ready"]
    unavailable = [x for x in items if x.get("status") == "unavailable"]
    if len(ready) != manifest["summary"]["readyGenerations"]:
        errors.append("summary.readyGenerations no coincide con las entradas ready")
    if len(unavailable) != manifest["summary"]["unavailableGenerations"]:
        errors.append("summary.unavailableGenerations no coincide con las entradas unavailable")
    if len(items) != manifest["summary"]["totalGenerations"]:
        errors.append("summary.totalGenerations no coincide con las entradas")

    ready_dirs = set()
    for item in ready:
        model, gen = item["model"], item["generation"]
        base_rel, dyn_rel = item.get("base"), item.get("dynamic")
        if not base_rel or not dyn_rel:
            errors.append(f"{model}/{gen}: faltan rutas base/dynamic en manifest")
            continue
        base = IMAGES / base_rel
        dyn = IMAGES / dyn_rel
        folder = base.parent
        ready_dirs.add(folder.resolve())
        if not base.exists() or not dyn.exists():
            errors.append(f"{model}/{gen}: falta base.webp o dynamic.webp")
            continue
        files = sorted(p.name for p in folder.iterdir() if p.is_file())
        if files != ["base.webp", "dynamic.webp"]:
            errors.append(f"{model}/{gen}: el directorio debe contener exactamente base.webp y dynamic.webp, hay {files}")
        with Image.open(base) as b, Image.open(dyn) as d:
            if b.size != d.size:
                errors.append(f"{model}/{gen}: base {b.size} y dynamic {d.size} no coinciden")
                continue
            if d.mode != "RGBA":
                errors.append(f"{model}/{gen}: dynamic.webp debe ser RGBA, es {d.mode}")
            dnp = np.asarray(d.convert("RGBA"), dtype=np.uint8)
            if not (np.all(dnp[:, :, 0] == dnp[:, :, 1]) and np.all(dnp[:, :, 1] == dnp[:, :, 2])):
                errors.append(f"{model}/{gen}: dynamic RGB debe ser gris (shading)")
            if not (dnp[:, :, 3] > 0).any():
                errors.append(f"{model}/{gen}: dynamic alpha vacío")
        if not item.get("view"):
            errors.append(f"{model}/{gen}: falta campo view")

    for item in unavailable:
        base_rel = item.get("base")
        if base_rel and (IMAGES / base_rel).exists():
            errors.append(f"{item['model']}/{item['generation']}: marcado unavailable pero existe {base_rel}")

    # Every image under images/ (except manifest.json) must be one of the two
    # canonical files inside a ready generation directory.
    for path in IMAGES.rglob("*"):
        if not path.is_file() or path == MANIFEST:
            continue
        if path.resolve().parent not in ready_dirs or path.name not in {"base.webp", "dynamic.webp"}:
            errors.append(f"archivo no canónico en images/: {path.relative_to(ROOT)}")
    if list(IMAGES.rglob("*.placeholder")):
        errors.append("hay archivos .placeholder en images/")

    print(f"total={len(items)} ready={len(ready)} unavailable={len(unavailable)}")
    print(f"webp={len(list(IMAGES.rglob('*.webp')))} dirs_ready={len(ready_dirs)}")
    if errors:
        print(f"FAIL ({len(errors)} errores)")
        for err in errors[:30]:
            print(" -", err)
        return 1
    print("OK: contrato base.webp + dynamic.webp válido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
