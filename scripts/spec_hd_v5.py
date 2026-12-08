# -*- coding: utf-8 -*-
"""标本图白边裁剪 + 高清增强（v5-lite：只裁亮色均匀边条，不做透视校正）
处理对象：public/assets/images/spec1-4-*.jpg 共 16 张（a=主图 b=口部 c=底足；跳过 d=线稿）
白边判定：从四边向内，整行/列中 ≥78% 像素亮度>190 且标准差<24 视为白/浅灰边条；
          每边最多裁 18%，避免裁掉器物背景。
增强：2x LANCZOS 放大 + 轻度 USM(percent=110, radius=1.5)。
"""
import os, shutil
from PIL import Image, ImageFilter
import numpy as np

ROOT = r'C:\Users\Administrator\WorkBuddy\陶艺'
IMG = os.path.join(ROOT, 'public', 'assets', 'images')
BAK = os.path.join(ROOT, '.workbuddy', 'backup', 'specimens-20261208-pre-hd')
OUT = os.path.join(ROOT, 'outputs', 'specimens_v5_preview')

os.makedirs(BAK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# 备份
for f in os.listdir(IMG):
    if f.startswith(('spec1','spec2','spec3','spec4')) and f.endswith('.jpg'):
        shutil.copy2(os.path.join(IMG, f), os.path.join(BAK, f))
print('backup done ->', BAK)

def is_blank_line(arr, mean_th=170, ratio=0.60, std_th=30):
    # arr: (N,3) 一行或一列的像素；亮且相对均匀的扫描边条
    g = arr.mean(axis=1)
    return (g > mean_th).mean() >= ratio and g.std() < std_th

def crop_blank_borders(im, max_px=6):
    arr = np.asarray(im.convert('RGB'))
    h, w = arr.shape[:2]
    top = 0
    while top < max_px and is_blank_line(arr[top]): top += 1
    bot = 0
    while bot < max_px and is_blank_line(arr[h-1-bot]): bot += 1
    left = 0
    while left < max_px and is_blank_line(arr[:, left]): left += 1
    right = 0
    while right < max_px and is_blank_line(arr[:, w-1-right]): right += 1
    if top or bot or left or right:
        arr = arr[top:h-bot, left:w-right]
    return Image.fromarray(arr), (top, bot, left, right)

def enhance(im, target_w=1400):
    w, h = im.size
    scale = max(1.0, min(2.0, target_w / w))
    if scale > 1.01:
        im = im.resize((int(w*scale), int(h*scale)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=110, threshold=2))
    return im

report = []
targets = [f'spec{i}-{j}.jpg' for i in range(1,5) for j in 'abc']
for f in targets:
    src = os.path.join(IMG, f)
    im = Image.open(src)
    orig_size = im.size
    im2, cuts = crop_blank_borders(im)
    im3 = enhance(im2)
    buf = os.path.join(OUT, f.replace('.jpg', '_new.jpg'))
    im3.convert('RGB').save(buf, quality=93)
    report.append((f, orig_size, im2.size, im3.size, cuts))
    print(f, orig_size, '->crop', im2.size, cuts, '->out', im3.size)

# 预览对比图（每张：原图 | 处理后）
from PIL import ImageDraw
cols = []
for f, *_ in report:
    a = Image.open(os.path.join(IMG, f)).convert('RGB')
    b = Image.open(os.path.join(OUT, f.replace('.jpg','_new.jpg'))).convert('RGB')
    H = 300
    a = a.resize((int(a.width*H/a.height), H)); b = b.resize((int(b.width*H/b.height), H))
    row = Image.new('RGB', (a.width + b.width + 12, H+22), (18,24,32))
    row.paste(a, (0, 22)); row.paste(b, (a.width+12, 22))
    d = ImageDraw.Draw(row)
    d.text((4,4), f+'  before/after', fill=(240,196,69))
    cols.append(row)
W = max(r.width for r in cols); Hs = sum(r.height for r in cols)
sheet = Image.new('RGB', (W, Hs), (18,24,32))
y = 0
for r in cols: sheet.paste(r, (0, y)); y += r.height
sheet.save(os.path.join(OUT, 'compare_sheet.jpg'), quality=88)
print('preview ->', os.path.join(OUT, 'compare_sheet.jpg'))
