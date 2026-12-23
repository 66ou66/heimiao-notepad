# -*- coding: utf-8 -*-
"""生成「黑喵便签」应用图标：来自 tools/icon_src.png（黑猫像素风，白底）。
用法：python tools/make_icons.py  （需要 Pillow）
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "res")
SRC = os.path.join(ROOT, "tools", "icon_src.png")

DENSITIES = {
    "mdpi": 1.0,
    "hdpi": 1.5,
    "xhdpi": 2.0,
    "xxhdpi": 3.0,
    "xxxhdpi": 4.0,
}
# 自适应图标 108dp 画布：猫图占 62%，保证耳朵落在 72dp 可见圆内、66dp 安全区附近
FOREGROUND_SCALE = 0.62


def load_src():
    return Image.open(SRC).convert("RGBA")


def legacy_icon(size):
    # 直接缩放（白底方图），保留像素风
    return load_src().resize((size, size), Image.LANCZOS)


def round_icon(size):
    img = load_src().resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    img.putalpha(mask)
    return img


def foreground(size):
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    side = int(round(size * FOREGROUND_SCALE))
    cat = load_src().resize((side, side), Image.LANCZOS)
    offset = (size - side) // 2
    canvas.alpha_composite(cat, (offset, offset))
    return canvas


for name, factor in DENSITIES.items():
    folder = os.path.join(RES, "mipmap-" + name)
    os.makedirs(folder, exist_ok=True)
    legacy = int(48 * factor)
    fg = int(108 * factor)
    legacy_icon(legacy).save(os.path.join(folder, "ic_launcher.png"))
    round_icon(legacy).save(os.path.join(folder, "ic_launcher_round.png"))
    foreground(fg).save(os.path.join(folder, "ic_launcher_foreground.png"))
    print(name, legacy, fg)
print("icons done")
