# -*- coding: utf-8 -*-
# spec_hd_v6.py: 标本4 (spec4-a/b/c/d) 去白边 + 高清增强（更强锐化）
import os, sys
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np

BASE = r"C:\Users\Administrator\WorkBuddy\陶艺"
IMG = os.path.join(BASE, "public", "assets", "images")
OUT_LOG = os.path.join(BASE, "scripts", "v6_log.txt")

def is_blank_line(v, mean_t=170, frac=0.60, std_t=30):
    return v.mean() > mean_t and (v > mean_t).mean() >= frac and v.std() < std_t

def crop_edges(arr, limit=10):
    g = arr.mean(axis=2)
    h, w = g.shape
    cuts = {"top": 0, "bottom": 0, "left": 0, "right": 0}
    for i in range(min(limit, h // 4)):
        if is_blank_line(g[i]): cuts["top"] += 1
        else: break
    for i in range(min(limit, h // 4)):
        if is_blank_line(g[h - 1 - i]): cuts["bottom"] += 1
        else: break
    for i in range(min(limit, w // 4)):
        if is_blank_line(g[:, i]): cuts["left"] += 1
        else: break
    for i in range(min(limit, w // 4)):
        if is_blank_line(g[:, w - 1 - i]): cuts["right"] += 1
        else: break
    return cuts

def process(name):
    p = os.path.join(IMG, name + ".jpg")
    im = Image.open(p).convert("RGB")
    arr = np.asarray(im).astype(float)
    cuts = crop_edges(arr)
    t, b, l, r = cuts["top"], cuts["bottom"], cuts["left"], cuts["right"]
    w0, h0 = im.size
    im2 = im.crop((l, t, w0 - r, h0 - b))
    # 高清增强: 2x LANCZOS 放大 + 两轮 UnsharpMask + 轻微对比
    w1, h1 = im2.size
    im3 = im2.resize((w1 * 2, h1 * 2), Image.LANCZOS)
    im3 = im3.filter(ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=2))
    im3 = im3.filter(ImageFilter.UnsharpMask(radius=0.8, percent=80, threshold=2))
    im3 = ImageEnhance.Contrast(im3).enhance(1.06)
    out = p  # 覆盖原图
    im3.save(out, quality=94, subsampling=0)
    return "%s: crop t%d b%d l%d r%d  %dx%d -> %dx%d" % (name, t, b, l, r, w0, h0, im3.size[0], im3.size[1])

if __name__ == "__main__":
    names = sys.argv[1:] or ["spec4-a", "spec4-b", "spec4-c", "spec4-d"]
    lines = []
    for n in names:
        try:
            lines.append(process(n))
        except Exception as e:
            lines.append("%s: ERROR %s" % (n, e))
    with open(OUT_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
