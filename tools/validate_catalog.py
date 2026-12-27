import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
EXCLUDE = {"index.json", "alias-audit.json", "brand-groups.json"}
REMOTE = "https://raw.githubusercontent.com/tanchez1236/vehicle-images-dataset/main/catalog"

errors = []
warnings = []
def err(msg): errors.append(msg)
def warn(msg): warnings.append(msg)

def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

index = read_json(CAT / "index.json")
if not isinstance(index.get("makes"), list):
    err("index.json: makes debe ser una lista")
makes = index.get("makes", [])
if index.get("totalMakes") != len(makes):
    err(f"index.json: totalMakes={index.get('totalMakes')} != len(makes)={len(makes)}")
if len(makes) != len(set(makes)):
    err("index.json: hay marcas duplicadas")
if makes != sorted(makes):
    warn("index.json: makes no está ordenado alfabéticamente")

files = sorted(p for p in CAT.glob("*.json") if p.name not in EXCLUDE)
catalog_makes = []
tot_models = tot_gens = tot_refs = tot_colors = 0
for path in files:
    try:
        d = read_json(path)
    except Exception as e:
        err(f"{path.name}: JSON inválido: {e}")
        continue
    b = d.get("make")
    if not b:
        err(f"{path.name}: falta make")
        continue
    catalog_makes.append(b)
    if b != path.stem:
        err(f"{path.name}: make={b} no coincide con el archivo")
    colors = d.get("colors")
    models = d.get("models")
    if not isinstance(colors, dict):
        err(f"{b}: colors no es objeto")
        colors = {}
    if not isinstance(models, list) or not models:
        err(f"{b}: models vacío o inválido")
        models = []
    # colores
    slugs = {}
    for code, c in colors.items():
        if not isinstance(c, dict):
            err(f"{b}: color {code} inválido")
            continue
        if not c.get("slug"):
            err(f"{b}: color {code} sin slug")
        if not c.get("name"):
            err(f"{b}: color {code} sin name")
        if not re.fullmatch(r"#[0-9A-F]{6}", str(c.get("hex", ""))):
            err(f"{b}: color {code} hex inválido: {c.get('hex')}")
        s = c.get("slug")
        if s in slugs:
            err(f"{b}: slug duplicado {s}: {slugs[s]} y {code}")
        slugs[s] = code
    # modelos
    model_names = set()
    used_codes = set()
    aliases_by_model = {}
    for m in models:
        name = m.get("name")
        if not name:
            err(f"{b}: modelo sin name")
            continue
        if name in model_names:
            err(f"{b}: modelo duplicado {name}")
        model_names.add(name)
        if not m.get("display_name"):
            err(f"{b}/{name}: falta display_name")
        if not isinstance(m.get("aliases"), list):
            err(f"{b}/{name}: aliases no es lista")
        if not isinstance(m.get("alias_status"), dict):
            err(f"{b}/{name}: alias_status no es objeto")
        if not isinstance(m.get("market_names"), dict):
            err(f"{b}/{name}: market_names no es objeto")
        al = m.get("aliases", [])
        if len(al) != len(set(al)):
            err(f"{b}/{name}: aliases duplicados")
        aliases_by_model[name] = set(al)
        gens = m.get("generations")
        if not isinstance(gens, list) or not gens:
            err(f"{b}/{name}: sin generaciones")
            continue
        gen_names = set()
        for g in gens:
            gn = g.get("name")
            if not gn:
                err(f"{b}/{name}: generación sin nombre")
                continue
            if gn in gen_names:
                err(f"{b}/{name}: generación duplicada {gn}")
            gen_names.add(gn)
            yrs = g.get("years", {})
            a, z = yrs.get("from"), yrs.get("to")
            if not isinstance(a, int) or not isinstance(z, int) or a > z:
                err(f"{b}/{name}/{gn}: years inválidos {yrs}")
                continue
            cs = g.get("colors")
            if not isinstance(cs, list) or not cs:
                err(f"{b}/{name}/{gn}: generación vacía")
                continue
            seen_codes = set()
            for c in cs:
                code = c.get("code")
                if not code:
                    err(f"{b}/{name}/{gn}: ref sin code")
                    continue
                if code in seen_codes:
                    err(f"{b}/{name}/{gn}: color duplicado {code}")
                seen_codes.add(code)
                used_codes.add(code)
                if code not in colors:
                    err(f"{b}/{name}/{gn}: color {code} no existe en colors")
                fa, fz = c.get("from"), c.get("to")
                if not isinstance(fa, int) or not isinstance(fz, int) or fa > fz:
                    err(f"{b}/{name}/{gn}/{code}: rango inválido {fa}-{fz}")
                elif not (a <= fa <= fz <= z):
                    err(f"{b}/{name}/{gn}/{code}: rango {fa}-{fz} fuera de {a}-{z}")
        tot_models += 1
        tot_gens += len(gens)
    tot_refs += sum(len(g.get("colors", [])) for m in models for g in m.get("generations", []))
    tot_colors += len(colors)
    # aliases que chocan con otro modelo
    for name, al in aliases_by_model.items():
        for a in al:
            if a in model_names and a != name:
                err(f"{b}/{name}: alias {a} coincide con otro modelo")
    orphans = [c for c in colors if c not in used_codes]
    if orphans:
        warn(f"{b}: {len(orphans)} colores huérfanos (ej. {orphans[:5]})")

if set(makes) != set(catalog_makes):
    miss = sorted(set(makes) - set(catalog_makes))
    extra = sorted(set(catalog_makes) - set(makes))
    if miss: err(f"index.json: marcas sin catálogo: {miss}")
    if extra: err(f"index.json: catálogos no listados: {extra}")

if "--remote" in sys.argv:
    def get_remote(path):
        req = urllib.request.Request(REMOTE + "/" + path, headers={"User-Agent": "catalog-validator"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    try:
        ridx = get_remote("index.json")
        if ridx != index:
            err("REMOTE: catalog/index.json difiere del local")
    except Exception as e:
        err(f"REMOTE: no se pudo leer index.json: {e}")
    for path in files:
        try:
            rd = get_remote(path.name)
            ld = read_json(path)
            if rd != ld:
                err(f"REMOTE: {path.name} difiere del local")
        except Exception as e:
            err(f"REMOTE: no se pudo leer {path.name}: {e}")

print(f"Marcas: {len(catalog_makes)}")
print(f"Modelos: {tot_models}")
print(f"Generaciones: {tot_gens}")
print(f"Colores OEM: {tot_colors}")
print(f"Referencias: {tot_refs}")
print(f"Errores: {len(errors)}")
print(f"Advertencias: {len(warnings)}")
for w in warnings[:30]:
    print("WARN:", w)
for e in errors[:100]:
    print("ERROR:", e)
if errors:
    sys.exit(1)
