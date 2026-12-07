# -*- coding: utf-8 -*-
# 智能体页：基因参考图区域改为器型单选下拉（茶盏/茶杯/笠盏/执壶）
import io
import os
import re
import shutil

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(root, "public", "pages", "agent.html")
backup = os.path.join(root, ".workbuddy", "backup", "fix9-ref-select")
os.makedirs(backup, exist_ok=True)

with io.open(p, "r", encoding="utf-8") as f:
    s = f.read()
shutil.copy2(p, os.path.join(backup, "agent.html"))

# ---------- 1. CSS：追加下拉框样式（第一块虚线框） ----------
css_old = ".dbox.result{min-height:560px;}"
css_new = css_old + "\n" + (
    "/* \u57fa\u56e0\u53c2\u8003\u56fe\uff1a\u5668\u578b\u5355\u9009\u4e0b\u62c9\uff08\u7b2c\u4e00\u5757\u865a\u7ebf\u6846\uff09 */\n"
    ".dbox.refsel{min-height:150px;}\n"
    ".ref-select-wrap{padding:6px 0 2px;}\n"
    ".ref-select{\n"
    "  width:100%;background:var(--navy-deep);border:1px solid var(--line);color:var(--txt);\n"
    "  border-radius:8px;padding:10px 12px;font-size:13px;font-family:inherit;cursor:pointer;\n"
    "}\n"
    ".ref-select:focus{outline:1px solid var(--gold);}\n"
    ".ref-select option{background:var(--navy-deep);color:var(--txt);}"
)
if css_old not in s:
    raise SystemExit("CSS anchor not found")
s = s.replace(css_old, css_new, 1)

# ---------- 2. HTML：拆成两个虚线框，第一块加下拉框 ----------
html_pat = re.compile(
    r'(            <div class="dbox">\n)'
    r'(              <div class="dbox-title">[^<]*</div>\n)'
    r'(              <div id="refPh")'
)

def html_repl(m):
    return (
        '            <div class="dbox refsel">\n'
        + m.group(2)
        + '              <div class="ref-select-wrap">\n'
        + '                <select id="refTypeSel" class="ref-select">\n'
        + '                  <option value="">\u8bf7\u9009\u62e9\u5668\u578b</option>\n'
        + '                  <option value="\u8336\u76cf">\u8336\u76cf</option>\n'
        + '                  <option value="\u8336\u676f">\u8336\u676f</option>\n'
        + '                  <option value="\u7b20\u76cf">\u7b20\u76cf</option>\n'
        + '                  <option value="\u6267\u58f6">\u6267\u58f6</option>\n'
        + '                </select>\n'
        + '              </div>\n'
        + '            </div>\n\n'
        + '            <div class="dbox">\n'
        + m.group(3)
    )

s, n = html_pat.subn(html_repl, s, count=1)
if n == 0:
    raise SystemExit("HTML anchor not found")

# ---------- 3. JS：state 增加 refType，联动下拉框，重置时清空 ----------
state_old = "let state = { selected:null, history:[], expo:[] };"
state_new = 'let state = { selected:null, refType:"", history:[], expo:[] };'
if state_old not in s:
    raise SystemExit("state anchor not found")
s = s.replace(state_old, state_new, 1)

reset_old = "  state = { selected:null, history:[], expo:[] };"
reset_new = ('  state = { selected:null, refType:"", history:[], expo:[] };\n'
             '  document.getElementById("refTypeSel").value = "";')
if reset_old not in s:
    raise SystemExit("reset anchor not found")
s = s.replace(reset_old, reset_new, 1)

js_old = '  updateGenBtn();\n}\n\n/* ==================== 弹\u7a97\u63a7\u5236 ==================== */'
js_new = (
    '  updateGenBtn();\n}\n\n'
    '/* \u57fa\u56e0\u53c2\u8003\u56fe\u5668\u578b\u5355\u9009 */\n'
    'document.getElementById("refTypeSel").addEventListener("change", function(){\n'
    '  state.refType = this.value;\n'
    '});\n\n'
    '/* ==================== 弹\u7a97\u63a7\u5236 ==================== */'
)
if js_old not in s:
    raise SystemExit("JS anchor not found")
s = s.replace(js_old, js_new, 1)

with io.open(p, "w", encoding="utf-8", newline="") as f:
    f.write(s)
print("OK agent.html  html_blocks=%d" % n)
