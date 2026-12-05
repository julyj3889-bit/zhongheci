# -*- coding: utf-8 -*-
"""生成「中和瓷基因库·纹样基因」真实参照图版。
图样策略（用户确认）：
- 真实参照图：大都会艺术博物馆 / 克利夫兰艺术博物馆 Open Access（CC0 公共领域）
  宋代青白瓷文物官方摄影原图，可合法嵌入；显著标注「形态参照 · 非中和窑本窑」。
- 待补充：中和窑本窑真品图受版权保护未获授权；特色纹样无开放授权真图时宁可留白，
  严禁任何 AI 生成 / 重绘图像凑数。
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TMP = os.path.join(ROOT, ".workbuddy", "tmp")
IMGDIR = os.path.join(ROOT, "public", "assets", "img", "genes-real")

sys_path = os.path.join(HERE)
import sys
if sys_path not in sys.path:
    sys.path.insert(0, sys_path)
from gen_genes_compliant import GROUPS  # 复用 19 条权威文字记录

# (tmp文件, 输出名, 藏品号, 博物馆, 授权, 馆藏页URL, 图注)
REFS = {
    "攀枝婴戏纹（孩婴嬉水）": [
        dict(f="cma_284745.jpg", out="ref-yingxi-ke.jpg", acc="2017.19",
             mus="克利夫兰艺术博物馆", lic="Open Access CC0",
             url="https://www.clevelandart.org/art/2017.19",
             cap="青白瓷刻婴戏缠枝花卉纹斗笠碗（俯视可见内壁刻饰），中国宋代（960–1279）。刻刀木具刻成，婴戏与卷草花卉相间——与中和窑「攀枝婴戏」题材同源。"),
    ],
    "海水戏婴纹（攀枝婴戏纹）": [
        dict(f="met_full_76732.jpg", out="ref-yingxi-yin.jpg", acc="2011.201",
             mus="美国大都会艺术博物馆", lic="Open Access 公共领域（CC0）",
             url="https://www.metmuseum.org/art/collection/search/76732",
             cap="青白瓷内印双婴攀枝缠枝纹碗（俯视），12–13世纪，景德镇窑。内壁模印二童攀枝嬉戏、卷草环绕——与中和窑「海水戏婴／攀枝婴戏」构图同构。"),
    ],
    "缠枝卷叶纹": [
        dict(f="met_full_52068.jpg", out="ref-juanye-met.jpg", acc="15.29.17",
             mus="美国大都会艺术博物馆", lic="Open Access 公共领域（CC0）",
             url="https://www.metmuseum.org/art/collection/search/52068",
             cap="青白瓷刻缠枝卷叶纹碗（俯视），11世纪，景德镇窑。枝叶缠绕流动、篦状细线填充——与中和窑「缠枝卷叶 + 篦纹填充」技法一致。"),
        dict(f="cma_103701.jpg", out="ref-juanca-cma.jpg", acc="1921.644",
             mus="克利夫兰艺术博物馆", lic="Open Access CC0",
             url="https://www.clevelandart.org/art/1921.644",
             cap="青白瓷刻缠枝卷草纹盘（俯视），10–11世纪，宋代。卷草回环、一气呵成——缠枝类母题形态参照。"),
    ],
    "海水游鱼纹": [
        dict(f="cma_163079.jpg", out="ref-shuibo.jpg", acc="2003.88",
             mus="克利夫兰艺术博物馆", lic="Open Access CC0",
             url="https://www.clevelandart.org/art/2003.88",
             cap="青白釉刻水波纹云头形枕，10–11世纪，北宋江西。云头（如意）开光内刻篦划水波——水波（海水）纹形态参照（器为枕，非游鱼纹碗）。"),
    ],
    "缠枝莲纹 / 束莲纹": [
        dict(f="cma_448064.jpg", out="ref-lianban.jpg", acc="2020.173.1.a",
             mus="克利夫兰艺术博物馆", lic="Open Access CC0",
             url="https://www.clevelandart.org/art/2020.173.1.a",
             cap="青白瓷外刻莲瓣纹碗（银扣口），12–13世纪，南宋。外壁竖刻莲瓣双层——莲题材与莲瓣形器（中和窑六出花口碗同类）形态参照。"),
    ],
    "缠枝菊纹（席地缠枝菊纹）": [
        dict(f="met_full_48153.jpg", out="ref-kuikou.jpg", acc="23.208.2",
             mus="美国大都会艺术博物馆", lic="Open Access 公共领域（CC0）",
             url="https://www.metmuseum.org/art/collection/search/48153",
             cap="青白瓷葵口（花口）棱瓣碗，11–12世纪，景德镇窑。器作多出花瓣形——与广西博物馆藏中和窑「六出花口碗」器形同类，作器形形态参照。"),
    ],
}

BADGE = "真实参照图 · 同期同类型青白瓷 · 非中和窑本窑 · 开放授权"


def prep_images():
    os.makedirs(IMGDIR, exist_ok=True)
    made = []
    for name, lst in REFS.items():
        for r in lst:
            src = os.path.join(TMP, r["f"])
            dst = os.path.join(IMGDIR, r["out"])
            im = Image.open(src).convert("RGB")
            w, h = im.size
            if max(w, h) > 1400:
                s = 1400.0 / max(w, h)
                im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
            im.save(dst, "JPEG", quality=85, optimize=True)
            made.append((r["out"], os.path.getsize(dst)))
    return made


def ref_html(r):
    return (
        '<img class="gene-ref-img" src="../assets/img/genes-real/%s" alt="%s参照图" loading="lazy" />'
        '<div class="gene-ref-cap">%s〔%s 藏品号 %s，%s〕<a href="%s" target="_blank" rel="noopener">馆藏页 ↗</a></div>'
        % (r["out"], r["acc"], r["cap"], r["mus"], r["acc"], r["lic"], r["url"])
    )


def card(r):
    refs = REFS.get(r["name"]) or []
    link = ('<a class="gene-src-link" href="%s" target="_blank" rel="noopener">中和窑本窑纹样出处 ↗</a>' % r["src_url"]) \
        if r.get("src_url") else ""
    tags = "".join('<span class="gene-tag">%s</span>' % t for t in r["tags"])
    if refs:
        badge = '<div class="gene-ref-badge">%s</div>' % BADGE
        imgs = "".join(ref_html(x) for x in refs)
        imgblock = '<div class="gene-img-block">%s%s%s</div>' % (badge, imgs, link)
    else:
        imgblock = (
            '<div class="gene-img-block">'
            '<div class="gene-img-pending">纹样图样 · 待补充<span>中和窑本窑真品图受版权保护未获授权；无开放授权真图，宁缺毋滥、绝不 AI 凑数</span></div>'
            + link +
            '</div>'
        )
    return (
        '<div class="gene-card">'
        '%s'
        '<h3>%s</h3>'
        '<div class="gene-tags">%s</div>'
        '<dl class="gene-fields">'
        '<dt>纹样图案描述</dt><dd>%s</dd>'
        '<dt>文化寓意</dt><dd>%s</dd>'
        '<dt>器物年代</dt><dd>%s</dd>'
        '<dt>器物类型</dt><dd>%s</dd>'
        '<dt>权威来源</dt><dd>%s</dd>'
        '</dl>'
        '</div>' % (imgblock, r["name"], tags, r["desc"], r["meaning"], r["era"], r["dtype"], r["source"])
    )


def group(g):
    title, note, recs = g
    cards = "".join(card(r) for r in recs)
    return '<div class="gene-group"><h2>%s</h2><p class="gene-note">%s</p><div class="gene-grid">%s</div></div>' % (title, note, cards)


BANNER = ("<b>图样来源与合规说明</b>：本库纹样基因依据国内博物馆官网、全国重点文物保护单位档案、正式出版考古调查报告与报刊等权威公开资料文字著录。"
          "「图样」字段分两类：<b>① 真实参照图</b>——同期同类型宋代青白瓷文物的博物馆官方摄影原图，选自大都会艺术博物馆与克利夫兰艺术博物馆 Open Access 开放授权计划（CC0 公共领域），"
          "可合法嵌入与传播，每张均显著标注「形态参照 · 非中和窑本窑」，博物馆官方摄影未做任何内容修改；"
          "<b>② 待补充</b>——中和窑本窑真品图受版权保护暂未获馆藏授权（摩羯水波纹、席纹/珍珠纹/菱形纹衬底、莲池鹭鸶纹、年款模具等特色纹样，公开网络无任何可合法使用的真图），宁可留白，绝不凑数。"
          "<b>本库严禁任何形式的 AI 生成 / AI 重绘图像，亦不收录网络插画与艺术再创作图。</b>")

SUB_INTRO = ("<b>权威纹样著录 + 真实开放授权参照图</b>将摩羯纹、婴戏纹、海水纹、缠枝花卉、莲池鹭鸶等典型纹饰解构为母题单元；每条纹样依据博物馆馆藏说明、"
             "全国重点文物保护单位档案与正式出版调查报告文字著录，附可查证来源链接；可合法使用的同期同类型青白瓷真品原图（CC0 开放授权）作为「形态参照图」嵌入对应条目，"
             "中和窑本窑真品原图待取得馆藏授权后补入。")


def build():
    groups_html = "".join(group(g) for g in GROUPS)
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>中和瓷基因库 · 纹样基因 · 广西中和瓷纹样素材库与数字化平台</title>
  <link rel="stylesheet" href="../assets/css/style.css" />
</head>
<body>
  <main class="page-wrap">
    <div class="page-head">
      <h1>中和瓷基因库</h1>
      <p>为千年纹样建立"数字基因档案"——纹样基因 · 材料基因 · 工艺基因</p>
    </div>

    <section class="section" style="padding-top:0">
      <div class="section__title">
        <h2>三大子库</h2>
        <p>从纹饰、材料到装烧，对中和瓷进行全要素的结构化解构与编码</p>
      </div>
      <div class="container">
        <div class="cards">
          <div class="card">
            <div class="emblem">纹</div>
            <h3>纹样基因 <span class="gene-ok">· 已录入</span></h3>
            <p>%(INTRO)s</p>
          </div>
          <div class="card">
            <div class="emblem">土</div>
            <h3>材料基因 <span class="gene-pending">· 建设中</span></h3>
            <p><b>瓷土配方 + 微量元素</b>计划收录中和窑瓷土原料的化学配方数据与胎釉微量元素谱系，揭示其"胎质细腻洁白、白中泛青"的物质基础；以元素指纹支撑窑口判定与断代。相关数据待正式检测报告补充。</p>
          </div>
          <div class="card">
            <div class="emblem">窑</div>
            <h3>工艺基因 <span class="gene-pending">· 建设中</span></h3>
            <p><b>装烧方法 + 窑炉结构</b>结构化收录斜坡式龙窑的窑门、火膛、窑床、烟囱形制，以及一钵一器仰烧、南宋叠烧等装烧工艺；完整还原"昼则白烟蔽日，夜则红光冲天"的烧造体系。数据整理中。</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section__title">
        <h2>纹样基因目录</h2>
        <p>纹样著录依据公开发表的考古调查报告、博物馆馆藏说明与全国重点文物保护单位官方资料整理；「真实参照图」为博物馆 Open Access（CC0）开放授权原图，标注「形态参照 · 非中和窑本窑」；本窑真品原图待授权后补入（见文末「数据来源」）。</p>
      </div>
      <div class="container">
        <div class="gene-banner">%(BANNER)s</div>
        %(GROUPS)s
      </div>
    </section>

    <section class="section">
      <div class="section__title">
        <h2>数据来源</h2>
      </div>
      <div class="container">
        <div class="prose ref-list">
<p>〔1〕 广西文物保护与考古研究所、复旦大学文物与博物馆学系、上海城建职业学院、藤县博物馆 编著.《广西藤县中和窑址调查报告》. 上海古籍出版社, 2024年12月. ISBN 978-7-5732-1433-1.（最新田野调查报告，含「纹样装饰」专章）</p>
<p>〔2〕 《广西藤县宋代中和窑》. 广西地情资料（广西地方志·藤县）.（载纹样题材、衬底纹、工艺与窑址数据）</p>
<p>〔3〕 《浔江窑火 瓷美如花——藤县中和窑浅识》. 中国文物报, 2023-03-24.（载印花模具形制、莲池鹭鸶纹模、摩羯纹外销证据；人民日报客户端转载《曾与景德镇媲美的青白瓷器，为何再无踪迹？》）</p>
<p>〔4〕 广西壮族自治区博物馆 馆藏说明：宋青白釉席地缠枝纹花口碗（官网藏品页，1986年河池窖藏出土）；宋藤县中和窑摩羯水波纹印花瓷碗模及影青印花摩羯水波纹瓷碗（1964年中和窑址出土）；青白釉婴戏纹印花盏等。</p>
<p>〔5〕 中和窑址. 第七批全国重点文物保护单位. 国发〔2013〕13号，编号 7-0397-1-397.（官方公布窑址信息与纹样概述）</p>
<p>〔6〕 真实参照图：美国大都会艺术博物馆 Open Access（公共领域 CC0）——青白瓷内印双婴攀枝缠枝纹碗（藏品号 2011.201）、青白瓷刻缠枝卷叶纹碗（15.29.17）、青白瓷葵口棱瓣碗（23.208.2）；美国克利夫兰艺术博物馆 Open Access（CC0）——青白瓷刻婴戏缠枝花卉纹斗笠碗（2017.19）、青白瓷刻缠枝卷草纹盘（1921.644）、青白釉刻水波纹云头形枕（2003.88）、青白瓷外刻莲瓣纹碗（2020.173.1.a）。均为博物馆官方摄影原图，依 CC0 授权嵌入。</p>
          <p class="ip-note">合规说明：纹样文字全部依〔1〕–〔5〕公开正规资料著录；「真实参照图」全部为〔6〕所列两大博物馆 Open Access（CC0）授权的文物官方摄影原图，未做任何内容修改，并显著标注「形态参照 · 非中和窑本窑」，绝不冒充中和窑本窑藏品。未嵌入任何 AI 生成 / 重绘图像，未收录网络插画；中和窑本窑真品原图将在取得馆藏授权后补入对应记录。</p>
        </div>
      </div>
    </section>
  </main>

  <script src="../assets/js/common.js?v=20260919v37"></script>
  <script>window.PAGE_INFO = { path: '/pages/genes.html', title: '中和瓷基因库' };</script>
</body>
</html>
""" % {"INTRO": SUB_INTRO, "BANNER": BANNER, "GROUPS": groups_html}


CSS_ADD = """
/* --- 真实参照图（Open Access CC0）--- */
.gene-ref-img { width: 100%; height: auto; display: block; border-radius: 8px; background: #fbfaf6; border: 1px solid var(--line, #2a3f50); margin: 8px 0 4px; }
.gene-ref-badge { display: inline-block; margin-top: 2px; padding: 3px 12px; border-radius: 999px; border: 1px solid var(--gold, #d8b46a); color: var(--gold, #d8b46a); font-size: 12px; letter-spacing: 1px; }
.gene-ref-cap { font-size: 12px; color: var(--text-dim, #9fb0bd); line-height: 1.75; margin: 4px 0 10px; }
.gene-ref-cap a { color: var(--gold, #d8b46a); text-decoration: none; }
.gene-ref-cap a:hover { text-decoration: underline; }
"""


def append_css():
    p = os.path.join(ROOT, "public", "assets", "css", "style.css")
    s = open(p, encoding="utf-8").read()
    if "gene-ref-img" in s:
        print("css already patched")
        return
    with open(p, "a", encoding="utf-8") as f:
        f.write(CSS_ADD)
    print("css appended")


def ensure_utf8(path):
    b = open(path, "rb").read()
    try:
        b.decode("utf-8")
    except Exception:
        open(path, "wb").write(b.decode("gbk").encode("utf-8"))


if __name__ == "__main__":
    made = prep_images()
    for n, sz in made:
        print("img:", n, sz)
    append_css()
    out = os.path.join(ROOT, "public", "pages", "genes.html")
    html = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    ensure_utf8(out)
    print("written:", out, "bytes:", len(html.encode("utf-8")))
