# -*- coding: utf-8 -*-
"""把新站(Cloudflare Pages 静态站)修复到与原站一致:
1) agent.html 纹样数据从外部 API 改为本地 data/patterns.json (24 条)
2) agent.html 图片路径从外部域名改为本地相对路径
3) 全站导航去掉「知识图谱」项(原站无此项)
4) agent.html 文案 29 条 -> 24 条
"""
import os, shutil

BASE = 'C:/Users/Administrator/WorkBuddy/陶艺/public'
BAK = 'C:/Users/Administrator/WorkBuddy/陶艺/.workbuddy/backup/fix2'
os.makedirs(BAK, exist_ok=True)


def read(p):
    return open(p, 'rb').read().decode('utf-8')


def write(p, t):
    open(p, 'wb').write(t.encode('utf-8'))


def rep(t, old, new, label):
    n = t.count(old)
    if n == 0:
        old2 = old.replace('\n', '\r\n')
        new2 = new.replace('\n', '\r\n')
        n = t.count(old2)
        if n == 1:
            return t.replace(old2, new2)
    if n != 1:
        raise SystemExit('FAIL %s count=%d' % (label, n))
    return t.replace(old, new)


# ---------- agent.html ----------
p = BASE + '/pages/agent.html'
t = read(p)
shutil.copy2(p, BAK + '/agent.html')
t = rep(t,
        'const db = await getJSON("/api/patterns");',
        'const db = await fetch("data/patterns.json").then(function(r){ return r.json(); });',
        'agent-loadPatterns')
t = rep(t,
        'function imgUrl(p){\n  if(!p || !p.image) return "";\n  return p.image.startsWith("http") ? p.image : (API + "/" + p.image);\n}',
        'function imgUrl(p){\n  if(!p || !p.image) return "";\n  return p.image;\n}',
        'agent-imgUrl')
t = rep(t,
        'function thumbUrl(p){\n  if(!p) return "";\n  const t = p.thumb || p.image;\n  if(!t) return "";\n  return t.startsWith("http") ? t : (API + "/" + t);\n}',
        'function thumbUrl(p){\n  if(!p) return "";\n  return p.thumb || p.image || "";\n}',
        'agent-thumbUrl')
t = rep(t, '    <a href="knowledge.html">知识图谱</a>\n', '', 'agent-nav-knowledge')
t = rep(t, '29 条中和窑古瓷纹样', '24 条中和窑古瓷纹样', 'agent-text-29a')
t = rep(t, '29 条纹样基因网格', '24 条纹样基因网格', 'agent-text-29b')
write(p, t)
print('OK agent.html')

# ---------- index.html ----------
p = BASE + '/index.html'
t = read(p)
shutil.copy2(p, BAK + '/index.html')
t = rep(t,
        '        <li><a href="/pages/knowledge.html" data-page="knowledge">知识图谱</a></li>\n',
        '', 'index-nav-knowledge')
write(p, t)
print('OK index.html')

# ---------- common.js ----------
p = BASE + '/assets/js/common.js'
t = read(p)
shutil.copy2(p, BAK + '/common.js')
t = rep(t,
        '          \'<li><a href="/pages/knowledge.html" data-page="knowledge">知识图谱</a></li>\' +\n',
        '', 'common-nav-knowledge')
write(p, t)
print('OK common.js')

# ---------- genes.html ----------
p = BASE + '/pages/genes.html'
t = read(p)
shutil.copy2(p, BAK + '/genes.html')
t = rep(t,
        '    <a data-nav="知识图谱" href="/pages/knowledge.html">知识图谱</a>\n',
        '', 'genes-nav-knowledge')
write(p, t)
print('OK genes.html')

# ---------- 验证 ----------
for rel in ['pages/agent.html', 'index.html', 'assets/js/common.js', 'pages/genes.html']:
    raw = open(BASE + '/' + rel, 'rb').read()
    raw.decode('utf-8')  # 编码校验
    print('UTF8 OK', rel, len(raw))
