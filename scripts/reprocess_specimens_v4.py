# -*- coding: utf-8 -*-
# 标本照片 v4：精确四边形透视校正 + 彻底去白边 + 高清
# 核心：检测照片深色四边形 -> 向外扩张角点 -> 透视拉正 -> 按深色内容二次裁边
import cv2
import glob
import os
import numpy as np

root = r"C:\Users\Administrator\WorkBuddy\陶艺"
srcs = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-31-31-*.jpg"))
out_dir = os.path.join(root, "outputs", "specimens_v4")
prev_dir = os.path.join(root, "outputs", "specimens_v4_preview")
os.makedirs(out_dir, exist_ok=True)
os.makedirs(prev_dir, exist_ok=True)

# 每个标本 4 张子图裁切框（基于 1920x1801 原图）
boxes = {
    1: [(80, 375, 915, 970), (925, 375, 1815, 990), (80, 975, 915, 1540), (1080, 1030, 1765, 1530)],
    2: [(80, 265, 985, 890), (985, 305, 1845, 900), (80, 885, 985, 1510), (1185, 885, 1665, 1460)],
    3: [(110, 305, 905, 880), (895, 285, 1745, 890), (110, 875, 905, 1500), (1165, 925, 1535, 1480)],
    4: [(25, 285, 965, 1010), (945, 295, 1875, 1010), (25, 995, 965, 1690), (1160, 1000, 1600, 1570)],
    5: [(65, 385, 965, 1030), (945, 385, 1895, 1050), (65, 1025, 965, 1710), (1165, 1035, 1665, 1710)],
    6: [(65, 295, 965, 900), (945, 295, 1855, 900), (65, 885, 965, 1500), (1135, 885, 1665, 1550)],
}


def imwrite(path, img, quality=95):
    ext = os.path.splitext(path)[1]
    params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    ok, buf = cv2.imencode(ext, img, params)
    if ok:
        with open(path, "wb") as f:
            f.write(buf.tobytes())


def order_points(pts):
    pts = pts.reshape(4, 2).astype(np.float32)
    s = pts.sum(axis=1)
    tl, br = pts[np.argmin(s)], pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    tr, bl = pts[np.argmin(diff)], pts[np.argmax(diff)]
    return np.float32([tl, tr, br, bl])


def expand_quad(src, factor=0.02):
    """四角相对中心向外扩张，确保覆盖照片边界外的书页白边"""
    c = src.mean(axis=0)
    return c + (src - c) * (1 + factor)


def rectify_photo(roi, is_lineart=False):
    """检测照片四边形并透视拉正；线稿走另一套"""
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    if is_lineart:
        # 线稿：白底黑线，直接找白色纸张区域外接框
        mask = (gray < 170).astype(np.uint8) * 255
        k = cv2.getStructuringElement(cv2.MORPH_RECT, (21, 21))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not cnts:
            return roi
        cnt = max(cnts, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(cnt)
        return roi[y:y + h, x:x + w]

    # 实物照片：深色背景四边形
    mask = (gray < 170).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (45, 45))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return roi
    cnt = max(cnts, key=cv2.contourArea)
    peri = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, 0.015 * peri, True)
    if len(approx) != 4:
        return roi
    src = expand_quad(order_points(approx), 0.0)
    tl, tr, br, bl = src
    w = max(int(np.linalg.norm(tr - tl)), int(np.linalg.norm(br - bl)))
    h = max(int(np.linalg.norm(bl - tl)), int(np.linalg.norm(br - tr)))
    if w < 60 or h < 60:
        return roi
    dst = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(roi, M, (w, h), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_CONSTANT,
                               borderValue=(0, 0, 0))


def crop_to_content(img):
    """透视后裁掉四周黑边（BORDER_CONSTANT 填充）与残留白边"""
    cur = img
    for _ in range(10):
        g = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY) if cur.ndim == 3 else cur
        h, w = g.shape
        # 黑边：边缘行/列大部分是近黑(<20)
        cut_top = int(np.mean(g[0, :] < 20) > 0.6)
        cut_bot = int(np.mean(g[-1, :] < 20) > 0.6)
        cut_left = int(np.mean(g[:, 0] < 20) > 0.6)
        cut_right = int(np.mean(g[:, -1] < 20) > 0.6)
        # 白边：边缘行/列大部分是偏白(>205)
        if not (cut_top or cut_bot or cut_left or cut_right):
            cut_top = int(np.mean(g[0, :] > 205) > 0.6)
            cut_bot = int(np.mean(g[-1, :] > 205) > 0.6)
            cut_left = int(np.mean(g[:, 0] > 205) > 0.6)
            cut_right = int(np.mean(g[:, -1] > 205) > 0.6)
        if not (cut_top or cut_bot or cut_left or cut_right):
            break
        cur = cur[cut_top:h - cut_bot if cut_bot else h,
                  cut_left:w - cut_right if cut_right else w]
        if cur.size == 0:
            break
    return cur


def enhance(img, target_w=1000):
    h, w = img.shape[:2]
    s = target_w / w
    big = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.0)
    return cv2.addWeighted(big, 1.3, blur, -0.3, 0)


for i in range(1, 7):
    im = cv2.imread(srcs[i - 1])
    tiles = []
    for j, (x1, y1, x2, y2) in enumerate(boxes[i]):
        roi = im[y1:y2, x1:x2].copy()
        rect = rectify_photo(roi, is_lineart=(j == 3))
        cropped = crop_to_content(rect)
        final = enhance(cropped, 1000)
        imwrite(os.path.join(out_dir, "spec%d-%s.jpg" % (i, "abcd"[j])), final, 95)
        # 预览
        oh, ow = final.shape[:2]
        s = min(450 / ow, 340 / oh)
        nw, nh = int(ow * s), int(oh * s)
        small = cv2.resize(final, (nw, nh), interpolation=cv2.INTER_AREA)
        th = np.full((340, 450, 3), 255, np.uint8)
        th[(340 - nh) // 2:(340 - nh) // 2 + nh,
           (450 - nw) // 2:(450 - nw) // 2 + nw] = small
        tiles.append(th)
    board = np.full((700, 920, 3), 255, np.uint8)
    for j, th in enumerate(tiles):
        r, c = divmod(j, 2)
        board[r * 350:r * 350 + 340, c * 460:c * 460 + 450] = th
    imwrite(os.path.join(prev_dir, "preview%d.jpg" % i), board, 90)
    print("specimen %d done" % i)
