#!/usr/bin/env python3
"""Shared pipeline for base/dynamic vehicle images and dynamic OEM-tint recoloring.

Runtime contract:
  images/{make_slug}/{model_slug}/{generation_slug}/base.webp
  images/{make_slug}/{model_slug}/{generation_slug}/dynamic.webp

base.webp is the normalized source 3/4-front image. dynamic.webp is an RGBA
paint layer: RGB is normalized body shading (128 = median body luminance) and
alpha is the body-paint mask. Recoloring changes only pixels where alpha > 0.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
CATALOG_DIR = ROOT / "catalog"
IMAGES_DIR = ROOT / "images"
MANIFEST_PATH = IMAGES_DIR / "manifest.json"
EXCLUDED_CATALOGS = {"index.json", "alias-audit.json", "brand-groups.json"}

# Segmentation weights are downloaded on demand and are never committed.
MODEL_FILES = {
    "vehicle_parts": {
        "filename": "yolo26x_seg_vehicleseg10k.pt",
        "url": "https://huggingface.co/MrBr1ghts1d3/VehiclePartsSegmentatorFTModels/resolve/main/yolo26x-seg/yolo26x_seg_vehicleseg10k.pt",
    },
    "car_parts": {
        "filename": "best_cps.pt",
        "url": "https://huggingface.co/shawnmichael/car-part-segmentation/resolve/main/best_cps.pt",
    },
}

# VehicleSeg10K classes (YOLO26x-seg): body panels vs excluded parts.
BODY_CLASSES = {
    "Foreground",
    "Left front door",
    "Left back door",
    "Right front door",
    "Right back door",
}
NON_PAINT_CLASSES = {
    "Wheel",
    "Plate",
    "Front window",
    "Back window",
    "Left front window",
    "Left back window",
    "Right front window",
    "Right back window",
}
# best_cps adds lights and mirrors, which VehicleSeg10K does not expose.
NON_PAINT_CLASSES_EXTRA = {
    "front_glass",
    "back_glass",
    "wheel",
    "front_left_light",
    "front_right_light",
    "back_left_light",
    "back_right_light",
    "front_light",
    "back_light",
    "left_mirror",
    "right_mirror",
}

FRONT_SCORE_WEIGHTS = {
    "front_glass": 3,
    "hood": 3,
    "front_bumper": 2,
    "front_left_light": 2,
    "front_right_light": 2,
    "front_light": 2,
    "front_left_door": 1,
    "front_right_door": 1,
    "front_door": 1,
}
BACK_SCORE_WEIGHTS = {
    "back_glass": 2,
    "back_bumper": 2,
    "back_left_light": 2,
    "back_right_light": 2,
    "back_light": 2,
    "trunk": 2,
    "tailgate": 2,
    "back_left_door": 1,
    "back_right_door": 1,
}

_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def slugify(value: Any) -> str:
    text = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "item"


def generation_paths(make: str, model: str, generation: str, root: Optional[Path] = None) -> Tuple[Path, Path]:
    base_root = Path(root) if root else IMAGES_DIR
    folder = base_root / slugify(make) / slugify(model) / slugify(generation)
    return folder / "base.webp", folder / "dynamic.webp"


def read_catalog(make: str) -> Dict[str, Any]:
    path = CATALOG_DIR / f"{slugify(make)}.json"
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def resolve_generation(make: str, model: str, generation: str) -> Dict[str, Any]:
    catalog = read_catalog(make)
    model_slug = slugify(model)
    generation_slug = slugify(generation)
    for m in catalog.get("models", []):
        if m.get("name") == model or slugify(m.get("name", "")) == model_slug:
            for g in m.get("generations", []):
                if g.get("name") == generation or slugify(g.get("name", "")) == generation_slug:
                    return {
                        "make": catalog["make"],
                        "model": m["name"],
                        "generation": g["name"],
                        "years": g.get("years", {}),
                    }
    raise KeyError(f"Generación no encontrada: {make}/{model}/{generation}")


def _download_model(spec: Mapping[str, str], model_dir: Path) -> Path:
    model_dir.mkdir(parents=True, exist_ok=True)
    target = model_dir / spec["filename"]
    if target.exists() and target.stat().st_size > 0:
        return target
    print(f"[models] descargando {spec['filename']} ...", flush=True)
    req = urllib.request.Request(spec["url"], headers={"User-Agent": "vehicle-images-dataset/1.0"})
    with urllib.request.urlopen(req, timeout=300) as response, open(target, "wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    return target


def load_segmentation_models(model_dir: Optional[Path] = None):
    from ultralytics import YOLO  # lazy import; recolor does not need it

    cache = Path(model_dir) if model_dir else Path(
        os.environ.get("VEHICLE_IMAGE_MODEL_DIR", Path.home() / ".cache" / "vehicle-images-dataset")
    )
    veh = YOLO(str(_download_model(MODEL_FILES["vehicle_parts"], cache)))
    parts = YOLO(str(_download_model(MODEL_FILES["car_parts"], cache)))
    return veh, parts


def _class_names(model: Any, result: Any) -> List[str]:
    if result.boxes is None:
        return []
    return [model.names[int(c)] for c in result.boxes.cls.tolist()]


def _mask_union(model: Any, result: Any, names: Iterable[str], shape: Tuple[int, int]) -> np.ndarray:
    names = set(names)
    h, w = shape
    out = np.zeros((h, w), dtype=np.uint8)
    if result.masks is None or result.boxes is None:
        return out
    data = result.masks.data.cpu().numpy()
    for idx, cls in enumerate(result.boxes.cls.tolist()):
        if model.names[int(cls)] not in names:
            continue
        mask = data[idx]
        if mask.shape != (h, w):
            mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) / 255.0
        out = np.maximum(out, (mask * 255).astype(np.uint8))
    return out


def _view_from_classes(classes: Sequence[str]) -> str:
    front = sum(FRONT_SCORE_WEIGHTS.get(c, 0) for c in classes)
    back = sum(BACK_SCORE_WEIGHTS.get(c, 0) for c in classes)
    if front >= 10 and front > back:
        return "3/4-front"
    if back >= 8 and back > front:
        return "rear-3/4"
    return "other"


def _dilate(mask: np.ndarray, pixels: int = 5) -> np.ndarray:
    import cv2
    kernel = np.ones((pixels, pixels), np.uint8)
    return cv2.dilate(mask, kernel, iterations=1)


def compute_paint_mask(
    rgb: np.ndarray,
    veh_model: Any,
    veh_result: Any,
    parts_model: Any,
    parts_result: Any,
    *,
    min_component_area: Optional[int] = None,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Return a body-paint mask (uint8 0..255) and diagnostics."""
    import cv2

    h, w = rgb.shape[:2]
    body = _mask_union(veh_model, veh_result, BODY_CLASSES, (h, w))
    non_paint = _mask_union(veh_model, veh_result, NON_PAINT_CLASSES, (h, w))
    non_paint = np.maximum(
        non_paint,
        _mask_union(parts_model, parts_result, NON_PAINT_CLASSES_EXTRA, (h, w)),
    )
    non_paint = _dilate(non_paint, 5)
    body = cv2.bitwise_and(body, cv2.bitwise_not(non_paint))

    if not (body > 128).any():
        return np.zeros((h, w), dtype=np.uint8), {"body_pixels": 0, "paint_pixels": 0, "paint_ratio": 0.0}

    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    value = hsv[:, :, 2]
    saturation = hsv[:, :, 1]
    median_v = float(np.median(value[body > 128]))
    threshold = max(32.0, min(82.0, 0.50 * median_v))

    # Dark neutral pixels inside the body mask are plastic/rubber trims. Colored
    # dark paint is retained through the saturation branch.
    paint = ((body > 128) & (
        (value >= threshold) |
        ((saturation >= 55) & (value >= max(22.0, 0.35 * threshold)))
    )).astype(np.uint8) * 255

    paint = cv2.morphologyEx(paint, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    paint = cv2.morphologyEx(paint, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    n, labels, stats, _ = cv2.connectedComponentsWithStats(paint, 8)
    if min_component_area is None:
        min_component_area = max(40, int(h * w * 0.00025))
    keep = np.zeros_like(paint)
    for idx in range(1, n):
        if stats[idx, cv2.CC_STAT_AREA] >= min_component_area:
            keep[labels == idx] = 255
    paint = keep

    # Feather inward only: pixels outside the hard mask stay exactly 0 so the
    # runtime composition leaves all non-paint pixels byte-identical.
    soft = cv2.GaussianBlur(paint.astype(np.float32) / 255.0, (3, 3), 0) * (paint > 0)
    alpha = np.clip(soft * 255.0, 0, 255).astype(np.uint8)
    diagnostics = {
        "body_pixels": int((body > 128).sum()),
        "paint_pixels": int((paint > 128).sum()),
        "paint_ratio": round(float((paint > 128).sum()) / max(1, h * w), 5),
        "median_body_value": round(median_v, 2),
        "trim_value_threshold": round(threshold, 2),
    }
    return alpha, diagnostics


def build_generation_assets(
    source: str | Path,
    make: str,
    model: str,
    generation: str,
    *,
    root: Optional[Path] = None,
    models: Optional[Tuple[Any, Any]] = None,
    view_hint: Optional[str] = None,
) -> Dict[str, Any]:
    """Build deterministic base.webp + dynamic.webp for one catalog generation."""
    import cv2
    from PIL import Image

    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(source)
    resolved = resolve_generation(make, model, generation)
    veh_model, parts_model = models or load_segmentation_models()

    src_img = ImageOps.exif_transpose(Image.open(source))
    src_has_alpha = src_img.mode in ("RGBA", "LA") or "transparency" in src_img.info
    src_rgba = src_img.convert("RGBA")
    rgb = np.asarray(src_rgba.convert("RGB"), dtype=np.uint8)
    bgr = rgb[:, :, ::-1].copy()

    veh_result = veh_model.predict(source=bgr, conf=0.15, imgsz=960, verbose=False, device="cpu")[0]
    parts_result = parts_model.predict(source=bgr, conf=0.15, imgsz=960, verbose=False, device="cpu")[0]
    view = _view_from_classes(_class_names(parts_model, parts_result))
    if view_hint == "3/4-front" and view == "other":
        view = "3/4-front"

    alpha, diagnostics = compute_paint_mask(rgb, veh_model, veh_result, parts_model, parts_result)
    if not (alpha > 0).any():
        raise RuntimeError(f"Segmentación vacía para {make}/{model}/{generation}")

    luminance = (0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]).astype(np.float32)
    med_l = float(np.median(luminance[alpha > 0]))
    if med_l <= 1:
        med_l = 1.0
    shade = np.clip(128.0 * luminance / med_l, 0, 255).astype(np.uint8)
    dynamic = np.zeros((rgb.shape[0], rgb.shape[1], 4), dtype=np.uint8)
    dynamic[:, :, 0] = shade
    dynamic[:, :, 1] = shade
    dynamic[:, :, 2] = shade
    dynamic[:, :, 3] = alpha

    base_path, dynamic_path = generation_paths(resolved["make"], resolved["model"], resolved["generation"], root)
    base_path.parent.mkdir(parents=True, exist_ok=True)
    base_out = src_rgba if src_has_alpha else src_rgba.convert("RGB")
    base_out.save(base_path, "WEBP", quality=92, method=6)
    Image.fromarray(dynamic, "RGBA").save(dynamic_path, "WEBP", lossless=True, quality=100, method=6)

    return {
        "make": resolved["make"],
        "model": resolved["model"],
        "generation": resolved["generation"],
        "years": resolved["years"],
        "base": base_path.relative_to(IMAGES_DIR if root is None else Path(root)).as_posix(),
        "dynamic": dynamic_path.relative_to(IMAGES_DIR if root is None else Path(root)).as_posix(),
        "view": view,
        "diagnostics": diagnostics,
    }


def parse_hex(value: str) -> Tuple[int, int, int]:
    value = value.strip()
    if not _HEX_RE.fullmatch(value):
        raise ValueError("hex code debe ser #RRGGBB")
    return int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16)


def recolor_from_files(base_path: str | Path, dynamic_path: str | Path, hex_code: str) -> Image.Image:
    """Return a dynamically recolored image from base + dynamic template."""
    target = np.array(parse_hex(hex_code), dtype=np.float32)
    base = Image.open(base_path)
    dyn_img = Image.open(dynamic_path).convert("RGBA")
    base_rgba = base.convert("RGBA")
    if base_rgba.size != dyn_img.size:
        raise ValueError("base.webp y dynamic.webp deben tener el mismo tamaño")

    base_np = np.asarray(base_rgba, dtype=np.float32)
    dyn_np = np.asarray(dyn_img, dtype=np.float32)
    rgb = base_np[:, :, :3]
    base_alpha = base_np[:, :, 3:4]
    mask = dyn_np[:, :, 3:4] / 255.0
    shade = dyn_np[:, :, 0:1] / 128.0  # dynamic RGB is grayscale shading

    tint = target.reshape(1, 1, 3) * shade
    # Preserve bright specular highlights by easing them toward white.
    highlight = np.clip((dyn_np[:, :, 0:1] - 160.0) / 80.0, 0.0, 1.0)
    tint = tint * (1.0 - 0.35 * highlight) + 255.0 * (0.35 * highlight)
    out_rgb = rgb * (1.0 - mask) + tint * mask
    out = np.concatenate([np.clip(out_rgb, 0, 255), base_alpha], axis=2).astype(np.uint8)
    if base.mode != "RGBA" and float(base_alpha.min()) == 255.0:
        return Image.fromarray(out[:, :, :3], "RGB")
    return Image.fromarray(out, "RGBA")


def recolor_generation(make: str, model: str, generation: str, hex_code: str, *, root: Optional[Path] = None) -> Image.Image:
    base_path, dynamic_path = generation_paths(make, model, generation, root)
    if not base_path.exists() or not dynamic_path.exists():
        raise FileNotFoundError(f"No hay imágenes base/dinámica para {make}/{model}/{generation}")
    return recolor_from_files(base_path, dynamic_path, hex_code)


def iter_catalog_generations() -> Iterable[Dict[str, Any]]:
    for path in sorted(CATALOG_DIR.glob("*.json")):
        if path.name in EXCLUDED_CATALOGS:
            continue
        with open(path, encoding="utf-8") as fh:
            catalog = json.load(fh)
        for model in catalog.get("models", []):
            for gen in model.get("generations", []):
                yield {
                    "make": catalog["make"],
                    "model": model["name"],
                    "generation": gen["name"],
                    "years": gen.get("years", {}),
                }


def write_manifest(
    *,
    root: Optional[Path] = None,
    metadata: Optional[Mapping[Tuple[str, str, str], Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    """Write a complete coverage manifest for every catalog generation."""
    base_root = Path(root) if root else IMAGES_DIR
    metadata = dict(metadata or {})
    items: List[Dict[str, Any]] = []
    per_make: Dict[str, Dict[str, int]] = {}
    ready = 0
    for entry in iter_catalog_generations():
        make, model, generation = entry["make"], entry["model"], entry["generation"]
        key = (make, model, generation)
        base_path, dynamic_path = generation_paths(make, model, generation, base_root)
        is_ready = base_path.exists() and dynamic_path.exists()
        meta = metadata.get(key, {})
        item = {
            "make": make,
            "model": model,
            "generation": generation,
            "years": entry["years"],
            "base": base_path.relative_to(base_root).as_posix() if is_ready else None,
            "dynamic": dynamic_path.relative_to(base_root).as_posix() if is_ready else None,
            "status": "ready" if is_ready else "unavailable",
            "view": meta.get("view") if is_ready else None,
            "source": meta.get("source") if is_ready else None,
            "reason": None if is_ready else "No licensed 3/4-front source image available in the current source archive",
        }
        items.append(item)
        stats = per_make.setdefault(make, {"total": 0, "ready": 0, "unavailable": 0})
        stats["total"] += 1
        stats["ready" if is_ready else "unavailable"] += 1
        ready += 1 if is_ready else 0
    manifest = {
        "schemaVersion": 1,
        "layout": "images/{make_slug}/{model_slug}/{generation_slug}/base.webp|dynamic.webp",
        "viewPolicy": "Use 3/4-front when the source provides it; otherwise record the available view explicitly.",
        "summary": {
            "totalGenerations": len(items),
            "readyGenerations": ready,
            "unavailableGenerations": len(items) - ready,
        },
        "byMake": dict(sorted(per_make.items())),
        "generations": items,
    }
    manifest_path = base_root / "manifest.json"
    base_root.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return manifest

