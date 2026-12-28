# Sistema de imágenes de vehículos (`base.webp` + `dynamic.webp`)

Este documento describe el pipeline, el contrato de rutas, la fórmula de recoloreado dinámico, la cobertura real y las limitaciones conocidas.

## 1. Contrato canónico

Cada generación cubierta tiene exactamente dos archivos:

```text
images/{make_slug}/{model_slug}/{generation_slug}/base.webp
images/{make_slug}/{model_slug}/{generation_slug}/dynamic.webp
```

- `base.webp`: imagen fuente normalizada en vista 3/4 frontal (se conserva el fondo original).
- `dynamic.webp`: capa RGBA de pintura de carrocería.
  - `RGB`: sombreado normalizado en escala de grises; `128` corresponde a la luminancia mediana de la carrocería.
  - `Alpha`: máscara de pintura de carrocería (0 = no se modifica, 255 = pintura completa; se aplica un feather inward).
- No se pregenera una imagen por color. El color OEM se aplica en tiempo de consulta con `base.webp + dynamic.webp + hex`.

Los slugs se generan de forma determinista con `slugify()` en `tools/vehicle_images.py`: normalización Unicode NFKD a ASCII, minúsculas, `&` → `and`, caracteres no alfanuméricos → `-`, sin guiones al inicio/fin.

El manifiesto completo de cobertura está en `images/manifest.json` (2,314 entradas, una por generación del catálogo). Cada entrada incluye `status`, `base`, `dynamic`, `view`, `source` y `reason`.

## 2. Herramientas

| Archivo | Uso |
|---|---|
| `tools/vehicle_images.py` | Librería compartida: slugs, resolución de catálogo, segmentación, máscara, construcción de assets, recoloreado y manifiesto. |
| `tools/build-vehicle-images.py` | CLI para construir `base.webp` + `dynamic.webp` desde una fuente o un mapa JSON de fuentes. |
| `tools/recolor-vehicle.py` | CLI de consulta dinámica: recibe un `#RRGGBB` y devuelve la imagen recoloreada. |
| `tools/validate-images.py` | Valida el contrato de archivos, dimensiones, RGBA, shading gris y cobertura del manifiesto. |
| `tools/validate_catalog.py` | Validador del catálogo existente (no se modificó en esta iteración). |

### Construcción de assets

```powershell
python tools\build-vehicle-images.py `
  --source-map "$env:TEMP\mitsubishi_source_map.json" `
  --model-dir "$env:TEMP"
```

Formato del mapa de fuentes (`JSON`):

```json
[
  {
    "make": "mitsubishi",
    "model": "outlander",
    "generation": "1g",
    "source": "generation-images/mitsubishi/outlander/outlander-1g-1.jpg",
    "view": "3/4-front",
    "source_label": "generation-images/mitsubishi/outlander/outlander-1g-1.jpg"
  }
]
```

### Recoloreado dinámico

```powershell
python tools\recolor-vehicle.py `
  --make mitsubishi --model outlander --generation 1g `
  --hex "#B3282D" --out out.png
```

También se puede usar con rutas explícitas:

```powershell
python tools\recolor-vehicle.py `
  --base images\mitsubishi\outlander\1g\base.webp `
  --dynamic images\mitsubishi\outlander\1g\dynamic.webp `
  --hex "#234073" --out out.png
```

## 3. Pipeline y fórmula

1. Se selecciona la fuente 3/4 frontal según las clases detectadas por `best_cps` (`front_glass`, `hood`, `front_bumper`, luces frontales, puertas frontales) frente a las traseras.
2. `base.webp` se guarda con calidad 92 a partir de la fuente con orientación EXIF corregida.
3. La máscara de pintura se obtiene con dos modelos de segmentación:
   - `yolo26x-seg` VehicleSeg10K: clases de carrocería (`Foreground`, puertas) y clases no pintura (ruedas, ventanas, placa).
   - `best_cps`: luces, espejos y cristales adicionales.
   - Las clases no pintura se dilatan 5 px y se restan de la silueta de carrocería.
   - Filtro de trims oscuros neutros en HSV: se eliminan píxeles con `V < max(32, min(82, 0.50 * mediana_V))` salvo que tengan saturación alta (`S >= 55` y `V >= max(22, 0.35 * umbral)`), lo que conserva pintura oscura pero descarta plásticos/negros.
   - Cierre morfológico 5×5, apertura 3×3, filtro de componentes pequeños y feather inward.
4. `dynamic.webp` se guarda RGBA sin pérdida:
   - `luminance = 0.2126*R + 0.7152*G + 0.0722*B`
   - `median_l = mediana(luminance[alpha > 0])`
   - `shade = clip(128 * luminance / median_l, 0, 255)`
   - `dynamic.RGB = (shade, shade, shade)`
   - `dynamic.A = alpha`
5. Recoloreado en consulta (`recolor_from_files`), con `target = hex` y `shade = dynamic.R / 128`:

```text
mask       = dynamic.A / 255
highlight  = clip((dynamic.R - 160) / 80, 0, 1)
tint       = target * shade
tint       = tint * (1 - 0.35 * highlight) + 255 * 0.35 * highlight
out_rgb    = base_rgb * (1 - mask) + tint * mask
out_alpha  = base_alpha
```

Los píxeles con `dynamic.A == 0` no se modifican en absoluto.

## 4. Prueba formal con dos colores OEM

Generación de prueba: `mitsubishi/outlander/1g` (536×354). Se usaron dos hex reales del catálogo Mitsubishi:

- `#B3282D` — Phoenix Red
- `#234073` — Dark Blue

| Imagen | Descripción |
|---|---|
| ![base](../images/mitsubishi/outlander/1g/base.webp) | `base.webp` original |
| ![mask](outlander-1g-mask-overlay.png) | Máscara de pintura superpuesta en magenta |
| ![red](outlander-1g-phoenix-red.png) | Recoloreado `#B3282D` |
| ![blue](outlander-1g-dark-blue.png) | Recoloreado `#234073` |

Métricas registradas en `docs/image-tests/report.json`:

| Métrica | `#B3282D` | `#234073` |
|---|---:|---:|
| Píxeles totales | 189,744 | 189,744 |
| Píxeles dentro de la máscara | 45,494 | 45,494 |
| Píxeles modificados | 45,494 | 45,494 |
| Píxeles fuera de la máscara | 144,250 | 144,250 |
| Píxeles modificados fuera de la máscara | **0** | **0** |
| `max_abs_diff` fuera de la máscara | **0** | **0** |
| Media RGB dentro de la máscara | 163.49, 39.00, 43.52 | 34.43, 60.70, 106.28 |

Comprobaciones adicionales:

- `dynamic.webp`: modo `RGBA`, RGB gris (`R == G == B`), mediana de shading dentro de la máscara = `128.0`, alpha en rango `0..255`.
- Entre los dos hex, fuera de la máscara hay **0** píxeles distintos.
- Regiones protegidas mediante clases no pintura sin dilatar (ruedas, ventanas, luces, espejos, placa): **30,538 píxeles**, **0** solapados con la máscara de pintura, **0** modificados y `max_abs_diff = 0`.
- El constructor además dilata esas clases 5 px como margen de seguridad antes de restar.

## 5. Cobertura real

El catálogo cerrado tiene **56 marcas, 1,332 modelos, 2,314 generaciones**. La única fuente de imágenes archivada en el repositorio es Mitsubishi.

| Estado | Generaciones | Detalle |
|---|---:|---|
| `ready` (2 imágenes cada una) | **33** | 33 generaciones Mitsubishi con `base.webp` + `dynamic.webp` |
| `unavailable` | **2,281** | Sin fuente licenciada 3/4 frontal archivada |
| **Total** | **2,314** | 66 archivos WebP en `images/` |

- Cobertura por marca: `mitsubishi` 33/40; las otras 55 marcas 0.
- Vista de las 33 generaciones cubiertas: **33/33 `3/4-front`**.
- Generaciones Mitsubishi sin fuente (7): `outlander-sport` 1g y 2g, `pajero-sport` 2g, `l200` 2g, 3g, 4g y 5g.
- Cada generación no cubierta lleva en `images/manifest.json` `status: "unavailable"`, `view: null` y `reason: "No licensed 3/4-front source image available in the current source archive"`.
- No se incorporaron previews con marca de agua ni imágenes sin licencia clara al dataset CC-BY.

## 6. Limitaciones conocidas

- **Barras/racks de techo claros**: si son del mismo tono que la carrocería, pueden quedar dentro de la silueta segmentada y recibir el tinte. En `outlander/1g` se observa en las barras plateadas; los topes oscuros, vidrios, ruedas, luces, espejos, placa, parrilla y plásticos negros sí se preservan. Para una exclusión perfecta de accesorios claros haría falta una clase específica de techo/rack o una máscara manual por fuente.
- **Fondo**: `base.webp` conserva el fondo original de la fotografía; `dynamic.webp` solo actúa sobre la carrocería. No se hace recorte de fondo.
- **Dependencia de segmentación**: vehículos muy oscuros, con oclusión fuerte o fondos de color similar a la carrocería pueden requerir revisión manual de la máscara.
- **Cobertura**: 2,281 generaciones quedan sin imágenes por ausencia de fuente licenciada; el pipeline está listo para procesarlas cuando se incorpore un archivo fuente autorizado.

## 7. Modelos y licencias

Los pesos no se versionan en el repositorio; se descargan bajo demanda en una caché local (`--model-dir` o `VEHICLE_IMAGE_MODEL_DIR`).

- `yolo26x_seg_vehicleseg10k.pt` — VehicleSeg10K / YOLO26x-seg:
  `https://huggingface.co/MrBr1ghts1d3/VehiclePartsSegmentatorFTModels/resolve/main/yolo26x-seg/yolo26x_seg_vehicleseg10k.pt`
  Licencia declarada en su model card (mixed/other; revisar antes de redistribuir).
- `best_cps.pt` — car-part segmentation:
  `https://huggingface.co/shawnmichael/car-part-segmentation/resolve/main/best_cps.pt`
  Licencia Apache-2.0.

## 8. Validación

```powershell
python tools\validate-images.py
python tools\validate_catalog.py
```

`validate-images.py` comprueba: 2,314 entradas de manifiesto, 33 directorios con exactamente `base.webp` + `dynamic.webp`, dimensiones coincidentes, `dynamic.webp` RGBA, shading gris, alpha no vacío, campo `view`, y ausencia de archivos no canónicos o `.placeholder` en `images/`.
