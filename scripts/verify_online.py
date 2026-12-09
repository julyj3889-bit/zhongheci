import urllib.request, os

for k in list(os.environ):
    if "proxy" in k.lower():
        del os.environ[k]

BASE = "https://zhongheci.pages.dev"
urls = [
    BASE + "/pages/data/patterns.json",
    BASE + "/pages/data/patterns/pat_030_v2_thumb.jpg",
    BASE + "/pages/data/patterns/pat_032_v2_thumb.jpg",
    BASE + "/pages/data/patterns/pat_033_v2_thumb.jpg",
    BASE + "/pages/data/patterns/pat_010_v2_thumb.jpg",
    BASE + "/pages/genes.html",
]
out = []
for u in urls:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
        r = urllib.request.urlopen(req, timeout=25)
        data = r.read()
        line = "OK  %s %8d  %s" % (r.status, len(data), u)
        out.append(line)
        if u.endswith("patterns.json"):
            txt = data.decode("utf-8", "replace")
            out.append("     v2 refs: " + str(txt.count("_v2_")))
        if u.endswith("genes.html"):
            txt = data.decode("utf-8", "replace")
            out.append("     ver 20261209g: " + str("20261209g" in txt) + "  lazy: " + str(txt.count('loading="lazy"')))
    except Exception:
        out.append("ERR %s  %s" % (repr(e), u) if False else "ERR  %s" % u)

open(r"C:\Users\Administrator\WorkBuddy\陶艺\scripts\verify_online_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
