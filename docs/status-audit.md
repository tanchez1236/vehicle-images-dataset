# Auditoría de estado del catálogo OEM

Actualizado: 2026-12-27

## Resumen global

- Marcas: 44
- Modelos: 1081
- Generaciones: 2063
- Colores OEM únicos: 10146
- Referencias generación-color: 40425
- Modelos con una sola generación `1g`: 618
- De los `1g`, **557 son los modelos previos protegidos** y no fueron modificados; los 61 restantes corresponden a modelos nuevos de cobertura añadidos en esta iteración.
- Errores estructurales: 0
- Advertencias de validación: 0

## Cobertura por bloque

| Bloque | Marcas | Presentes | Modelos | Generaciones | Referencias | 1g |
|---|---:|---:|---:|---:|---:|---:|
| América | 12 | 12 | 247 | 510 | 14486 | 123 |
| Europa | 19 | 19 | 581 | 976 | 16061 | 374 |
| Asia (Japón + Corea) | 13 | 13 | 253 | 577 | 9878 | 121 |

- América: chevrolet, ford, gmc, dodge, ram, jeep, tesla, chrysler, buick, cadillac, lincoln, rivian
- Europa: volkswagen, mercedes-benz, audi, bmw, peugeot, renault, citroen, fiat, seat, land-rover, porsche, volvo, alfa-romeo, mini, jaguar, maserati, opel, skoda, ds
- Asia: toyota, lexus, honda, acura, nissan, mazda, mitsubishi, subaru, suzuki, isuzu, hyundai, kia, genesis
- Diferidas: chinas (byd, chery, changan, geely, mg, great-wall, haval, jac, baic, dongfeng, foton) e India (mahindra).

## Estado por marca

| Marca | Modelos | Generaciones | 1g | Colores | Referencias |
|---|---:|---:|---:|---:|---:|
| acura | 15 | 30 | 6 | 186 | 576 |
| alfa-romeo | 21 | 23 | 20 | 97 | 248 |
| audi | 68 | 136 | 33 | 235 | 1518 |
| bmw | 41 | 88 | 20 | 216 | 1461 |
| buick | 21 | 36 | 11 | 81 | 247 |
| cadillac | 29 | 49 | 19 | 106 | 389 |
| chevrolet | 26 | 76 | 3 | 522 | 1362 |
| chrysler | 21 | 36 | 12 | 92 | 260 |
| citroen | 59 | 74 | 49 | 312 | 834 |
| dodge | 24 | 49 | 13 | 308 | 1088 |
| ds | 3 | 3 | 3 | 9 | 21 |
| fiat | 18 | 30 | 9 | 123 | 496 |
| ford | 59 | 135 | 28 | 685 | 7520 |
| genesis | 6 | 6 | 6 | 32 | 100 |
| gmc | 19 | 41 | 8 | 362 | 1386 |
| honda | 9 | 40 | 0 | 227 | 608 |
| hyundai | 23 | 55 | 10 | 564 | 1007 |
| isuzu | 9 | 15 | 4 | 106 | 223 |
| jaguar | 13 | 17 | 10 | 91 | 395 |
| jeep | 16 | 27 | 11 | 124 | 521 |
| kia | 21 | 49 | 10 | 303 | 670 |
| land-rover | 8 | 20 | 1 | 148 | 653 |
| lexus | 19 | 46 | 10 | 224 | 836 |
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
| ram | 5 | 17 | 2 | 180 | 1180 |
| renault | 68 | 103 | 54 | 339 | 1090 |
| rivian | 2 | 2 | 2 | 12 | 24 |
| seat | 25 | 38 | 20 | 206 | 587 |
| skoda | 7 | 7 | 7 | 35 | 116 |
| subaru | 17 | 45 | 9 | 225 | 659 |
| suzuki | 53 | 67 | 45 | 499 | 1638 |
| tesla | 5 | 9 | 1 | 33 | 66 |
| toyota | 35 | 105 | 7 | 256 | 1187 |
| volkswagen | 45 | 101 | 21 | 652 | 2483 |
| volvo | 25 | 37 | 15 | 88 | 443 |

## Huecos cerrados en esta iteración

| Marca / bloque | Antes (M/G/R) | Después (M/G/R) | Delta | Alcance |
|---|---:|---:|---:|---|
| Ram | 5/11/968 | 5/17/1180 | +0/+6/+212 | modernización 2011–2026 en 1500/2500/3500 |
| GMC | 15/37/1290 | 19/41/1386 | +4/+4/+96 | modelos faltantes |
| Dodge | 15/37/795 | 24/49/1088 | +9/+12/+293 | modelos faltantes |
| Jeep | 13/24/498 | 16/27/521 | +3/+3/+23 | modelos faltantes |
| Suzuki | 19/33/1012 | 53/67/1638 | +34/+34/+626 | modelos faltantes |
| Ford | 52/128/7192 | 59/135/7520 | +7/+7/+328 | Courier, E-Series, F-550, F-650, F-750, Tourneo, Tourneo Connect |
| Acura | 13/27/473 | 15/30/576 | +2/+3/+103 | ADX y NSX |
| Lexus | 15/42/806 | 19/46/836 | +4/+4/+30 | LBX, LM, RZ, TX |

### Modelos nuevos añadidos

- **gmc**: hummer-ev, topkick, kodiak, c-k.
- **dodge**: hornet, caravan, shadow, spirit, dynasty, daytona, stealth, monaco, sprinter.
- **jeep**: avenger, recon, wagoneer-s.
- **suzuki**: alto, celerio, ignis, samurai, splash, wagon-r, carry, solio, liana, across, swace, fronx, dzire, hustler, spacia, xbee, every, mr-wagon, palette, lapin, escudo, brezza, s-cross, super-carry, ritz, omni, eeco, invicto, gypsy, xl6, a-star, karimun, estilo, versa.
- **ford**: courier, e-series, f550, f650, f750, tourneo, tourneo-connect.
- **acura**: adx, nsx.
- **lexus**: lbx, lm, rz, tx.
- **Ram**: se añadieron `4g` (2011–2018) y `5g` (2019–2026) a `1500`, `2500` y `3500`; `4500` y `5500` quedaron intactos por la regla de no tocar los 557 `1g`.

## Falta llenar

| Marca / Tema | Estado actual | Pendiente |
|---|---|---|
| Skoda | 7 modelos, 2022–2025; todos en el conjunto protegido `1g` | Histórico anterior a 2022. No se tocó: todos sus modelos son parte de los 557 `1g` protegidos y las fuentes disponibles (ATC/PCC/Akripol) no ofrecen el histórico completo sin romper esa regla. |
| DS | 3 modelos, 2023–2025; todos en el conjunto protegido `1g` | Histórico anterior a 2023. Mismo bloqueo: modelos protegidos `1g` y sin fuente histórica utilizables. |
| Ram | 1500/2500/3500 con generaciones hasta 2026 | Los colores disponibles en la fuente cubren 2014–2025; no hay filas específicas de 2011–2013 ni 2026 en Repairius/ATC. `4500`/`5500` siguen sin modernizar por la regla `1g`. |
| Ford Courier | Modelo añadido con rango 1972–1982 | ATC solo publica filas de color válidas para 1975, 1979 y 1980. |

## Falta refinar

- Quedan **618 modelos con una sola generación `1g`** en el catálogo actual.
- **557** son los modelos previos protegidos: se comprobó hash por hash que no fueron modificados.
- **61** son modelos nuevos de cobertura que quedaron como `1g`; no se refinaron en esta iteración para no mezclar cobertura con refinado.
- No se hizo triage, refinado ni limpieza sobre los 557 modelos `1g` originales.

## Importador e imágenes

- `tools/import-brand.js` está versionado y corregido.
- `imports/hyundai.txt` corregido a `MAKE|hyundai`.
- Los nuevos bloques se importaron con `tools/import-brand.js` usando `imports/ram.txt`, `imports/gmc.txt`, `imports/dodge.txt`, `imports/jeep.txt`, `imports/suzuki.txt`, `imports/ford.txt`, `imports/acura.txt` e `imports/lexus.txt`.
- No se versionan archivos `.placeholder`; se eliminaron los 8,112 placeholders previos y el importador ya no los genera.
- Imágenes reales versionadas: 67.
- La fase de imágenes sigue diferida; no hay placeholders ni carpetas de imagen generadas por el importador.

## Verificación GitHub

- `main` publicado con el commit de esta iteración.
- `git diff HEAD origin/main`: sin diferencias.
- Árbol de trabajo: limpio.
