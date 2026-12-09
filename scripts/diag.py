import urllib.request, os

for k in list(os.environ):
    if "proxy" in k.lower():
        del os.environ[k]

out = []
def check(u, note=""):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
        r = urllib.request.urlopen(req, timeout=30)
        data = r.read()
        hdr = {k.lower(): v for k, v in r.headers.items()}
        cc = hdr.get("cache-control", "(none)")
        out.append("OK %s %8d cc=%s %s %s" % (r.status, len(data), cc, u, note))
        return data
    except Exception as ex:
        out.append("ERR %s %s %s" % (type(ex).__name__, u, note))
        return None

BASE = "https://zhongheci.pages.dev"
html = check(BASE + "/pages/genes.html?v=20261209h", "(plain html url)")
if html:
    t = html.decode("utf-8", "replace")
    out.append("  html ver 20261209g: %s   lazy: %d" % ("20261209g" in t, t.count('loading="lazy"')))
html2 = check(BASE + "/pages/genes.html", "(no param)")
if html2:
    t = html2.decode("utf-8", "replace")
    out.append("  html ver 20261209g: %s   lazy: %d" % ("20261209g" in t, t.count('loading="lazy"')))
for f in ["pat_030_v2_thumb.jpg", "pat_031_v2_thumb.jpg", "pat_010_v2_thumb.jpg"]:
    check(BASE + "/pages/data/patterns/" + f)
open(r"C:\Users\Administrator\WorkBuddy\陶艺\scripts\diag_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
