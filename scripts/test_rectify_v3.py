# -*- coding: utf-8 -*-
# 测试：用照片真实四边形角点做透视校正（替代 minAreaRect）
import cv2
import glob
import os
import numpy as np

srcs = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-31-31-*.jpg"))
# 只测 specimen 6（对应 srcs[5]），三张实物照片 a/b/c
boxes6 = [(65, 295, 965, 900), (945, 295, 1855, 900), (65, 885, 965, 1500)]
im = cv2.imread(srcs[5])

OUT = r"C:\Users\Administrator\WorkBuddy\陶艺\outputs\test_v3"
os.makedirs(OUT, exist_ok=True)


def imwrite(path, img):
    ext = os.path.splitext(path)[1]
    ok, buf = cv2.imencode(ext, img)
    if ok:
        with open(path, "wb") as f:
            f.write(buf.tobytes())


def order_points(pts):
    """四角排序：左上、右上、右下、左下"""
    pts = pts.reshape(4, 2).astype(np.float32)
    s = pts.sum(axis=1)
    tl = pts[np.argmin(s)]
    br = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    tr = pts[np.argmin(diff)]
    bl = pts[np.argmax(diff)]
    return np.float32([tl, tr, br, bl])


def rectify_quad(roi, debug=None):
    """检测照片深色四边形 → 透视拉正"""
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    # 照片背景是深灰蓝(灰度约50-90)，书页是米白(>180)
    mask = (gray < 165).astype(np.uint8) * 255
    # 大核闭运算，把器物空洞填实，连成完整照片块
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (45, 45))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None, None
    cnt = max(cnts, key=cv2.contourArea)
    peri = cv2.arcLength(cnt, True)
    # 用较小 epsilon 近似，目标是得到 4 个角点
    approx = cv2.approxPolyDP(cnt, 0.015 * peri, True)
    if debug is not None:
        dbg = roi.copy()
        cv2.drawContours(dbg, [approx], -1, (0, 0, 255), 3)
        for p in approx.reshape(-1, 2):
            cv2.circle(dbg, tuple(p), 8, (0, 255, 0), -1)
        imwrite(os.path.join(debug, "dbg.jpg"), dbg)
    if len(approx) != 4:
        return None, len(approx)
    src = order_points(approx)
    (tl, tr, br, bl) = src
    w = max(int(np.linalg.norm(tr - tl)), int(np.linalg.norm(br - bl)))
    h = max(int(np.linalg.norm(bl - tl)), int(np.linalg.norm(br - tr)))
    if w < 60 or h < 60:
        return None, "small"
    dst = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, dst)
    out = cv2.warpPerspective(roi, M, (w, h), flags=cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_REPLICATE)
    return out, 4


def crop_dark_ratio(img, white_thresh=185):
    """裁掉以书页白底为主的行列（照片边缘是深灰，书页是米白>200）"""
    cur = img
    for _ in range(5):
        g = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY) if cur.ndim == 3 else cur
        # 亮像素（书页白/浅灰背景）比例，超过 0.5 视为该行/列主要是白边
        bright = (g > white_thresh)
        rr = bright.mean(axis=1)
        cr = bright.mean(axis=0)
        # 保留亮比例 < 0.5 的行列（即主要是照片内容的部分）
        ys = np.where(rr < 0.5)[0]
        xs = np.where(cr < 0.5)[0]
        if len(ys) == 0 or len(xs) == 0:
            break
        y1, y2 = ys[0], ys[-1] + 1
        x1, x2 = xs[0], xs[-1] + 1
        nxt = cur[y1:y2, x1:x2]
        if nxt.shape == cur.shape:
            break
        cur = nxt
    return cur


for j, (x1, y1, x2, y2) in enumerate(boxes6):
    roi = im[y1:y2, x1:x2].copy()
    dbg = os.path.join(OUT, "dbg%d" % j)
    os.makedirs(dbg, exist_ok=True)
    rect, n = rectify_quad(roi, dbg)
    print("tile %d approx_pts=%s rect=%s" % (j, n, rect.shape if rect is not None else None))
    if rect is not None:
        # 角点已精确贴合照片边界，只需固定小内缩去掉检测毛边
        h, w = rect.shape[:2]
        mx, my = int(w * 0.012), int(h * 0.012)
        cropped = rect[my:h - my, mx:w - mx]
        imwrite(os.path.join(OUT, "rect%d.jpg" % j), rect)
        imwrite(os.path.join(OUT, "crop%d.jpg" % j), cropped)
        imwrite(os.path.join(OUT, "raw%d.jpg" % j), roi)
