# -*- coding: utf-8 -*-
# 方案 A：紫色只包名字，按钮区恢复深蓝底（不改排版）
import io
import os
import shutil

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backup = os.path.join(root, ".workbuddy", "backup", "fix7-focus")
os.makedirs(backup, exist_ok=True)

old = (
    ".cbody{padding:10px 12px 12px;background:var(--purple,#8a6cd8);border-radius:0 0 10px 10px;}\n"
    ".ctitle{font-size:16px;font-weight:700;margin-bottom:8px;color:#fff;letter-spacing:.5px;}\n"
    ".csub{font-size:11px;color:var(--txt-dim);margin-bottom:10px;}\n"
    ".cbtns{display:flex;gap:8px;} .cbody .btn-view{border-color:rgba(255,255,255,.65);color:#fff;}"
)

new = (
    ".cbody{padding:10px 12px 12px;}\n"
    ".ctitle{display:inline-block;font-size:16px;font-weight:700;margin-bottom:8px;color:#fff;"
    "background:var(--purple,#8a6cd8);padding:3px 9px;border-radius:5px;letter-spacing:.5px;}\n"
    ".csub{font-size:11px;color:var(--txt-dim);margin-bottom:10px;}\n"
    ".cbtns{display:flex;gap:8px;}"
)

for rel in ("public/pages/genes.html", "public/pages/agent.html"):
    p = os.path.join(root, rel)
    with io.open(p, "r", encoding="utf-8") as f:
        s = f.read()
    if old not in s:
        print("SKIP (pattern not found): " + rel)
        continue
    shutil.copy2(p, os.path.join(backup, os.path.basename(rel)))
    s = s.replace(old, new, 1)
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("OK " + rel)
