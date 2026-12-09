import urllib.request, http.cookiejar, json, os

for k in list(os.environ):
    if "proxy" in k.lower():
        del os.environ[k]

BASE = "https://zhonghe-agent-api.app.workbuddy.host"
SHARE = BASE + "/?sharecode=IXEM2Z62DO"
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [("User-Agent", "Mozilla/5.0"), ("Cache-Control", "no-cache")]

out = []
try:
    r = opener.open(SHARE, timeout=30)
    out.append("warm: %s %d bytes" % (r.status, len(r.read())))
    out.append("cookies: " + ", ".join(c.name for c in cj))
except Exception as ex:
    out.append("warm ERR " + repr(ex))

for path in ["/api/version", "/api/patterns"]:
    try:
        r = opener.open(BASE + path + "?sharecode=IXEM2Z62DO", timeout=30)
        data = r.read().decode("utf-8", "replace")
        out.append("%s: %s %d bytes" % (path, r.status, len(data)))
        if path.endswith("patterns"):
            out.append("   v2 refs: " + str(data.count("_v2_")))
            obj = json.loads(data)
            pats = obj.get("patterns", obj) if isinstance(obj, dict) else obj
            out.append("   count: " + str(len(pats)))
            for p in pats:
                v = p.get("image", "")
                if "_v2_" in v:
                    out.append("   no=%s %s" % (p.get("no") or p.get("id"), v))
        else:
            out.append("   body: " + data[:300])
    except Exception as ex:
        out.append("%s ERR %s" % (path, repr(ex)))

open(r"C:\Users\Administrator\WorkBuddy\陶艺\scripts\verify_backend_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
