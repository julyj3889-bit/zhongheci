# -*- coding: utf-8 -*-
# 展板截图 v2：去红圈标注 + 整体扶正 + 裁边 + 高清输出
# 保持全部展板内容不变，不新增/删除/重绘展板元素
import cv2
import glob
import os
import numpy as np

SRC = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-56-51-*.png"))
OUT = r"C:\Users\Administrator\WorkBuddy\陶艺\outputs\展板高清v2"
PREV = r"C:\Users\Administrator\WorkBuddy\陶艺\outputs\展板预览v2"
os.makedirs(OUT, exist_ok=True)
os.makedirs(PREV, exist_ok=True)


def imwrite(path, img, ext=".png"):
    ok, buf = cv2.imencode(ext, img)
    if ok:
        with open(path, "wb") as f:
            f.write(buf.tobytes())


def remove_red(im):
    """去除红色圈注：宽松颜色掩膜 + 膨胀 + 两次修复 + 局部中值去噪"""
    b, g, r = cv2.split(im)
    ri, gi, bi = r.astype(np.int16), g.astype(np.int16), b.astype(np.int16)
    # 严格红色阈值：g 必须明显低于 r（金色文字 g 较高，被排除）
    # 额外排除金色/黄色标签底（其 b 分量很低但 r-g 较小，用更严的红色纯度约束）
    mask = ((ri - gi > 90) & (ri - bi > 90) & (r > 130) & (g < 90) & (b < 90)).astype(np.uint8) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    out = cv2.inpaint(im, mask, 5, cv2.INPAINT_TELEA)
    # 判定红圈像素的邻域是否以深青色页面背景为主
    k = np.ones((25, 25), np.uint8)
    ring = ((cv2.dilate(mask, k) > 0) & (mask == 0)).astype(np.float32)
    bg_pix = ((np.abs(b.astype(np.int16) - 31) < 28) &
              (np.abs(g.astype(np.int16) - 21) < 28) &
              (np.abs(r.astype(np.int16) - 9) < 28)).astype(np.float32)
    bg_sum = cv2.boxFilter(bg_pix, -1, (25, 25), normalize=False)
    ring_cnt = cv2.boxFilter(ring, -1, (25, 25), normalize=False)
    ratio = bg_sum / np.maximum(ring_cnt, 1.0)
    sel_bg = (mask > 0) & (ratio > 0.5)
    # 填充色只取邻域内真正的背景像素（排除红色/修复区），保留背景渐变
    imf = im.astype(np.float32)
    denom = np.maximum(bg_sum, 1.0)
    fill = np.zeros_like(imf)
    for c in range(3):
        fill[:, :, c] = cv2.boxFilter(imf[:, :, c] * bg_pix, -1, (25, 25), normalize=False) / denom
    out[sel_bg] = np.clip(fill[sel_bg], 0, 255).astype(np.uint8)
    clean = cv2.medianBlur(out, 3)
    out[mask > 0] = clean[mask > 0]
    return out, int((mask > 0).sum())


def board_angle(im):
    """检测展板整体倾斜：深青色背景区域最小外接矩形 + 霍夫长直线 双验证"""
    # 方法1：展板背景 BGR 约 (31,21,9)，容差匹配
    b, g, r = cv2.split(im)
    bg = ((np.abs(b.astype(np.int16) - 31) < 16) &
          (np.abs(g.astype(np.int16) - 21) < 16) &
          (np.abs(r.astype(np.int16) - 9) < 16)).astype(np.uint8) * 255
    bg = cv2.morphologyEx(bg, cv2.MORPH_CLOSE,
                          cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25)))
    cnts, _ = cv2.findContours(bg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    angle_rect = None
    if cnts:
        cnt = max(cnts, key=cv2.contourArea)
        rect = cv2.minAreaRect(cnt)
        w, h = rect[1]
        a = rect[2]
        # minAreaRect 角度归一：让宽边对应水平
        if w < h:
            a += 90
        while a > 90:
            a -= 180
        while a < -90:
            a += 180
        angle_rect = a

    # 方法2：霍夫长直线（去红圈后）
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 60, 160)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 720, threshold=80,
                            minLineLength=140, maxLineGap=15)
    ang_h = []
    wt_h = []
    if lines is not None:
        for l in lines[:, 0]:
            x1, y1, x2, y2 = l
            a = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            while a >= 90:
                a -= 180
            while a < -90:
                a += 180
            if abs(a) < 10:
                ang_h.append(a)
                wt_h.append(np.hypot(x2 - x1, y2 - y1))
    angle_hough = 0.0
    if ang_h:
        ang_h = np.array(ang_h)
        wt_h = np.array(wt_h)
        order = np.argsort(ang_h)
        ang_h, wt_h = ang_h[order], wt_h[order]
        cum = np.cumsum(wt_h)
        angle_hough = float(ang_h[np.searchsorted(cum, cum[-1] / 2)])
    return angle_rect, angle_hough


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


def crop_frame(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    mask = ((gray > 4) & (gray < 251)).astype(np.uint8)
    rows = np.where(mask.mean(axis=1) > 0.03)[0]
    cols = np.where(mask.mean(axis=0) > 0.03)[0]
    if len(rows) == 0 or len(cols) == 0:
        return img
    return img[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def upscale_sharpen(img, scale=2.0):
    big = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.0)
    return cv2.addWeighted(big, 1.3, blur, -0.3, 0)


ONLY_ONE = os.environ.get("ONLY_ONE") == "1"
for idx, path in enumerate(SRC, 1):
    im = cv2.imread(path)
    im, redpx = remove_red(im)
    ar, ah = board_angle(im)
    # 以霍夫结果为主（更贴近边框实际走向），矩形法参考
    angle = ah if abs(ah) > 0.15 else (ar if ar is not None and abs(ar) > 0.15 else 0.0)
    if abs(angle) > 0.15:
        im = rotate_bound(im, angle)
    im = crop_frame(im)
    final = upscale_sharpen(im, 2.0)
    imwrite(os.path.join(OUT, "board%d.png" % idx), final)
    # 去红圈后、扶正后的预览（便于检查痕迹）
    prev = cv2.resize(im, (min(1200, im.shape[1]), int(im.shape[0] * min(1200, im.shape[1]) / im.shape[1])))
    imwrite(os.path.join(PREV, "prev%d.png" % idx), prev)
    print("board%d red=%d angle_rect=%s angle_hough=%.2f used=%.2f final=%s" %
          (idx, redpx, ("%.2f" % ar) if ar is not None else "NA", ah, angle, final.shape[:2]))
    if ONLY_ONE:
        break
