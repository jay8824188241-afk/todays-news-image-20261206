#!/usr/bin/env python3
"""The World Today — Sunday 6 December 2026 front page.

Writes one PNG (1024x1024) to /output/entry.png by default.
Usage: python3 main.py [output_path]
If Pillow is unavailable, copies the bundled entry.png instead.
"""
import os
import shutil
import sys

DEFAULT_OUTPUT = "/output/entry.png"

LEAD = {
    "kicker": "LEAD STORY  ·  UNITED STATES",
    "headline": "US Army executes Fort Hood shooter by firing squad",
    "body": (
        "Former Maj. Nidal Hasan, who killed 13 people at Fort Hood in 2009, was "
        "executed on 5 Dec by a 14-soldier firing squad — the first US military "
        "firing squad since World War II and the first military execution since 1961."
    ),
    "source": "Source: AP / AFP via The Manila Times — 6 Dec 2026",
}

CARDS = [
    {
        "tag": "CHINA",
        "color": (180, 35, 24),
        "headline": "Tunnel blaze in China kills 26 trapped motorists",
        "body": (
            "A semi-trailer caught fire at 11:50 p.m. Friday in Fujian's Jikeng "
            "Tunnel, trapping vehicles in thick smoke. Twenty-two died at the "
            "scene and four later in hospital, CCTV said."
        ),
        "source": "Source: AFP / Japan Times — 6 Dec 2026",
        "icon": "tunnel",
    },
    {
        "tag": "STRAIT OF HORMUZ",
        "color": (31, 58, 95),
        "headline": "F-16 down over Hormuz; drone boat rescues pilot",
        "body": (
            "A US F-16 went down near the Strait of Hormuz; its pilot ejected near "
            "Oman and was rescued in good condition with help from a Saronic "
            "Corsair drone boat. The cause is under investigation."
        ),
        "source": "Source: AP / Reuters — 6 Dec 2026",
        "icon": "jet",
    },
    {
        "tag": "PAKISTAN",
        "color": (20, 110, 80),
        "headline": "Eight killed in attack on copper-gold mine",
        "body": (
            "Separatist fighters stormed Barrick's Reko Diq camp in Balochistan, "
            "killing an Australian, two South Africans and five Pakistanis. All "
            "seven attackers were killed; over 1,000 workers were rescued."
        ),
        "source": "Source: Reuters / Arab News — 6 Dec 2026",
        "icon": "mine",
    },
    {
        "tag": "GAZA",
        "color": (14, 116, 144),
        "headline": "Floods deepen health risks in tent camps",
        "body": (
            "Heavy rain flooded camps housing about 1.4 million displaced "
            "Palestinians, soaking shelters and mixing sewage with floodwater. "
            "Aid groups warn of cold and disease this winter."
        ),
        "source": "Source: AP — 6 Dec 2026",
        "icon": "tent",
    },
    {
        "tag": "BRAZIL",
        "color": (21, 128, 61),
        "headline": "Lula has cancerous skin lesion removed",
        "body": (
            "President Luiz Inácio Lula da Silva, 81, had a basal cell lesion "
            "removed from his right arm and excess eyelid skin treated in São "
            "Paulo, with no complications. He resumes duties Monday."
        ),
        "source": "Source: AFP / Manila Times — 6 Dec 2026",
        "icon": "cross",
    },
]


def _font(size, bold=False, serif=False):
    from PIL import ImageFont

    if serif and bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    elif serif:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    elif bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _icon(draw, kind, x, y, w, h, color):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(238, 233, 220), outline=color, width=2)
    cx, cy = x + w // 2, y + h // 2
    if kind == "tunnel":
        draw.arc([cx - 44, y + 4, cx + 44, y + h + 22], 180, 360, fill=(60, 60, 60), width=6)
        draw.line([cx - 44, y + h - 6, cx + 44, y + h - 6], fill=(60, 60, 60), width=3)
        for dx, fh in [(-14, 20), (0, 28), (14, 18)]:
            draw.polygon([(cx + dx - 7, y + h - 8), (cx + dx + 7, y + h - 8), (cx + dx, y + h - 8 - fh)], fill=(230, 110, 20))
    elif kind == "jet":
        draw.rectangle([x + 4, y + h - 13, x + w - 4, y + h - 4], fill=(90, 150, 200))
        for i in range(5):
            wx = x + 18 + i * 52
            draw.arc([wx, y + h - 17, wx + 32, y + h - 5], 180, 360, fill=(255, 255, 255), width=2)
        draw.polygon([(cx - 42, cy + 4), (cx + 36, cy - 10), (cx + 48, cy - 3), (cx + 6, cy + 3), (cx - 6, cy + 12), (cx - 18, cy + 4)], fill=(31, 58, 95))
        draw.polygon([(cx - 42, cy + 4), (cx - 30, cy - 10), (cx - 20, cy + 3)], fill=(31, 58, 95))
        draw.ellipse([cx + 50, cy + 10, cx + 70, cy + 20], fill=(230, 110, 20))
    elif kind == "mine":
        draw.polygon([(x + 16, y + h - 8), (cx - 26, y + 8), (cx + 4, y + h - 8)], fill=(120, 100, 80))
        draw.polygon([(cx - 8, y + h - 8), (cx + 30, y + 12), (x + w - 16, y + h - 8)], fill=(95, 80, 64))
        draw.pieslice([cx - 14, y + h - 26, cx + 14, y + h - 2], 180, 360, fill=(30, 30, 30))
        draw.ellipse([cx + 42, y + 8, cx + 54, y + 20], fill=(212, 160, 32))
    elif kind == "tent":
        for tx in (x + 28, cx - 20, x + w - 68):
            draw.polygon([(tx, y + h - 10), (tx + 20, y + 12), (tx + 40, y + h - 10)], fill=(210, 200, 170), outline=(90, 90, 90))
            draw.polygon([(tx + 14, y + h - 10), (tx + 20, y + h - 22), (tx + 26, y + h - 10)], fill=(90, 90, 90))
        for i in range(9):
            rx = x + 16 + i * 30
            draw.line([rx, y + 5, rx - 5, y + 15], fill=(60, 120, 200), width=2)
        draw.ellipse([x + 30, y + h - 10, x + w - 30, y + h - 2], fill=(120, 175, 220))
    elif kind == "cross":
        draw.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(255, 255, 255), outline=color, width=3)
        draw.rectangle([cx - 4, cy - 11, cx + 4, cy + 11], fill=(200, 40, 40))
        draw.rectangle([cx - 11, cy - 4, cx + 11, cy + 4], fill=(200, 40, 40))
        draw.arc([x + 20, y + 6, x + 58, y + 36], 180, 360, fill=(212, 160, 32), width=4)
        draw.arc([x + w - 58, y + 6, x + w - 20, y + 36], 180, 360, fill=(212, 160, 32), width=4)


def render(output_path):
    import math

    from PIL import Image, ImageDraw

    W = H = 1024
    PAPER = (247, 243, 232)
    INK = (26, 26, 26)
    MUTED = (90, 85, 75)
    RED = (180, 35, 24)
    NAVY = (31, 58, 95)
    GOLD = (180, 140, 40)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = _font(56, bold=True, serif=True)
    f_date = _font(18, bold=True)
    f_kicker = _font(16, bold=True)
    f_lead_h = _font(31, bold=True, serif=True)
    f_lead_b = _font(17)
    f_card_h = _font(21, bold=True, serif=True)
    f_card_b = _font(15)
    f_src = _font(13)
    f_foot = _font(14)
    f_tag = _font(15, bold=True)

    M = 34
    # Masthead
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 16), title, font=f_mast, fill=INK)
    d.line([M, 88, W - M, 88], fill=INK, width=4)
    dateline = "Sunday, 6 December 2026  ·  World news in one page  ·  Six sourced stories"
    dw = d.textlength(dateline, font=f_date)
    d.text(((W - dw) / 2, 96), dateline, font=f_date, fill=MUTED)
    d.line([M, 122, W - M, 122], fill=RED, width=2)

    # Lead story
    ly, lh = 132, 268
    d.rectangle([M, ly, W - M, ly + lh], outline=INK, width=2)
    d.rectangle([M, ly, W - M, ly + 32], fill=RED)
    d.text((M + 14, ly + 7), LEAD["kicker"], font=f_kicker, fill=(255, 255, 255))
    text_x, text_w = M + 16, 628
    y = ly + 42
    for line in _wrap(d, LEAD["headline"], f_lead_h, text_w):
        d.text((text_x, y), line, font=f_lead_h, fill=INK)
        y += 37
    y += 4
    for line in _wrap(d, LEAD["body"], f_lead_b, text_w):
        d.text((text_x, y), line, font=f_lead_b, fill=(45, 45, 45))
        y += 22
    d.line([text_x, ly + lh - 34, text_x + text_w, ly + lh - 34], fill=(220, 212, 190), width=1)
    d.text((text_x, ly + lh - 26), LEAD["source"], font=f_src, fill=MUTED)

    # Lead illustration: navy panel, gold star, stripes
    ix, iy, iw, ih = M + 660, ly + 42, 262, 118
    d.rounded_rectangle([ix, iy, ix + iw, iy + ih], radius=10, fill=NAVY)
    for i in range(4):
        sy = iy + 12 + i * 13
        d.line([ix + 14, sy, ix + iw - 14, sy], fill=(200, 70, 60), width=5)
    scx, scy, r = ix + iw // 2, iy + 86, 24
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        star.append((scx + rr * math.cos(ang), scy + rr * math.sin(ang)))
    d.polygon(star, fill=(240, 200, 80))
    cap = "FORT HOOD, TEXAS — 5 DEC"
    cw = d.textlength(cap, font=f_src)
    d.text((ix + (iw - cw) / 2, iy + ih + 8), cap, font=f_src, fill=MUTED)
    sub = "First firing squad since WWII"
    sw = d.textlength(sub, font=f_src)
    d.text((ix + (iw - sw) / 2, iy + ih + 28), sub, font=f_src, fill=NAVY)

    # Card grid 3 x 2 (5 cards + editor's note box)
    gy = ly + lh + 12
    gap = 12
    card_w = (W - 2 * M - 2 * gap) // 3
    card_h = 282
    for idx, card in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        x = M + col * (card_w + gap)
        y0 = gy + row * (card_h + gap)
        d.rounded_rectangle([x, y0, x + card_w, y0 + card_h], radius=10, fill=(255, 253, 247), outline=(200, 192, 170), width=2)
        d.rectangle([x, y0, x + card_w, y0 + 28], fill=card["color"])
        d.text((x + 12, y0 + 5), card["tag"], font=f_tag, fill=(255, 255, 255))
        cy = y0 + 36
        for line in _wrap(d, card["headline"], f_card_h, card_w - 24):
            d.text((x + 12, cy), line, font=f_card_h, fill=INK)
            cy += 24
        cy += 4
        _icon(d, card["icon"], x + 12, cy, card_w - 24, 36, card["color"])
        cy += 42
        for line in _wrap(d, card["body"], f_card_b, card_w - 24):
            d.text((x + 12, cy), line, font=f_card_b, fill=(45, 45, 45))
            cy += 18
        d.line([x + 12, y0 + card_h - 30, x + card_w - 12, y0 + card_h - 30], fill=(220, 212, 190), width=1)
        d.text((x + 12, y0 + card_h - 22), card["source"], font=f_src, fill=MUTED)

    # Editor's note box in the 6th slot
    x = M + 2 * (card_w + gap)
    y0 = gy + (card_h + gap)
    d.rounded_rectangle([x, y0, x + card_w, y0 + card_h], radius=10, fill=NAVY)
    d.text((x + 14, y0 + 14), "HOW TO READ THIS PAGE", font=f_tag, fill=(240, 200, 80))
    notes = [
        "Every story was reported on",
        "6 Dec 2026; event dates are",
        "given in the text.",
        "",
        "Sources: AP, AFP, Reuters",
        "via The Manila Times, The",
        "Japan Times and Arab News.",
        "",
        "One lead story, five more —",
        "no story without a source.",
    ]
    ny = y0 + 50
    for line in notes:
        d.text((x + 14, ny), line, font=f_card_b, fill=(255, 255, 255))
        ny += 20
    d.line([x + 14, ny + 4, x + card_w - 14, ny + 4], fill=GOLD, width=2)
    d.text((x + 14, ny + 12), "THE WORLD TODAY · 6 DEC 2026", font=f_src, fill=(220, 220, 220))

    foot = "All stories reported 6 December 2026 (UTC).  ·  The World Today — one page, six sourced stories."
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, H - 28), foot, font=f_foot, fill=MUTED)

    parent = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(parent, exist_ok=True)
    img.save(output_path, format="PNG", optimize=True)
    return output_path


def fallback_copy(output_path):
    here = os.path.dirname(os.path.abspath(__file__))
    bundled = os.path.join(here, "entry.png")
    if not os.path.exists(bundled):
        raise FileNotFoundError("bundled entry.png not found next to main.py")
    parent = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(bundled, output_path)
    return output_path


def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    try:
        render(output_path)
    except Exception:
        fallback_copy(output_path)
    print(f"wrote {output_path}")


if __name__ == "__main__":
    main()
