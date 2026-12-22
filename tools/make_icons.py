# -*- coding: utf-8 -*-
"""生成「时简便签」图标：黑底 + 白色「简」字。
用法：python tools/make_icons.py  （需要 Pillow 和系统字体 msyhbd.ttc）
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "res")
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
DENSITIES = {
    "mdpi": 1.0,
    "hdpi": 1.5,
    "xhdpi": 2.0,
    "xxhdpi": 3.0,
    "xxxhdpi": 4.0,
}
BLACK = (0, 0, 0, 255)
WHITE = (255, 255, 255, 255)


def draw_glyph(draw, size, box, font_ratio):
    """在 box=(x0,y0,x1,y1) 里居中画白色「简」。"""
    font_size = int(min(box[2] - box[0], box[3] - box[1]) * font_ratio)
    font = ImageFont.truetype(FONT, font_size)
    left, top, right, bottom = draw.textbbox((0, 0), "简", font=font)
    w = right - left
    h = bottom - top
    cx = (box[0] + box[2]) / 2
    cy = (box[1] + box[3]) / 2
    draw.text((cx - w / 2 - left, cy - h / 2 - top), "简", font=font, fill=WHITE)


def rounded_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    radius = int(size * 0.22)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=BLACK)
    margin = int(size * 0.16)
    draw_glyph(draw, size, (margin, margin, size - margin, size - margin), 0.95)
    return img


def round_icon(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, size - 1, size - 1), fill=BLACK)
    margin = int(size * 0.18)
    draw_glyph(draw, size, (margin, margin, size - margin, size - margin), 0.95)
    return img


def foreground(size):
    # 自适应图标前景：透明底 + 居中白色「简」，落在 66/108 的安全区内
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    margin = int(size * (21 / 108.0))  # 108dp 画布里留 21dp 边距
    draw_glyph(draw, size, (margin, margin, size - margin, size - margin), 0.98)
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
