# -*- coding: utf-8 -*-
# 展板截图：几何校正 + 裁边 + 高清输出
# 保持全部内容不变（标题/编号/主图/小图/线稿/红圈标注均保留），不重绘任何元素
import cv2
import glob
import os
import numpy as np

SRC = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-56-51-*.png"))
OUT = r"C:\Users\Administrator\WorkBuddy\陶艺\outputs\展板高清"
os.makedirs(OUT, exist_ok=True)


def crop_frame(img):
    """裁掉四周纯黑/纯白浏览器边，保留深青色展板及全部内容"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # 展板背景为深青色(灰度约20~35)，既非纯黑也非纯白
    mask = ((gray > 4) & (gray < 251)).astype(np.uint8)
    rows = np.where(mask.mean(axis=1) > 0.03)[0]
    cols = np.where(mask.mean(axis=0) > 0.03)[0]
    if len(rows) == 0 or len(cols) == 0:
        return img
    y1, y2 = rows[0], rows[-1] + 1
    x1, x2 = cols[0], cols[-1] + 1
    return img[y1:y2, x1:x2]


def detect_angle(gray):
    """霍夫直线检测展板边框倾斜角"""
    edges = cv2.Canny(gray, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=120,
                            minLineLength=180, maxLineGap=20)
    angles = []
    weights = []
    if lines is not None:
        for l in lines[:, 0]:
            x1, y1, x2, y2 = l
            length = np.hypot(x2 - x1, y2 - y1)
            a = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            while a >= 90:
                a -= 180
            while a < -90:
                a += 180
            if abs(a) < 12:
                angles.append(a)
                weights.append(length)
    if not angles:
        return 0.0
    angles = np.array(angles)
    weights = np.array(weights)
    order = np.argsort(angles)
    angles, weights = angles[order], weights[order]
    cum = np.cumsum(weights)
    return float(angles[np.searchsorted(cum, cum[-1] / 2)])


def rotate_bound(img, angle):
    h, w = img.shape[:2]
    c = (w / 2, h / 2)
    M = cv2.getRotationMatrix2D(c, angle, 1.0)
    cos, sin = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
    M[0, 2] += nw / 2 - c[0]
    M[1, 2] += nh / 2 - c[1]
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def upscale_sharpen(img, scale=2.0):
    """LANCZOS 放大 + 轻度 USM，保留自然质感，不过度锐化"""
    big = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.0)
    sharp = cv2.addWeighted(big, 1.35, blur, -0.35, 0)
    return sharp


for idx, path in enumerate(SRC, 1):
    im = cv2.imread(path)
    orig = im.shape[:2]
    im = crop_frame(im)
    cropped = im.shape[:2]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    ang = detect_angle(gray)
    if abs(ang) > 0.25:
        im = rotate_bound(im, ang)
        im = crop_frame(im)
    final = upscale_sharpen(im, 2.0)
    out = os.path.join(OUT, "board%d.png" % idx)
    # 输出目录含中文，cv2.imwrite 会静默失败，改用 imencode + 二进制写入
    ok, buf = cv2.imencode(".png", final)
    if ok:
        with open(out, "wb") as f:
            f.write(buf.tobytes())
    print("board%d %s -> %s angle=%.2f cropped=%s final=%s" %
          (idx, orig, cropped, ang, im.shape[:2], final.shape[:2]))
