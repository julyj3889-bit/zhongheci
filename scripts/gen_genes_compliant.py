# -*- coding: utf-8 -*-
"""生成合规版「中和瓷基因库·纹样基因」页面（A/B 两站共用同一内容）。
硬性约束：全部纹样依权威公开资料文字著录；不嵌入任何 AI 生成/重绘图，
亦不嵌入未获授权的馆藏原图；图样字段以「待补充·需获取馆藏授权原图」呈现，
并附可查证来源链接（一键跳转真实原图所在馆藏/文献页）。
"""
import os

GXM = "https://www.gxmuseum.cn/Collection/ExcellentCol/0ce9c44a64b06855672c466c92d425c1"  # 广西博物馆·宋青白釉席地缠枝纹花口碗
WENWU = "http://wenwuchina.com/a/169/88329.html"  # 中国文物网·中和窑（含真实文物照片：缠枝菊碗/婴戏盏等）
MOJUE = "https://baike.baidu.com/item/%E8%97%A4%E5%8E%BF%E4%B8%AD%E5%92%8C%E7%AA%91%E6%91%A9%E7%BE%AF%E6%B0%B4%E6%B3%A2%E7%BA%B9%E5%8D%B0%E8%8A%B1%E7%93%B7%E7%A2%97%E6%A8%A1/55562047"  # 广西博物馆藏·摩羯水波纹碗模

# 每条基因：name, tags, src_url, desc, meaning, era, dtype, source
GROUPS = [
    ("缠枝花卉类（主纹，最流行）", "中和窑装饰以印花为主，题材以缠枝花卉最流行，常见菊花、牡丹、芙蓉、莲。〔2〕〔5〕", [
        dict(name="缠枝菊纹（席地缠枝菊纹）", tags=["植物花卉", "印花主纹"],
             src_url=GXM,
             desc="碗内壁满饰阳纹印花缠枝菊，花枝缠绕、菊朵点缀；广西博物馆藏六出花口碗即「席地缠枝菊花纹」，纹饰清晰、构图严谨。",
             meaning="菊清雅高洁、寓意长寿隐逸；缠枝寓意生生不息、连绵不断。",
             era="宋代", dtype="青白釉（影青）印花碗（花口/葵口）",
             source="广西壮族自治区博物馆藏「宋青白釉席地缠枝纹花口碗」，1986年广西河池县长老乡古马村背古马山窖藏出土；广西博物馆官网藏品页〔4〕；亦见《广西博物馆藏古陶瓷精粹》。"),
        dict(name="缠枝牡丹纹", tags=["植物花卉", "印花主纹"],
             src_url=WENWU,
             desc="缠枝牡丹，花叶缠绕，为中和窑缠枝花卉主流题材之一，多见于碗、盘内壁。",
             meaning="牡丹象征富贵荣华；缠枝寓意连绵不断。",
             era="宋代", dtype="青白釉印花碗/盘",
             source="中和窑址出土标本及印花模具纹饰著录（缠枝牡丹为常见纹饰）；《广西藤县中和窑址调查报告》〔1〕；第七批全国重点文物保护单位档案（编号 7-0397-1-397）〔5〕。"),
        dict(name="缠枝芙蓉纹", tags=["植物花卉", "印花主纹"],
             src_url=WENWU,
             desc="缠枝芙蓉（木芙蓉/荷花）花叶缠绕，富地方民间生活气息。",
             meaning="芙蓉清丽，寓荣华、纯洁。",
             era="宋代", dtype="青白釉印花器",
             source="中和窑址装饰题材著录「缠枝花卉……主要是菊花、牡丹、芙蓉、莲」〔5〕；《调查报告》〔1〕。"),
        dict(name="缠枝莲纹 / 束莲纹", tags=["植物花卉", "印花主纹"],
             src_url=WENWU,
             desc="莲花或束莲（一把莲）式样，多作碗心或内壁主纹，与缠枝题材共见。",
             meaning="莲出淤泥而不染，寓清净；束莲谐「连」，寓连生贵子、廉洁。",
             era="宋代", dtype="青白釉印花碗/盏",
             source="中和窑址装饰题材「束莲、莲」著录〔5〕；《调查报告》〔1〕。"),
        dict(name="折枝花卉纹", tags=["植物花卉", "印花/刻划花"],
             src_url=WENWU,
             desc="折枝式单独花卉（不缠绕，单枝折下），或作边饰或主纹，与缠枝并列的常见母题。",
             meaning="折枝清雅，富文人意趣。",
             era="宋代", dtype="青白釉印花/刻划花器",
             source="中和窑址纹饰著录「折枝花卉」〔5〕；《调查报告》〔1〕。"),
        dict(name="缠枝卷叶纹", tags=["植物", "印花辅助"],
             src_url=WENWU,
             desc="缠枝与卷叶组合，叶卷曲流动，常作承接主花的辅助缠枝母题。",
             meaning="枝叶缠绕，寓生生不息。",
             era="宋代", dtype="青白釉印花器",
             source="中和窑址纹饰著录「缠枝卷叶」〔5〕；《调查报告》〔1〕。"),
    ]),
    ("衬底 / 辅助纹（中和窑独有地方特色）", "中和窑常以席纹、珍珠纹、菱形纹等作满器衬底，其上再印缠枝花卉或海兽纹，此法为他处少见、被视为窑场独有风格。〔3〕〔5〕", [
        dict(name="席纹衬底", tags=["衬底纹", "独有风格"],
             src_url=WENWU,
             desc="满器内壁先施席纹（编织肌理）作衬底，其上再印缠枝花卉纹，烘托主纹、显地方色彩。",
             meaning="席纹取自编织肌理，朴素民间气息。",
             era="宋代", dtype="青白釉印花碗（内底满饰）",
             source="中和窑址「以席纹、菱形纹为衬底纹为其独有」〔5〕；中国文物报载衬底托衬缠枝花卉〔3〕；《调查报告》〔1〕。"),
        dict(name="珍珠纹衬底", tags=["衬底纹", "独有风格"],
             src_url=WENWU,
             desc="以细密珍珠地（联珠纹）为地，再饰缠枝花卉或缠枝蝶叶纹。",
             meaning="珠饰繁密，富丽。",
             era="宋代", dtype="青白釉印花器",
             source="文献著录中和窑「以席纹、珍珠纹、菱形锦纹托衬缠枝花卉纹或缠枝蝶叶纹」〔3〕；《调查报告》〔1〕。"),
        dict(name="菱形纹 / 菱形锦纹衬底", tags=["衬底纹", "独有风格"],
             src_url=WENWU,
             desc="菱形锦纹为地，托衬主纹；中和窑独有衬底之一。",
             meaning="几何锦地，规整严谨。",
             era="宋代", dtype="青白釉印花器",
             source="中和窑址「以席纹、菱形纹为衬底纹为其独有」〔5〕；中国文物报〔3〕；《调查报告》〔1〕。"),
    ]),
    ("海水 · 鱼藻 · 瑞兽类", "海水题材与鱼、海兽结合，是中和窑极富特色的一类；摩羯纹随佛教传入，为广西与中原及海外文化交流之证。〔2〕〔3〕〔4〕", [
        dict(name="海水游鱼纹", tags=["海水", "鱼藻"],
             src_url=WENWU,
             desc="海水波涛之中游鱼，鱼水嬉戏，题材取自生活，富有民间意趣。",
             meaning="鱼谐「余」，寓年年有余；水波生生不息。",
             era="宋代", dtype="青白釉印花碗/盘",
             source="中和窑址及出土标本纹饰著录「海水游鱼」〔2〕〔5〕；《调查报告》〔1〕。"),
        dict(name="海水摩羯纹（摩羯水波纹）", tags=["海水", "瑞兽", "罕见"],
             src_url=MOJUE,
             desc="碗内壁印摩羯戏水于水波之中：摩羯为带翼龙首鱼身异兽，周饰水波纹；印模阴刻、瓷碗阳文。广西博物馆藏「影青印花摩羯水波纹瓷碗」（碗心印团菊、内壁印摩羯水波纹）即此式。",
             meaning="摩羯源自印度神话（鱼龙），寓祥瑞、镇水、辟邪；水波生生不息。其出现佐证广西与中原及海外文化交流。",
             era="宋代", dtype="青白釉印花碗 / 印花碗模（蘑菇形）",
             source="广西壮族自治区博物馆藏「宋藤县中和窑摩羯水波纹印花瓷碗模」（高6.4cm、直径13cm、柄长4.5cm）及同纹瓷碗（口径13cm、底径3.7cm、高4.1cm），1964年藤县中和窑址出土〔4〕；《广西博物馆藏古陶瓷精粹》；《调查报告》〔1〕。注：摩羯纹在广西青白瓷中少见，为中和窑特色与创新。"),
        dict(name="海水戏婴纹（攀枝婴戏纹）", tags=["海水", "人物"],
             src_url=WENWU,
             desc="婴戏与海水/缠枝结合，孩童攀枝或戏水，线条生动、富生活气息；广西博物馆藏有「青白釉婴戏纹印花盏」。",
             meaning="婴戏寓人丁兴旺、多子多福、生活安乐。",
             era="宋代", dtype="青白釉印花碗/盏",
             source="中和窑址纹饰著录「海水戏婴、攀枝婴戏」〔5〕；广西博物馆藏婴戏纹印花盏（见中国文物网实拍图）〔4〕；《调查报告》〔1〕。"),
    ]),
    ("婴戏纹（人物题材代表）", "孩婴嬉水是中和窑人物题材的代表，多见于印花盏、碗。〔2〕〔4〕", [
        dict(name="攀枝婴戏纹（孩婴嬉水）", tags=["人物", "印花"],
             src_url=WENWU,
             desc="孩童攀枝或戏水，构图生动、富民间生活气息；广西博物馆藏「青白釉婴戏纹印花盏」即典型。",
             meaning="婴戏寓人丁兴旺、多子多福、生活安乐。",
             era="宋代", dtype="青白釉印花盏/碗",
             source="广西壮族自治区博物馆馆藏（青白釉婴戏纹印花盏，见中国文物网实拍图）〔4〕；中和窑址国保档案〔5〕；《调查报告》〔1〕。"),
    ]),
    ("飞禽类", "飞禽与流云、莲池组合，多见于印花模具与器壁；带年款模具为断代关键物证。〔2〕〔3〕〔5〕", [
        dict(name="飞禽纹（流云飞禽）", tags=["飞禽", "印花"],
             src_url=WENWU,
             desc="飞鸟穿云或栖于花间，线条细密流畅，取飞禽、流云之姿。",
             meaning="飞禽迎祥、自由；云纹流动。",
             era="宋代", dtype="青白釉印花器",
             source="中和窑址纹饰著录「飞禽、流云飞禽」〔5〕；《调查报告》〔1〕。"),
        dict(name="莲池鹭鸶纹", tags=["飞禽", "印花模"],
             src_url=WENWU,
             desc="莲池中有鹭鸶，莲叶水草环绕；见于蘑菇状印花盏模。人民日报载中和窑出土「保存完好的蘑菇状莲池鹭鸶纹盏模，印背刻『嘉熙二年戊戌岁春季龙念叁造』」。",
             meaning="鹭鸶莲池谐「一路连科」，寓科举连中、仕途顺遂。",
             era="宋代（南宋嘉熙二年，1238）", dtype="印花盏模（蘑菇形）",
             source="人民日报《曾与景德镇媲美的青白瓷器，为何再无踪迹？》载莲池鹭鸶纹盏模及嘉熙二年款〔3〕；《调查报告》〔1〕。"),
        dict(name="飞鸟花卉纹（嘉熙二年款模具主题）", tags=["飞禽", "印花模"],
             src_url=WENWU,
             desc="飞鸟与花卉组合的印花模具纹样，模具背面刻年款。",
             meaning="花鸟相映，祥和。",
             era="宋代（南宋嘉熙二年，1238）", dtype="印花模具（飞鸟花卉印花模具）",
             source="中和窑址出土「飞鸟花卉印花模具，背面刻『嘉熙二年戊戌岁春季（李）念龙参造』年款」〔5〕；《调查报告》〔1〕。注：著录对工匠署名有异文（念龙/龙念叁），以原物为准。"),
    ]),
    ("文字年款（断代基因）", "带年款的印花模具是判定窑址烧造年代的关键标尺；与出土宋钱互证。〔1〕〔3〕〔5〕", [
        dict(name="「嘉熙二年戊戌岁春（李）念龙参造」款", tags=["年款", "断代"],
             src_url=WENWU,
             desc="飞鸟花卉印花模印背年款，「嘉熙二年」即南宋理宗 1238 年，为窑址断代重要物证；工匠署名见著录异文。",
             meaning="年款标记窑工与纪年，具史料价值。",
             era="南宋嘉熙二年（1238）", dtype="印花盏模（背刻款）",
             source="中和窑址出土带款模具（另有一件刻「宣和四年」款）〔5〕；人民日报〔3〕；《调查报告》〔1〕。"),
        dict(name="「宣和四年」款", tags=["年款", "断代"],
             src_url=WENWU,
             desc="印花模具年款，「宣和四年」约 1122 年（北宋徽宗）；与出土铜钱（咸平、元丰、元祐）共同将烧造年代指向北宋中后期至南宋。",
             meaning="纪年标记，断代标尺。",
             era="北宋宣和四年（1122）", dtype="印花模具",
             source="中和窑址出土，一枚模具刻「宣和四年」字样〔5〕；《调查报告》〔1〕。"),
    ]),
]

BANNER = ("本库纹样基因依据国内博物馆官网、全国重点文物保护单位档案、正式出版考古调查报告与报刊等权威公开资料整理。"
          "受版权与馆藏授权限制，公开网络暂无可合法直接嵌入的中和瓷文物原图开放授权文件；故每条纹样「图样」字段暂以文字著录 + 可查证来源链接呈现，"
          "真实文物原图待获得馆藏授权后补入。<b>本库严禁任何形式的 AI 生成 / AI 重绘图像，亦不收录网络插画与艺术再创作图。</b>")


def card(r):
    link = ('<a class="gene-src-link" href="%s" target="_blank" rel="noopener">查看真实原图 / 来源 ↗</a>' % r["src_url"]) \
        if r.get("src_url") else ""
    tags = "".join('<span class="gene-tag">%s</span>' % t for t in r["tags"])
    return (
        '<div class="gene-card">'
        '<div class="gene-img-block">'
        '<div class="gene-img-pending">纹样图样 · 待补充<span>需获取馆藏授权原图（真实文物原图）</span></div>'
        + link +
        '</div>'
        '<h3>%s</h3>'
        '<div class="gene-tags">%s</div>'
        '<dl class="gene-fields">'
        '<dt>纹样图案描述</dt><dd>%s</dd>'
        '<dt>文化寓意</dt><dd>%s</dd>'
        '<dt>器物年代</dt><dd>%s</dd>'
        '<dt>器物类型</dt><dd>%s</dd>'
        '<dt>权威来源</dt><dd>%s</dd>'
        '</dl>'
        '</div>' % (r["name"], tags, r["desc"], r["meaning"], r["era"], r["dtype"], r["source"])
    )


def group(g):
    title, note, recs = g
    cards = "".join(card(r) for r in recs)
    return '<div class="gene-group"><h2>%s</h2><p class="gene-note">%s</p><div class="gene-grid">%s</div></div>' % (title, note, cards)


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
            <p><b>权威纹样著录 + 可查证来源</b>将摩羯纹、婴戏纹、海水纹、缠枝花卉、莲池鹭鸶等典型纹饰解构为母题单元；每条纹样依据博物馆馆藏说明、全国重点文物保护单位档案与正式出版调查报告文字著录，附可查证来源链接。真实文物原图待获得馆藏授权后补入。</p>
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
        <p>以下纹样均依据公开发表的考古发掘 / 调查报告、博物馆馆藏说明与全国重点文物保护单位官方资料整理；每条标注出处编号（见文末「数据来源」）。</p>
      </div>
      <div class="container">
        <div class="gene-banner">%s</div>
        %s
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
          <p class="ip-note">合规说明：本页纹样全部依上述公开、正规资料文字著录，未引入任何 AI 生成 / 重绘图像，亦未嵌入未获授权的馆藏原图；个别标本具体馆藏编号以馆方公布为准，公开资料未载明之处标注「待考」。真实文物原图将在取得馆藏授权后补入对应记录。</p>
        </div>
      </div>
    </section>
  </main>

  <script src="../assets/js/common.js?v=20260919v36"></script>
  <script>window.PAGE_INFO = { path: '/pages/genes.html', title: '中和瓷基因库' };</script>
</body>
</html>
""" % (BANNER, groups_html)


def ensure_utf8(path):
    b = open(path, "rb").read()
    try:
        b.decode("utf-8")
    except Exception:
        open(path, "wb").write(b.decode("gbk").encode("utf-8"))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    out = os.path.join(root, "public", "pages", "genes.html")
    html = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    ensure_utf8(out)
    print("written:", out, "bytes:", len(html))
