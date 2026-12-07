# -*- coding: utf-8 -*-
# 标本展示页内容替换：按用户提供的 7 张书页截图（C56 重复，合并为 6 个标本）
from PIL import Image
import glob
import io
import os
import shutil

root = r"C:\Users\Administrator\WorkBuddy\陶艺"
srcs = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-31-31-*.jpg"))
images = os.path.join(root, "public", "assets", "images")
backup = os.path.join(root, ".workbuddy", "backup", "specimens-original")
os.makedirs(backup, exist_ok=True)

boxes = {
    1: [(100, 390, 900, 960), (940, 390, 1800, 980), (100, 990, 900, 1530), (1100, 1050, 1750, 1520)],
    2: [(100, 280, 970, 880), (1000, 320, 1830, 890), (100, 900, 970, 1500), (1200, 900, 1650, 1450)],
    3: [(130, 320, 890, 870), (910, 300, 1730, 880), (130, 890, 890, 1490), (1180, 940, 1520, 1470)],
    4: [(40, 300, 950, 1000), (960, 310, 1860, 1000), (40, 1010, 950, 1680), (1180, 1010, 1580, 1560)],
    5: [(80, 400, 950, 1020), (960, 400, 1880, 1040), (80, 1040, 950, 1700), (1180, 1050, 1650, 1700)],
    6: [(80, 310, 950, 890), (960, 310, 1840, 890), (80, 900, 950, 1490), (1150, 900, 1650, 1540)],
}

# 1) 备份原图并裁切保存
for n in range(1, 7):
    for suf in "abcd":
        old = os.path.join(images, "spec%d-%s.jpg" % (n, suf))
        if os.path.exists(old):
            shutil.copy2(old, os.path.join(backup, os.path.basename(old)))
    im = Image.open(srcs[n - 1]).convert("RGB")
    for suf, box in zip("abcd", boxes[n]):
        im.crop(box).save(os.path.join(images, "spec%d-%s.jpg" % (n, suf)), quality=90)
    print("images spec%d done" % n)

# 2) 标本数据
specs = [
    dict(n=1, no="图 3-159 · 标本 C56", title="内壁饰缠枝花卉纹碗（残）",
         desc="标本 C56。口部已残，腹壁弧形下收，矮圈足。足壁外壁略下收，内壁下张。灰白胎。釉面莹润，青白釉略泛黄色，釉面有土锈斑痕，内外满釉，外底不施釉。内壁饰缠枝花卉纹。底径 5.3、残高 2.3 厘米。",
         tags=["缠枝花卉纹", "青白釉", "残器", "底径 5.3 残高 2.3 cm"],
         caps=["口视 · 口部已残", "内壁 · 缠枝花卉纹", "底足 · 矮圈足", "纹样线图 · 缠枝花卉纹（比例 4 cm）"]),
    dict(n=2, no="图 3-151 · 标本 C54", title="内壁饰缠枝菊花纹碗",
         desc="标本 C54。侈口，尖唇，微卷沿，浅腹，腹壁弧形下收至底，平底，矮圈足。灰白胎，青釉，内外满釉，外底不施釉。内壁饰以折线为底纹的缠枝菊花纹。口径 12.4、底径 3.9、通高 3 厘米。",
         tags=["缠枝菊花纹", "青釉", "折线底纹", "口径 12.4 底径 3.9 通高 3 cm"],
         caps=["口视 · 侈口微卷沿", "内壁 · 缠枝菊花纹", "底足 · 矮圈足", "纹样线图 · 缠枝菊花纹（比例 4 cm）"]),
    dict(n=3, no="图 3-34 · 标本 01373-0100579", title="内壁饰模印纹碗（青白釉）",
         desc="标本 01373-0100579。敞口，圆唇，腹壁斜直，矮圈足。胎体细密坚致，灰白胎。釉面莹润，玻璃质感较强，釉呈青白色，内施满釉，外施釉至下腹。内壁饰模印纹。底足有垫烧痕。口径 10.5、底径 4.2、通高 3.3 厘米。",
         tags=["模印纹", "青白釉", "垫烧痕", "口径 10.5 底径 4.2 通高 3.3 cm"],
         caps=["口视 · 腹壁斜直", "内壁 · 模印纹", "底足 · 垫烧痕", "纹样线图 · 模印纹（比例 4 cm）"]),
    dict(n=4, no="图 3-68 · 标本 00308-0100078", title="内壁饰缠枝花卉纹碗（深弧腹）",
         desc="标本 00308-0100078。敞口，圆唇，深弧腹，矮圈足。胎体细密坚致，灰白胎。青白釉，釉面莹润，内满釉，外施釉至近圈足处。内壁饰缠枝花卉纹。口径 15.2、底径 5.3、通高 6.4 厘米。",
         tags=["缠枝花卉纹", "青白釉", "深弧腹", "口径 15.2 底径 5.3 通高 6.4 cm"],
         caps=["口视 · 深弧腹", "内壁 · 缠枝花卉纹", "底足 · 矮圈足", "纹样线图 · 缠枝花卉纹（比例 4 cm）"]),
    dict(n=5, no="图 3-153 · 标本 00318-0100088", title="五花口缠枝花卉纹碗",
         desc="标本 00318-0100088。敞口，口沿作五花口，不出筋，圆唇，浅弧腹，矮圈足，足外壁微下收，足内壁下张。灰白胎。青白釉，积釉处呈湖绿色，釉面有土锈斑痕，内外满釉，外底不施釉。内底饰缠枝花卉纹。口径 16、底径 4.3、通高 3.8 厘米。",
         tags=["五花口", "缠枝花卉纹", "湖绿色积釉", "口径 16 底径 4.3 通高 3.8 cm"],
         caps=["口视 · 五花口", "内底 · 缠枝花卉纹", "底足 · 矮圈足", "纹样线图 · 缠枝花卉纹（比例 4 cm）"]),
    dict(n=6, no="图 3-260 · 标本 01164-0100479", title="缠枝花卉纹印模（蘑菇状）",
         desc="标本 01164-0100479。印模。蘑菇状，上部伞状，下有圆柱状把手。伞顶面有缠枝花卉纹。瓷质。伞直径 16、底径 5、通高 8.4 厘米。",
         tags=["印模", "缠枝花卉纹", "蘑菇状", "伞径 16 底径 5 通高 8.4 cm"],
         caps=["侧视 · 蘑菇状", "伞顶 · 缠枝花卉纹", "底视 · 圆柱状把手", "纹样线图 · 缠枝花卉纹（比例 4 cm）"]),
]

def block(sp):
    n = sp["n"]
    taghtml = "".join("<span>%s</span>" % t for t in sp["tags"])
    return """    <!-- ============ 标本 {n}：{no} ============ -->
    <section class="spec-block">
      <div class="spec-head">
        <span class="spec-no">{no}</span>
        <h3>{title}</h3>
      </div>
      <div class="spec-grid">
        <figure class="spec-main">
          <img src="../assets/images/spec{n}-b.jpg?v=20261207" alt="{title} 内底视" />
          <figcaption>{cap1}</figcaption>
        </figure>
        <figure>
          <img src="../assets/images/spec{n}-a.jpg?v=20261207" alt="{title} 口视" />
          <figcaption>{cap0}</figcaption>
        </figure>
        <figure>
          <img src="../assets/images/spec{n}-c.jpg?v=20261207" alt="{title} 底足" />
          <figcaption>{cap2}</figcaption>
        </figure>
        <figure class="spec-line">
          <img src="../assets/images/spec{n}-d.jpg?v=20261207" alt="{title} 纹样线图" />
          <figcaption>{cap3}</figcaption>
        </figure>
      </div>
      <p class="spec-desc">{desc}</p>
      <div class="spec-tags">{tags}</div>
    </section>
""".format(n=n, no=sp["no"], title=sp["title"], desc=sp["desc"], tags=taghtml,
           cap0=sp["caps"][0], cap1=sp["caps"][1], cap2=sp["caps"][2], cap3=sp["caps"][3])

new_blocks = "\n".join(block(sp) for sp in specs)

# 3) 替换 HTML 中的标本区（保留页头、相关馆藏参考与脚本不变）
html_path = os.path.join(root, "public", "pages", "specimen.html")
with io.open(html_path, "r", encoding="utf-8") as f:
    s = f.read()
shutil.copy2(html_path, os.path.join(backup, "specimen.html"))

start = s.index("    <!-- ============ 标本 1：")
end = s.index("    <!-- ============ 相关馆藏参考 ============ -->")
s = s[:start] + new_blocks + "\n" + s[end:]
with io.open(html_path, "w", encoding="utf-8", newline="") as f:
    f.write(s)
print("specimen.html updated, blocks=%d" % len(specs))
