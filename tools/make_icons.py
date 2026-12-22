# -*- coding: utf-8 -*-
"""生成「时简便签」图标：白底 + 黑色「简」字，按黄金分割比例排版。
用法：python tools/make_icons.py  （需要 Pillow 和系统字体 msyhbd.ttc）

比例：
  - 字高（视觉高度）= 图标边长的 1/φ ≈ 0.618（传统图标），四周留白 = (1-0.618)/2 ≈ 0.191
  - 圆角半径 = 边长 / φ³ ≈ 0.236（接近 iOS squircle 的手感）
  - 自适应图标前景：字高 = 画布 / φ² ≈ 0.382，稳落在 66/108 的安全区内
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "res")
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

PHI = (1 + 5 ** 0.5) / 2
GLYPH_RATIO = 1 / PHI        # 0.618
RADIUS_RATIO = 1 / PHI ** 3  # 0.236
ADAPTIVE_GLYPH = 1 / PHI ** 2  # 0.382

DENSITIES = {
    "mdpi": 1.0,
    "hdpi": 1.5,
    "xhdpi": 2.0,
    "xxhdpi": 3.0,
    "xxxhdpi": 4.0,
}
INK = (0, 0, 0, 255)
PAPER = (255, 255, 255, 255)


def draw_glyph(draw, size, target_h, center_x=None, center_y=None):
    """画一个视觉高度为 target_h 的黑色「简」，按字形包围盒居中。"""
    # 先用一个小字号量出 bbox 相对比例，再反推需要的字号
    probe = ImageFont.truetype(FONT, 200)
    left, top, right, bottom = draw.textbbox((0, 0), "简", font=probe)
    ratio = (bottom - top) / 200.0
    font_size = max(1, int(round(target_h / ratio)))
    font = ImageFont.truetype(FONT, font_size)
    left, top, right, bottom = draw.textbbox((0, 0), "简", font=font)
    w = right - left
    h = bottom - top
    cx = size / 2 if center_x is None else center_x
    cy = size / 2 if center_y is None else center_y
    draw.text((cx - w / 2 - left, cy - h / 2 - top), "简", font=font, fill=INK)


def rounded_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((0, 0, size - 1, size - 1),
                           radius=int(size * RADIUS_RATIO), fill=PAPER)
    draw_glyph(draw, size, size * GLYPH_RATIO)
    return img


def round_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, size - 1, size - 1), fill=PAPER)
    draw_glyph(draw, size, size * GLYPH_RATIO)
    return img


def foreground(size):
    # 自适应图标前景：透明底 + 居中黑色「简」，白底由 ic_launcher_background 提供
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw_glyph(draw, size, size * ADAPTIVE_GLYPH)
    return img


for name, factor in DENSITIES.items():
    folder = os.path.join(RES, "mipmap-" + name)
    os.makedirs(folder, exist_ok=True)
    legacy = int(48 * factor)
    fg = int(108 * factor)
    rounded_icon(legacy).save(os.path.join(folder, "ic_launcher.png"))
    round_icon(legacy).save(os.path.join(folder, "ic_launcher_round.png"))
    foreground(fg).save(os.path.join(folder, "ic_launcher_foreground.png"))
    print(name, legacy, fg)
print("icons done")
