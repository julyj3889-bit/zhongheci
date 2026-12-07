# -*- coding: utf-8 -*-
# 重新处理标本图：去白边 + 旋转校正 + 放大锐化
# 先输出到 scripts/new_crops/ 预览，确认后再覆盖
import cv2
import glob
import os
import numpy as np


def imwrite(path, img, quality=95):
    """cv2.imwrite 不支持中文路径，用 imencode + 文件写入绕过"""
    ext = os.path.splitext(path)[1]
    ok, buf = cv2.imencode(ext, img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if ok:
        with open(path, "wb") as f:
            f.write(buf.tobytes())


root = r"C:\Users\Administrator\WorkBuddy\陶艺"
srcs = sorted(glob.glob(r"C:\Users\Administrator\.workbuddy\clipboard-images\clipboard-2026-12-07T13-31-31-*.jpg"))
out = os.path.join(root, "scripts", "new_crops")
prev = os.path.join(root, "scripts", "new_preview")
os.makedirs(out, exist_ok=True)
os.makedirs(prev, exist_ok=True)

# 扩展裁切框（比原框略大，确保包含整张照片，便于后续旋转去边）
boxes = {
    1: [(80, 375, 915, 970), (925, 375, 1815, 990), (80, 975, 915, 1540), (1080, 1030, 1765, 1530)],
    2: [(80, 265, 985, 890), (985, 305, 1845, 900), (80, 885, 985, 1510), (1185, 885, 1665, 1460)],
    3: [(110, 305, 905, 880), (895, 285, 1745, 890), (110, 875, 905, 1500), (1165, 925, 1535, 1480)],
    4: [(25, 285, 965, 1010), (945, 295, 1875, 1010), (25, 995, 965, 1690), (1160, 1000, 1600, 1570)],
    5: [(65, 385, 965, 1030), (945, 385, 1895, 1050), (65, 1025, 965, 1710), (1165, 1035, 1665, 1710)],
    6: [(65, 295, 965, 900), (945, 295, 1855, 900), (65, 885, 965, 1500), (1135, 885, 1665, 1550)],
}


def detect_angle(gray):
    """用霍夫直线检测照片边框的倾斜角，返回需要旋转的角度（度）"""
    edges = cv2.Canny(gray, 60, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=60,
                            minLineLength=90, maxLineGap=12)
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
            if abs(a) < 15:
                angles.append(a)
                weights.append(length)
    if not angles:
        return 0.0
    angles = np.array(angles)
    weights = np.array(weights)
    order = np.argsort(angles)
    angles, weights = angles[order], weights[order]
    cum = np.cumsum(weights)
    med = angles[np.searchsorted(cum, cum[-1] / 2)]
    return float(med)


def rotate_bound(img, angle):
    """旋转图片，自动扩展画布容纳全部内容"""
    h, w = img.shape[:2]
    c = (w / 2, h / 2)
    M = cv2.getRotationMatrix2D(c, angle, 1.0)
    cos = abs(M[0, 0])
    sin = abs(M[0, 1])
    nw = int(h * sin + w * cos)
    nh = int(h * cos + w * sin)
    M[0, 2] += nw / 2 - c[0]
    M[1, 2] += nh / 2 - c[1]
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def rectify_photo(roi):
    """用最小外接矩形检测照片区域，透视变换拉正为矩形（彻底消除倾斜白边）"""
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    mask = (gray < 215).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 25))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    cnt = max(contours, key=cv2.contourArea)
    if cv2.contourArea(cnt) < roi.shape[0] * roi.shape[1] * 0.18:
        return None
    rect = cv2.minAreaRect(cnt)
    box = np.float32(cv2.boxPoints(rect))
    s = box.sum(axis=1)
    tl = box[np.argmin(s)]
    br = box[np.argmax(s)]
    diff = np.diff(box, axis=1)
    tr = box[np.argmin(diff)]
    bl = box[np.argmax(diff)]
    src = np.float32([tl, tr, br, bl])
    w = max(int(np.linalg.norm(tr - tl)), int(np.linalg.norm(br - bl)))
    h = max(int(np.linalg.norm(bl - tl)), int(np.linalg.norm(br - tr)))
    if w < 60 or h < 60:
        return None
    dst = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(roi, M, (w, h), flags=cv2.INTER_CUBIC,
                               borderMode=cv2.BORDER_REPLICATE)


def crop_white(img, is_lineart=False):
    """按行列深色像素比例裁掉近白边（比最大轮廓法更精确，能去掉旋转后的白色楔形）"""
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)) if is_lineart else None
    thr = 0.012 if is_lineart else 0.08
    cur = img
    for _ in range(3):
        g = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY) if cur.ndim == 3 else cur
        d = (g < 205).astype(np.uint8)
        if is_lineart:
            d = cv2.dilate(d, k)
        rr = d.mean(axis=1)
        cr = d.mean(axis=0)

        def find_start(a):
            win = 4
            for i in range(len(a) - win + 1):
                if np.mean(a[i:i + win]) >= thr:
                    return i + 1
            return 0

        def find_end(a):
            win = 4
            for i in range(len(a) - win, 0, -1):
                if np.mean(a[i - win + 1:i + 1]) >= thr:
                    return min(len(a), i)
            return len(a)

        y1, y2 = find_start(rr), find_end(rr)
        x1, x2 = find_start(cr), find_end(cr)
        if x2 <= x1 or y2 <= y1:
            break
        nxt = cur[y1:y2, x1:x2]
        if nxt.shape == cur.shape:
            break
        cur = nxt
    return cur


def crop_dark_bbox(img, thresh=140):
    """按深色背景区域的轮廓边界框裁切，精确去掉书页白底"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    mask = (gray < thresh).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 11))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return img
    cnt = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(cnt)
    return img[y:y + h, x:x + w]


def enhance(img, target_w):
    """LANCZOS 放大 + USM 锐化"""
    h, w = img.shape[:2]
    scale = target_w / w
    big = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 1.2)
    sharp = cv2.addWeighted(big, 1.7, blur, -0.7, 0)
    return sharp


for i in range(1, 7):
    im = cv2.imread(srcs[i - 1])
    tiles = []
    for j, (x1, y1, x2, y2) in enumerate(boxes[i]):
        roi = im[y1:y2, x1:x2].copy()
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        ang = detect_angle(gray)
        if j == 3:
            # 线稿图：旋转后按黑色线条的联合边界框裁切（避开灰色书页阴影）
            rot = rotate_bound(roi, ang) if abs(ang) > 0.4 else roi
            g = cv2.cvtColor(rot, cv2.COLOR_BGR2GRAY)
            mask = (g < 100).astype(np.uint8) * 255
            k = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            xs, ys = [], []
            for cnt in contours:
                if cv2.contourArea(cnt) > 20:
                    x, y, w, h = cv2.boundingRect(cnt)
                    xs += [x, x + w]
                    ys += [y, y + h]
            if xs:
                pad = 8
                ay1, ay2 = max(0, min(ys) - pad), min(rot.shape[0], max(ys) + pad)
                ax1, ax2 = max(0, min(xs) - pad), min(rot.shape[1], max(xs) + pad)
                cropped = rot[ay1:ay2, ax1:ax2]
            else:
                cropped = crop_white(rot, is_lineart=True)
        else:
            # 实物照片：透视变换拉正后再裁一次白边
            rectified = rectify_photo(roi)
            cropped = crop_dark_bbox(rectified) if rectified is not None else crop_white(roi)
        final = enhance(cropped, 900)
        imwrite(os.path.join(out, "spec%d-%s.jpg" % (i, "abcd"[j])), final, 95)
        # 预览缩略：等比例缩放居中，不拉伸
        oh, ow = final.shape[:2]
        s = min(450 / ow, 340 / oh)
        nw, nh = int(ow * s), int(oh * s)
        small = cv2.resize(final, (nw, nh), interpolation=cv2.INTER_AREA)
        th = np.full((340, 450, 3), 255, np.uint8)
        th[(340 - nh) // 2:(340 - nh) // 2 + nh,
           (450 - nw) // 2:(450 - nw) // 2 + nw] = small
        tiles.append((th, ang))
    board = np.full((700, 920, 3), 255, np.uint8)
    for j, (th, ang) in enumerate(tiles):
        r, c = divmod(j, 2)
        board[r * 350:r * 350 + 340, c * 460:c * 460 + 450] = th
        cv2.putText(board, "%s ang=%.1f" % ("abcd"[j], ang),
                    (c * 460 + 8, r * 350 + 330), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (0, 0, 220), 2)
    imwrite(os.path.join(prev, "preview%d.jpg" % i), board, 90)
    print("specimen %d done" % i)
