import urllib.request, os, time

for k in list(os.environ):
    if "proxy" in k.lower():
        del os.environ[k]

BASE = "https://zhongheci.pages.dev"
urls = [
    BASE + "/pages/data/patterns.json",
    BASE + "/pages/data/patterns/pat_033_v2_thumb.jpg",
]
out = []
for u in urls:
    for attempt in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache", "Pragma": "no-cache"})
            r = urllib.request.urlopen(req, timeout=30)
            data = r.read()
            out.append("OK  %s %8d  %s" % (r.status, len(data), u))
            if u.endswith("patterns.json"):
                txt = data.decode("utf-8", "replace")
                out.append("     v2 refs: " + str(txt.count("_v2_")))
                out.append("     has 20261209g marker: " + str("20261209g" in txt))
            break
        except Exception as ex:
            out.append("TRY%d ERR %s :: %s" % (attempt, type(ex).__name__, ex))
            time.sleep(1)

open(r"C:\Users\Administrator\WorkBuddy\陶艺\scripts\retry_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
