# -*- coding: utf-8 -*-
"""推广文配图：从现有截图裁出 5 张正文用图，并把文章里的占位标记换成对应的图。"""
import io
import os
import re
import sys

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
SHOTS = os.path.join(ROOT, "assets", "screenshots")
OUT = os.path.join(ROOT, "docs", "promo", "img")
os.makedirs(OUT, exist_ok=True)

# 序号 → (源文件, 目标宽度)
plan = [
    ("01-workbench.png", "01-workbench.png", 1200),
    ("02-elements.png", "02-elements.png", 1200),
    ("03-motion.png", "03-motion.png", 1200),
    ("04-calendar.png", "04-calendar.png", 1000),
    ("05-style.png", "06-style-fingerprint.png", 900),
]

for target, source, width in plan:
    src = os.path.join(SHOTS, source)
    if not os.path.exists(src):
        print("缺图:", source)
        continue
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width > width:
            h = round(im.height * width / im.width)
            im = im.resize((width, h), Image.LANCZOS)
        dest = os.path.join(OUT, target)
        im.save(dest, "PNG", optimize=True)
        print(f"{target}  {im.width}x{im.height}  {os.path.getsize(dest)//1024} KB")

# 改文章里的 5 处配图标记，让描述与实际图片一致
md_path = os.path.join(ROOT, "docs", "promo", "article.md")
md = open(md_path, encoding="utf-8").read()

repl = [
    (
        r"::: note\n\*\*【配图 1】\*\*[^\n]*\n:::",
        "::: note\n**【配图 1】** `img/01-workbench.png` — 工作台三栏（左元素库 / 中 Markdown / 右 677px 预览）\n:::",
    ),
    (
        r"::: note\n\*\*【配图 2】\*\*[^\n]*\n:::",
        "::: note\n**【配图 2】** `img/02-elements.png` — 元素库展开：分组图标 + 胶囊数字，展开时变主题色\n:::",
    ),
    (
        r"::: note\n\*\*【配图 3】\*\*[^\n]*\n:::",
        "::: note\n**【配图 3】** `img/03-motion.png` — 动效面板：三档模式 + 插入正文 / 复制动效代码\n:::",
    ),
    (
        r"::: note\n\*\*【配图 4】\*\*[^\n]*\n:::",
        "::: note\n**【配图 4】** `img/04-calendar.png` — 排期日历：拖到日期格子完成排期\n:::",
    ),
    (
        r"::: note\n\*\*【配图 5】\*\*[^\n]*\n:::",
        "::: note\n**【配图 5】** `img/05-style.png` — 文风指纹：导入旧稿 → 统计 → 生成改写指令\n:::",
    ),
]
for pat, new in repl:
    md, n = re.subn(pat, new, md)
    print(("ok " if n == 1 else "!! ") + pat[:24], n)

open(md_path, "w", encoding="utf-8", newline="\n").write(md)

# 重新渲染正文与成品页
node = os.environ["DSH_NODE_EXECUTABLE"]
import subprocess

r = subprocess.run([node, os.path.join(ROOT, "docs", "promo", "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])

body = open(os.path.join(ROOT, "docs", "promo", "body.html"), encoding="utf-8").read()
page_path = os.path.join(ROOT, "docs", "promo", "promo.html")
old = open(page_path, encoding="utf-8").read()
head, _, tail = old.partition('<div class="paper" id="paper">')
rest = tail.split("</div>", 1)[1]
page = head + '<div class="paper" id="paper">' + body + "</div>" + rest
open(page_path, "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page), "| 正文:", len(body))
