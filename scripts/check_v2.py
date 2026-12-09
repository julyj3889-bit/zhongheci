import os, json, io, re

ROOT = r"C:\Users\Administrator\WorkBuddy\陶艺"
FE_JSON = os.path.join(ROOT, "public", "pages", "data", "patterns.json")
FE_BASE = os.path.join(ROOT, "public", "pages", "data")
BE_ROOT = r"C:\Users\Administrator\WorkBuddy\2026-10-07-15-46-46\agent-deploy-gene"
BE_JSON = os.path.join(BE_ROOT, "data", "patterns.json")
BE_BASE = BE_ROOT
GENES = os.path.join(ROOT, "public", "pages", "genes.html")

out = []
def log(s): out.append(str(s))

# encoding check
for p in [FE_JSON, BE_JSON, GENES]:
    try:
        io.open(p, 'r', encoding='utf-8').read()
        log("ENC OK   " + p)
    except UnicodeDecodeError:
        log("ENC GBK! " + p)

# frontend patterns (base = public/pages/data)
log("\n=== FE patterns (base=data/) ===")
try:
    db = json.load(io.open(FE_JSON, 'r', encoding='utf-8'))
    pats = db["patterns"] if isinstance(db, dict) else db
    log("count=%d" % len(pats))
    for p in pats:
        for k in ("image", "thumb", "ref"):
            v = p.get(k)
            if not v: continue
            full = os.path.join(FE_BASE, v)
            log("  FE %s no=%s %s=%s" % ("OK  " if os.path.exists(full) else "MISS", p.get("no"), k, v))
except Exception as e:
    log("FE ERR " + repr(e))

# backend patterns (base = project root)
log("\n=== BE patterns (base=agent-deploy-gene/) ===")
try:
    db = json.load(io.open(BE_JSON, 'r', encoding='utf-8'))
    pats = db["patterns"] if isinstance(db, dict) else db
    log("count=%d" % len(pats))
    for p in pats:
        for k in ("image", "thumb", "ref"):
            v = p.get(k)
            if not v: continue
            full = os.path.join(BE_BASE, v)
            log("  BE %s no=%s %s=%s" % ("OK  " if os.path.exists(full) else "MISS", p.get("no"), k, v))
except Exception as e:
    log("BE ERR " + repr(e))

# genes.html
log("\n=== genes.html ===")
html = io.open(GENES, 'r', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'patterns\.json[^"\']{0,60}', html):
    log("  jsonref: " + m.group(0))
log("  lazy count: " + str(html.count('loading="lazy"')))
vers = sorted(set(re.findall(r'\?v=2026\d+[a-z]?', html)))
log("  versions: " + ", ".join(vers))
for m in re.finditer(r'function imgUrl[^\n]{0,200}', html):
    log("  imgUrl: " + m.group(0))

# v2 images
log("\n=== v2 images ===")
for base, label in [(FE_BASE, "FE"), (BE_BASE, "BE")]:
    pd = os.path.join(base, "patterns")
    if os.path.isdir(pd):
        vs = sorted([f for f in os.listdir(pd) if "_v2_" in f])
        log("  %s v2 files (%d): %s" % (label, len(vs), ", ".join(vs)))
    else:
        log("  %s patterns dir MISSING: %s" % (label, pd))

io.open(os.path.join(ROOT, "scripts", "check_v2_out.txt"), "w", encoding="utf-8").write("\n".join(out))
print("done lines=%d" % len(out))
