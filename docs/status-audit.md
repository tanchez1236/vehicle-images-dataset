# Auditoría de estado del catálogo OEM

Actualizado: 2026-12-27

## Resumen global

- Marcas: 44
- Modelos: 1018
- Generaciones: 1990
- Colores OEM únicos: 9701
- Referencias generación-color: 38714
- Modelos con una sola generación `1g`: 557
- Errores estructurales: 0
- Advertencias de validación: 0

## Cobertura por bloque

| Bloque | Marcas | Presentes | Modelos | Generaciones | Referencias | 1g |
|---|---:|---:|---:|---:|---:|---:|
| América | 12 | 12 | 224 | 478 | 13534 | 101 |
| Europa | 19 | 19 | 581 | 976 | 16061 | 374 |
| Asia (Japón + Corea) | 13 | 13 | 213 | 536 | 9119 | 82 |

- América: chevrolet, ford, gmc, dodge, ram, jeep, tesla, chrysler, buick, cadillac, lincoln, rivian
- Europa: volkswagen, mercedes-benz, audi, bmw, peugeot, renault, citroen, fiat, seat, land-rover, porsche, volvo, alfa-romeo, mini, jaguar, maserati, opel, skoda, ds
- Asia: toyota, lexus, honda, acura, nissan, mazda, mitsubishi, subaru, suzuki, isuzu, hyundai, kia, genesis
- Diferidas: chinas (byd, chery, changan, geely, mg, great-wall, haval, jac, baic, dongfeng, foton) e India (mahindra).

## Estado por marca

| Marca | Modelos | Generaciones | 1g | Colores | Referencias |
|---|---:|---:|---:|---:|---:|
| acura | 13 | 27 | 5 | 128 | 473 |
| alfa-romeo | 21 | 23 | 20 | 97 | 248 |
| audi | 68 | 136 | 33 | 235 | 1518 |
| bmw | 41 | 88 | 20 | 216 | 1461 |
| buick | 21 | 36 | 11 | 81 | 247 |
| cadillac | 29 | 49 | 19 | 106 | 389 |
| chevrolet | 26 | 76 | 3 | 522 | 1362 |
| chrysler | 21 | 36 | 12 | 92 | 260 |
| citroen | 59 | 74 | 49 | 312 | 834 |
| dodge | 15 | 37 | 5 | 198 | 795 |
| ds | 3 | 3 | 3 | 9 | 21 |
| fiat | 18 | 30 | 9 | 123 | 496 |
| ford | 52 | 128 | 21 | 665 | 7192 |
| genesis | 6 | 6 | 6 | 32 | 100 |
| gmc | 15 | 37 | 4 | 351 | 1290 |
| honda | 9 | 40 | 0 | 227 | 608 |
| hyundai | 23 | 55 | 10 | 564 | 1007 |
| isuzu | 9 | 15 | 4 | 106 | 223 |
| jaguar | 13 | 17 | 10 | 91 | 395 |
| jeep | 13 | 24 | 8 | 116 | 498 |
| kia | 21 | 49 | 10 | 303 | 670 |
| land-rover | 8 | 20 | 1 | 148 | 653 |
| lexus | 15 | 42 | 6 | 216 | 806 |
| lincoln | 20 | 33 | 13 | 174 | 443 |
| maserati | 10 | 13 | 8 | 53 | 167 |
| mazda | 18 | 41 | 6 | 333 | 968 |
| mercedes-benz | 43 | 88 | 19 | 449 | 2712 |
| mini | 14 | 22 | 10 | 58 | 260 |
| mitsubishi | 18 | 40 | 7 | 294 | 604 |
| nissan | 10 | 38 | 1 | 299 | 802 |
| opel | 44 | 74 | 27 | 419 | 1407 |
| peugeot | 57 | 77 | 42 | 249 | 751 |
| porsche | 12 | 25 | 6 | 140 | 419 |
| ram | 5 | 11 | 2 | 88 | 968 |
| renault | 68 | 103 | 54 | 339 | 1090 |
| rivian | 2 | 2 | 2 | 12 | 24 |
| seat | 25 | 38 | 20 | 206 | 587 |
| skoda | 7 | 7 | 7 | 35 | 116 |
| subaru | 17 | 45 | 9 | 225 | 659 |
| suzuki | 19 | 33 | 11 | 361 | 1012 |
| tesla | 5 | 9 | 1 | 33 | 66 |
| toyota | 35 | 105 | 7 | 256 | 1187 |
| volkswagen | 45 | 101 | 21 | 652 | 2483 |
| volvo | 25 | 37 | 15 | 88 | 443 |

## Falta llenar

| Marca / Tema | Estado actual | Pendiente |
|---|---|---|
| Skoda | 7 modelos, cobertura 2022–2025 | Histórico anterior a 2022 |
| DS | 3 modelos, cobertura 2023–2025 | Histórico anterior a 2023 |
| Ram | 5 modelos, años 1994–2010 | Cobertura moderna 2011–2026 |
| GMC | 15 modelos | Cobertura parcial de modelos |
| Dodge | 15 modelos | Cobertura parcial de modelos |
| Jeep | 13 modelos | Cobertura parcial de modelos |
| Suzuki | 19 modelos | Modelos faltantes sin rango de años |
| Ford | 52 modelos | Faltan Courier, E-Series, F-550, F-650, F-750, Tourneo y Tourneo Connect |
| Acura | 13 modelos | Revisar ADX y modelos recientes |
| Lexus | 15 modelos | Faltan LBX, LM, RZ y TX |

## Falta refinar

- Quedan **557 modelos con una sola generación `1g`**.
- Muchos son genuinamente de una sola generación o variantes/trims; no se deben partir artificialmente.
- Marcas con más modelos `1g`: Renault (54), Citroën (49), Peugeot (42), Audi (33), Opel (27), Ford (21), Volkswagen (21), Alfa Romeo (20), BMW (20), Seat (20), Cadillac (19), Mercedes-Benz (19).

## Importador e imágenes

- `tools/import-brand.js` está versionado y corregido.
- `imports/hyundai.txt` corregido a `MAKE|hyundai`.
- Placeholders de imágenes versionados: 8112.
- Imágenes reales versionadas: 67.
- La fase de imágenes sigue diferida; solo existen placeholders.

## Verificación GitHub

- Último commit verificado en `main`: se consulta al cierre de la auditoría.
- `git diff HEAD origin/main`: sin diferencias.
- Árbol de trabajo: limpio.
