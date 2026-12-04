#!/usr/bin/env python3
"""Makes src/assets/share.png, the 1200x630 picture shown when a page link is posted."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n, s: ImageFont.truetype(os.path.join(ROOT, 'tools', 'fonts', n + '.ttf'), s)
NAVY, IVORY, GOLD, MIST, LINE = (20, 48, 79), (247, 244, 238), (184, 146, 74), (185, 199, 214), (47, 77, 112)
SC = 2
W, H = 1200 * SC, 630 * SC
im = Image.new('RGB', (W, H), NAVY)
d = ImageDraw.Draw(im)
cx, cy = 930 * SC, 250 * SC
for i in range(12):
    rx, ry = (26 + i * 38) * SC, (20 + i * 30) * SC
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=LINE, width=2 * SC // 2 + 1)
# dotted signal path
import math
pts = []
for k in range(0, 101):
    t = k / 100
    x = (1 - t) ** 3 * 700 + 3 * (1 - t) ** 2 * t * 760 + 3 * (1 - t) * t ** 2 * 860 + t ** 3 * 930
    y = (1 - t) ** 3 * 640 + 3 * (1 - t) ** 2 * t * 520 + 3 * (1 - t) * t ** 2 * 300 + t ** 3 * 250
    pts.append((x * SC, y * SC))
for x, y in pts[::4]:
    d.ellipse([x - 2.2 * SC, y - 2.2 * SC, x + 2.2 * SC, y + 2.2 * SC], fill=GOLD)
d.ellipse([cx - 11 * SC, cy - 11 * SC, cx + 11 * SC, cy + 11 * SC], fill=GOLD)
x0 = 84 * SC
d.text((x0, 96 * SC), 'GET REAL INTEGRATIVE HEALTH', font=F('Jost-Medium', 20 * SC), fill=GOLD, spacing=0)
d.line([x0, 140 * SC, x0 + 64 * SC, 140 * SC], fill=GOLD, width=2 * SC)
d.text((x0, 190 * SC), "I don't treat symptoms.", font=F('EBGaramond-Regular', 74 * SC), fill=IVORY)
d.text((x0, 278 * SC), 'I read signals', font=F('EBGaramond-Italic', 74 * SC), fill=IVORY)
w = d.textlength('I read signals', font=F('EBGaramond-Italic', 74 * SC))
d.text((x0 + w, 278 * SC), '.', font=F('EBGaramond-Regular', 74 * SC), fill=GOLD)
d.text((x0, 430 * SC), 'Integrative health with Maria Providencia Castro', font=F('Jost-Regular', 26 * SC), fill=MIST)
d.text((x0, 472 * SC), 'Free guides  ·  Consultations over Google Meet', font=F('Jost-Regular', 22 * SC), fill=MIST)
im = im.resize((1200, 630), Image.LANCZOS)
im.save(os.path.join(ROOT, 'src', 'assets', 'share.png'), optimize=True)
print('wrote src/assets/share.png')
