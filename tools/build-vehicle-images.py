#!/usr/bin/env python3
"""Build base.webp + dynamic.webp assets from source images."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from vehicle_images import (
    IMAGES_DIR,
    build_generation_assets,
    load_segmentation_models,
    write_manifest,
    ROOT,
)

def _load_meta() -> dict:
    manifest = IMAGES_DIR / "manifest.json"
    if not manifest.exists():
        return {}
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out = {}
    for item in data.get("generations", []):
        if item.get("status") == "ready":
            out[(item["make"], item["model"], item["generation"])] = {
                "view": item.get("view"),
                "source": item.get("source"),
            }
    return out

def main() -> None:
    p = argparse.ArgumentParser(description="Construye base.webp + dynamic.webp para una o varias generaciones.")
    p.add_argument("--source-map", help="JSON con [{make, model, generation, source, view?, source_label?}]")
    p.add_argument("--source", help="Imagen fuente para una sola generación")
    p.add_argument("--make")
    p.add_argument("--model")
    p.add_argument("--generation")
    p.add_argument("--view", default=None)
    p.add_argument("--source-label", default=None)
    p.add_argument("--model-dir", default=None)
    p.add_argument("--output-root", default=str(IMAGES_DIR))
    args = p.parse_args()

    entries = []
    if args.source_map:
        entries = json.loads(Path(args.source_map).read_text(encoding="utf-8"))
    elif args.source:
        missing = [x for x in ("make", "model", "generation") if not getattr(args, x)]
        if missing:
            p.error("--source requiere --make, --model y --generation")
        entries = [{
            "make": args.make,
            "model": args.model,
            "generation": args.generation,
            "source": args.source,
            "view": args.view,
            "source_label": args.source_label,
        }]
    else:
        p.error("Usa --source-map o --source")

    models = load_segmentation_models(Path(args.model_dir) if args.model_dir else None)
    root = Path(args.output_root)
    metadata = _load_meta()
    for entry in entries:
        result = build_generation_assets(
            entry["source"],
            entry["make"],
            entry["model"],
            entry["generation"],
            root=root,
            models=models,
            view_hint=entry.get("view"),
        )
        key = (result["make"], result["model"], result["generation"])
        metadata[key] = {
            "view": result["view"],
            "source": entry.get("source_label") or entry["source"],
        }
        print(json.dumps(result, ensure_ascii=False))
    manifest = write_manifest(root=root, metadata=metadata)
    print(json.dumps(manifest["summary"], ensure_ascii=False))

if __name__ == "__main__":
    main()
