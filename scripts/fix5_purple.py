# -*- coding: utf-8 -*-
"""撤销金色宋体，改为紫色底纹+白色字+加大字号(20px)，年代恢复原样。"""
import os, shutil

root = 'C:/Users/Administrator/WorkBuddy/陶艺/public'
BAK = 'C:/Users/Administrator/WorkBuddy/陶艺/.workbuddy/backup/fix5-purple'
os.makedirs(BAK, exist_ok=True)

serif = '"Source Han Serif SC","Source Han Serif CN","Noto Serif CJK SC","Noto Serif SC","思源宋体","Songti SC","STSong","SimSun",serif'
cur_title = '.ctitle{font-size:20px;font-weight:700;margin-bottom:4px;color:#f0c888;font-family:' + serif + ';letter-spacing:.5px;}'
new_title = '.ctitle{font-size:20px;font-weight:700;margin-bottom:3px;color:#fff;background:var(--purple,#8a6cd8);padding:3px 8px;border-radius:6px;letter-spacing:.5px;}'
cur_sub = '.csub{font-size:14px;color:#e8c07a;margin-bottom:10px;font-family:' + serif + ';}'
new_sub = '.csub{font-size:11px;color:var(--txt-dim);margin-bottom:10px;}'

for rel in ['pages/genes.html', 'pages/agent.html']:
    p = root + '/' + rel
    t = open(p, 'rb').read().decode('utf-8')
    shutil.copy2(p, BAK + '/' + rel.replace('/', '_'))
    nt, ns = t.count(cur_title), t.count(cur_sub)
    print(rel, 'title', nt, 'sub', ns)
    if nt != 1 or ns != 1:
        raise SystemExit('FAIL: unexpected count')
    t = t.replace(cur_title, new_title).replace(cur_sub, new_sub)
    open(p, 'wb').write(t.encode('utf-8'))
    print('  ok, utf8 len', len(open(p, 'rb').read().decode('utf-8')))
