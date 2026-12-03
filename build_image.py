#!/usr/bin/env python3
"""Build the news-image entry: a 1024x1024 front-page infographic summing up
Thursday 3 December 2026, from AI illustration panels + one real-data chart.

Run: python3 build_image.py  ->  writes entry.png next to this script.
All news facts were verified against real reporting (Reuters/BBC/AP/CNN/
Xinhua, 3 Dec 2026). Bitcoin prices are real OKX BTC-USDT-SWAP 1H closes.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W = H = 1024
NAVY = (15, 42, 74)
RED = (192, 39, 43)
INK = (22, 26, 30)
GREY = (96, 102, 110)
PAPER = (255, 255, 255)
CARD = (245, 243, 238)
CARD_LINE = (222, 217, 207)
GOLD = (214, 178, 80)
GREEN = (31, 122, 76)

# Real OKX BTC-USDT-SWAP 1H closes, CST, 2 Dec 04:00 -> 3 Dec 15:00.
BTC = [
    60460.7, 60378.1, 59838.3, 59672.8, 59834.1, 59681.8, 59768.0, 59833.6,
    60119.9, 59894.2, 59862.8, 60157.1, 60063.0, 59686.0, 59623.5, 60000.7,
    60001.9, 59822.6, 59581.1, 59671.8, 59730.1, 59546.3, 59385.3, 59772.6,
    59625.5, 59133.0, 59173.5, 58904.3, 59235.9, 59503.6, 59292.2, 59357.4,
    58667.7, 56791.2, 56960.9, 57053.5,
]


def find_font(bold):
    cands = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        os.path.expanduser("~/workspace/fonts/NotoSansCJK-Bold.ttf") if bold
        else os.path.expanduser("~/workspace/fonts/NotoSansCJK-Regular.ttf"),
    ]
    for p in cands:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no usable font found")


FONT_B = find_font(True)
FONT_R = find_font(False)


def font(bold, size):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def fit(path, w, h):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.5))


def draw_btc_chart(box):
    """Real-data BTC chart drawn into a 212x240 RGB image."""
    w, h = 212, 240
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((10, 8), "BTC / USD", font=font(True, 15), fill=NAVY)
    d.text((10, 26), "OKX 1H closes", font=font(False, 12), fill=GREY)
    lo, hi = min(BTC), max(BTC)
    pad = (hi - lo) * 0.12
    lo -= pad
    hi += pad
    x0, x1, y0, y1 = 10, w - 10, 52, h - 40

    def px(i):
        return x0 + (x1 - x0) * i / (len(BTC) - 1)

    def py(v):
        return y1 - (y1 - y0) * (v - lo) / (hi - lo)

    # area + line (drawn first so labels sit on top)
    pts = [(px(i), py(v)) for i, v in enumerate(BTC)]
    d.polygon(pts + [(x1, y1), (x0, y1)], fill=(226, 236, 246))
    d.line(pts, fill=NAVY, width=2, joint="curve")
    # $60,000 reference line, drawn last so its label stays visible
    y60 = py(60000)
    for xx in range(x0, x1, 7):
        d.line([(xx, y60), (min(xx + 4, x1), y60)], fill=RED, width=1)
    d.text((x0 + 2, y60 + 5), "$60,000", font=font(True, 12), fill=RED)
    # low marker
    li = BTC.index(min(BTC))
    d.ellipse([(px(li) - 4, py(BTC[li]) - 4), (px(li) + 4, py(BTC[li]) + 4)],
              fill=RED)
    d.text((x0, y1 + 6), "2 Dec", font=font(False, 11), fill=GREY)
    d.text((x1 - 34, y1 + 6), "3 Dec", font=font(False, 11), fill=GREY)
    d.text((x0, y1 + 18), "LOW 56,791", font=font(True, 11), fill=RED)
    return img


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.text((24, 18), "THE WORLD TODAY", font=font(True, 56), fill=(255, 255, 255))
    d.text((24, 76), "THE DAY'S WORLD NEWS IN ONE IMAGE",
           font=font(False, 15), fill=GOLD)
    d.text((1000, 14), "THURSDAY", font=font(True, 24), fill=GOLD, anchor="ra")
    d.text((1000, 44), "3 DECEMBER 2026", font=font(True, 34),
           fill=(255, 255, 255), anchor="ra")
    d.rectangle([0, 100, W, 106], fill=RED)

    # ---- lead story: Ukraine ----
    lead_img = fit(os.path.join(ASSETS, "media-generation-ukraine-0-a1bb989a-d0ab-4713-822d-160a45f6e79a.png"),
                   440, 288)
    img.paste(lead_img, (12, 114))
    tx = 468
    d.text((tx, 116), "TOP STORY  •  UKRAINE", font=font(True, 17), fill=RED)
    head = wrap(d, "RUSSIAN STRIKES KILL 20+ IN UKRAINE", font(True, 40), 544)
    y = draw_lines(d, tx, 142, head, font(True, 40), NAVY, 48)
    body = wrap(d, "Russian drones and missiles pound Kyiv and Kharkiv, "
                   "killing at least 20 people and wounding dozens. A blast "
                   "shatters windows at the German embassy, and a morning "
                   "strike hits a crowded bus station in Kharkiv.",
                font(False, 19), 544)
    draw_lines(d, tx, y + 8, body, font(False, 19), INK, 26)

    d.line([(12, 412), (1012, 412)], fill=CARD_LINE, width=2)

    # ---- 2x2 grid ----
    cells = [
        ("media-generation-buffett-0-afac395a-bca0-4781-a796-e2bff0a57825.png",
         "OBITUARY  •  1930–2026", "BUFFETT DIES AT 96",
         "The \u2018Oracle of Omaha\u2019 dies at 96. Tributes pour in for the "
         "investor who built Berkshire Hathaway into a trillion-dollar "
         "empire over six decades."),
        ("media-generation-kimxi-0-c06acf8f-0292-4629-a3c7-8b5e9acb7a07.png",
         "DIPLOMACY  •  BEIJING", "KIM\u2019S FIRST STATE VISIT TO CHINA",
         "Kim Jong Un receives a lavish welcome from Xi Jinping \u2014 the "
         "first state visit to China by a North Korean leader in 44 years."),
        ("media-generation-mauritania-0-82df32f5-6083-4a17-ae91-0cdb5aa5f611.png",
         "DISASTER  •  ATLANTIC", "BOAT TOLL RISES TO 224",
         "At least 224 migrants die after a boat from Senegal capsizes off "
         "Mauritania; 171 survive. One of the deadliest Atlantic crossings."),
        (None, "MARKETS  •  CRYPTO", "BITCOIN SLIDES BELOW $60,000",
         "Bitcoin falls under $60,000 and keeps sliding, as AI-stock fears "
         "spread. Nvidia\u2019s chief denies leaking secrets at a Congress "
         "hearing."),
    ]
    gx, gy = [12, 516], [424, 676]
    cw, ch, iw = 496, 240, 212
    for idx, (pic, kicker, headline, body) in enumerate(cells):
        cx, cy = gx[idx % 2], gy[idx // 2]
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD, outline=CARD_LINE)
        if pic is None:
            img.paste(draw_btc_chart(None), (cx, cy))
        else:
            img.paste(fit(os.path.join(ASSETS, pic), iw, ch), (cx, cy))
        tx2 = cx + iw + 12
        tw = cw - iw - 24
        d.text((tx2, cy + 10), kicker, font=font(True, 13), fill=RED)
        hl = wrap(d, headline, font(True, 22), tw)
        y2 = draw_lines(d, tx2, cy + 32, hl, font(True, 22), NAVY, 27)
        bl = wrap(d, body, font(False, 15), tw)
        draw_lines(d, tx2, y2 + 6, bl, font(False, 15), INK, 20)

    # ---- ticker ----
    d.rectangle([0, 928, W, 966], fill=NAVY)
    tick = ("ALSO TODAY:  Israel dismantles six West Bank outposts  •  "
            "Estonia shuts its Russia border crossings  •  LNG carrier hit "
            "near Hormuz; Trump rules out a new Iran deal")
    fs = 16
    while d.textlength(tick, font=font(False, fs)) > 996 and fs > 11:
        fs -= 1
    d.text((12, 940), tick, font=font(False, fs), fill=(255, 255, 255))

    # ---- footer ----
    foot = ("Sources: Reuters, BBC, AP, CNN, Xinhua  •  Bitcoin prices: OKX  •  "
            "Illustrations: AI-generated  •  Thursday, 3 December 2026")
    d.text((512, 980), foot, font=font(False, 13), fill=GREY, anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("PNG bytes:", size)
    if size > 1048576:
        img.save(out, "JPEG", quality=88, optimize=True)
        size = os.path.getsize(out)
        print("JPEG q88 bytes:", size)
    if size > 1048576:
        img.save(out, "JPEG", quality=80, optimize=True)
        print("JPEG q80 bytes:", os.path.getsize(out))
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
