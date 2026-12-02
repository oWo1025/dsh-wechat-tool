# -*- coding: utf-8 -*-
"""把 icon.svg 的几何按 4 倍超采样重绘成 180x180 的位图（Pillow，无需浏览器）。"""
import io
import os
import sys

from PIL import Image, ImageDraw

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SS = 4                 # 超采样倍数
SIZE = 180
S = SIZE * SS          # 工作画布
SCALE = S / 24.0       # svg 24 单位 → 工作画布

BRAND = (77, 107, 254, 255)   # #4d6bfe
WHITE = (255, 255, 255, 255)

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def box(x, y, w, h):
    return [x * SCALE, y * SCALE, (x + w) * SCALE, (y + h) * SCALE]


# 圆角底：整块品牌色，圆角 20%（iOS 图标观感）
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=BRAND)


def stroke(points, width, close=False):
    pts = [(x * SCALE, y * SCALE) for x, y in points]
    if close:
        pts.append(pts[0])
    d.line(pts, fill=WHITE, width=int(width * SCALE), joint="curve")
    # 手动画圆头，保证端点圆润
    r = width * SCALE / 2
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)


def rounded_rect_outline(x, y, w, h, radius, width):
    d.rounded_rectangle(box(x, y, w, h), radius=int(radius * SCALE), outline=WHITE, width=int(width * SCALE))


# 文档框
rounded_rect_outline(3.6, 2.6, 12.4, 18.8, 2.6, 1.7)
# 三条文本线
stroke([(6.6, 7.2), (13.0, 7.2)], 1.5)
stroke([(6.6, 10.4), (13.0, 10.4)], 1.5)
stroke([(6.6, 13.6), (10.0, 13.6)], 1.5)
# 铅笔
stroke([(17.6, 8.6), (20.2, 11.2), (14.8, 16.6), (12.0, 17.0), (12.4, 14.2)], 1.6, close=True)

out = img.resize((SIZE, SIZE), Image.LANCZOS)
dest = r"E:\dsh\wechat-tool\assets\icon-180.png"
os.makedirs(os.path.dirname(dest), exist_ok=True)
out.save(dest, "PNG")
print("已生成:", dest, os.path.getsize(dest), "B", out.size)
