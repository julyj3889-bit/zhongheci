# -*- coding: ascii -*-
import os
import qrcode
from PIL import Image, ImageDraw, ImageFont

URL = "https://zhongheci.pages.dev/"

def pick_font(sizes):
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    for p in candidates:
        if os.path.exists(p):
            for size in sizes:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()

def main():
    W, H = 760, 980
    bg = (250, 248, 243)
    gold = (186, 117, 23)
    ink = (44, 44, 42)
    gray = (120, 118, 112)

    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 10], fill=gold)
    d.rectangle([0, H - 10, W, H], fill=gold)

    title_font = pick_font([50, 46, 40])
    sub_font = pick_font([26, 24, 22])
    url_font = pick_font([22, 20, 18])

    title = "\u4e2d\u548c\u74f7  \u00b7  \u7eb9\u6837\u7d20\u6750\u5e93"
    sub = "\u626b\u7801\u8bbf\u95ee\u5b98\u7f51"

    title_w = d.textbbox((0, 0), title, font=title_font)[2]
    d.text(((W - title_w) / 2, 70), title, font=title_font, fill=ink)

    d.line([(W / 2 - 60, 148), (W / 2 + 60, 148)], fill=gold, width=3)

    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=2)
    qr.add_data(URL)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    card = 600
    cx = (W - card) // 2
    cy = 190
    d.rounded_rectangle([cx - 14, cy - 14, cx + card + 14, cy + card + 14], radius=18, fill=(255, 255, 255), outline=gold, width=3)

    qw, qh = qr_img.size
    px = cx + (card - qw) // 2
    py = cy + (card - qh) // 2
    img.paste(qr_img, (px, py))

    sub_w = d.textbbox((0, 0), sub, font=sub_font)[2]
    d.text(((W - sub_w) / 2, 840), sub, font=sub_font, fill=gold)

    url_w = d.textbbox((0, 0), URL, font=url_font)[2]
    d.text(((W - url_w) / 2, 890), URL, font=url_font, fill=gray)

    base = "C:/Users/Administrator/WorkBuddy/\u9676\u827a/"
    out1 = base + "\u4e2d\u548c\u74f7\u5b98\u7f51\u4e8c\u7ef4\u7801.png"
    out2 = base + "public/assets/images/qrcode-zhongheci.png"
    img.save(out1, "PNG")
    os.makedirs(os.path.dirname(out2), exist_ok=True)
    img.save(out2, "PNG")
    print("saved:", out1)
    print("saved:", out2)
    print("qr modules:", qr.modules_count, "size:", qr_img.size)

if __name__ == "__main__":
    main()
