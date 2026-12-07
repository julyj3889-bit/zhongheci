# -*- coding: utf-8 -*-
"""紫色铺满整个卡片底部区域；名称字体改小(16px)白色；删除朝代行。"""
import os, shutil

root = 'C:/Users/Administrator/WorkBuddy/陶艺/public'
BAK = 'C:/Users/Administrator/WorkBuddy/陶艺/.workbuddy/backup/fix6-block'
os.makedirs(BAK, exist_ok=True)

old_cbody = '.cbody{padding:10px 12px 12px;}'
new_cbody = '.cbody{padding:10px 12px 12px;background:var(--purple,#8a6cd8);border-radius:0 0 10px 10px;}'

old_title = '.ctitle{font-size:20px;font-weight:700;margin-bottom:3px;color:#fff;background:var(--purple,#8a6cd8);padding:3px 8px;border-radius:6px;letter-spacing:.5px;}'
new_title = '.ctitle{font-size:16px;font-weight:700;margin-bottom:8px;color:#fff;letter-spacing:.5px;}'

old_sub = '''<div class="csub">${escapeHtml(p.era||'')}</div>'''

old_btns = '.cbtns{display:flex;gap:8px;}'
new_btns = '.cbtns{display:flex;gap:8px;} .cbody .btn-view{border-color:rgba(255,255,255,.65);color:#fff;}'

for rel in ['pages/genes.html', 'pages/agent.html']:
    p = root + '/' + rel
    t = open(p, 'rb').read().decode('utf-8')
    shutil.copy2(p, BAK + '/' + rel.replace('/', '_'))
    counts = [t.count(old_cbody), t.count(old_title), t.count(old_sub), t.count(old_btns)]
    print(rel, 'cbody/title/sub/btns =', counts)
    if any(c != 1 for c in counts):
        raise SystemExit('FAIL: unexpected count, abort')
    t = (t.replace(old_cbody, new_cbody)
           .replace(old_title, new_title)
           .replace(old_sub, '')
           .replace(old_btns, new_btns))
    open(p, 'wb').write(t.encode('utf-8'))
    print('  ok, utf8 len', len(open(p, 'rb').read().decode('utf-8')))
