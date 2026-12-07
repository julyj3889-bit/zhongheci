# -*- coding: utf-8 -*-
# 按用户截图还原：金色宋体名字 + 稍暗金色朝代，恢复朝代行，撤销紫色
import io
import os
import re
import shutil

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backup = os.path.join(root, ".workbuddy", "backup", "fix8-gold-restore")
os.makedirs(backup, exist_ok=True)

song = ('"Source Han Serif SC","Source Han Serif CN","Noto Serif CJK SC",'
        '"Noto Serif SC","\u601d\u6e90\u5b8b\u4f53","Songti SC","STSong","SimSun",serif')

old_css = (
    ".cbody{padding:10px 12px 12px;}\n"
    ".ctitle{display:inline-block;font-size:16px;font-weight:700;margin-bottom:8px;"
    "color:#fff;background:var(--purple,#8a6cd8);padding:3px 9px;border-radius:5px;letter-spacing:.5px;}\n"
    ".csub{font-size:11px;color:var(--txt-dim);margin-bottom:10px;}\n"
    ".cbtns{display:flex;gap:8px;}"
)
new_css = (
    ".cbody{padding:10px 12px 12px;}\n"
    '.ctitle{font-size:20px;font-weight:700;margin-bottom:3px;color:#f0c888;'
    'font-family:' + song + ';letter-spacing:.5px;}\n'
    '.csub{font-size:14px;color:#e8c07a;margin-bottom:10px;font-family:' + song + ';}\n'
    ".cbtns{display:flex;gap:8px;}"
)

pat = re.compile(
    r'(<div class="ctitle">\$\{String\(p\.no\)\.padStart\(2,\'0\'\)} \$\{escapeHtml\(p\.name\)\}</div>\n)'
    r'[ \t]*\n([ \t]*</div>)'
)

def repl(m):
    return (m.group(1)
            + '        <div class="csub">${escapeHtml(p.era||\'\')}</div>\n'
            + m.group(2))

for rel in ("public/pages/genes.html", "public/pages/agent.html"):
    p = os.path.join(root, rel)
    with io.open(p, "r", encoding="utf-8") as f:
        s = f.read()
    if old_css not in s:
        print("SKIP css (pattern not found): " + rel)
        continue
    shutil.copy2(p, os.path.join(backup, os.path.basename(rel)))
    s = s.replace(old_css, new_css, 1)
    s2, n = pat.subn(repl, s, count=1)
    if n == 0:
        print("WARN: csub row not restored in " + rel)
    else:
        s = s2
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("OK " + rel + "  csub_restored=" + str(n))
