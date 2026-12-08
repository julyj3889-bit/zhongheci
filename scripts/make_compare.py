# -*- coding: utf-8 -*-
# 生成标本图片处理前后对比图
from PIL import Image, ImageDraw
import os

root = r"C:\Users\Administrator\WorkBuddy\陶艺"
old = os.path.join(root, ".workbuddy", "backup", "specimens-before-reprocess")
new = os.path.join(root, "public", "assets", "images")
pairs = ["spec1-c.jpg", "spec4-a.jpg", "spec5-a.jpg", "spec3-d.jpg"]

W, H = 420, 320
canvas = Image.new("RGB", (W * 2, H * len(pairs) + 40), "white")
d = ImageDraw.Draw(canvas)
d.text((10, 10), "BEFORE (left)   vs   AFTER (right)", fill="black")

for i, fn in enumerate(pairs):
    for col, base in enumerate([old, new]):
        im = Image.open(os.path.join(base, fn)).convert("RGB")
        im.thumbnail((W - 12, H - 12))
        x = col * W + (W - im.width) // 2
        y = 40 + i * H + (H - im.height) // 2
        canvas.paste(im, (x, y))
    d.text((12, 42 + i * H), fn, fill=(200, 0, 0))

os.makedirs(os.path.join(root, "outputs"), exist_ok=True)
out = os.path.join(root, "outputs", "标本图片处理前后对比.jpg")
canvas.save(out, quality=90)
print(out)
