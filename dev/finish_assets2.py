# -*- coding: utf-8 -*-
"""补三张截图：重命名、更新清单与 README，并生成市场条目 YAML。"""
import io
import json
import os
import sys

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
SHOTS = os.path.join(ROOT, "assets", "screenshots")

renames = {
    "文风指纹.png": "06-style-fingerprint.png",
    "去AI味.png": "07-ai-smell.png",
    "使用说明.png": "08-guide.png",
}
for old, new in renames.items():
    src, dst = os.path.join(SHOTS, old), os.path.join(SHOTS, new)
    if os.path.exists(src):
        if os.path.exists(dst):
            os.remove(dst)
        os.rename(src, dst)
        print("rename:", old, "->", new)

# 清单：8 张，按展示顺序
meta = [
    ("01-workbench.png", "工作台全貌", "左元素库 / 中 Markdown / 右 677px 预览，底栏显示体积与体检结果"),
    ("02-elements.png", "元素库分组展开", "分组头为「图标 + 名称 + 胶囊数字」，展开时图标与数字变主题色"),
    ("03-motion.png", "动效（动态 SVG）", "导入带 SMIL 的 SVG，三档模式 + 插入正文 / 复制动效代码"),
    ("04-calendar.png", "排期日历", "把文稿拖到日期格子完成排期，同一天可放多篇"),
    ("05-palette.png", "自定义配色", "四色一组，支持系统取色或直接填 #rrggbb"),
    ("06-style-fingerprint.png", "文风指纹", "导入 1–5 篇旧稿，统计句长、人称、惯用词，生成改写指令"),
    ("07-ai-smell.png", "去 AI 味与体检", "10 条确定性规则命中后给出建议，可一键定位到原文"),
    ("08-guide.png", "使用说明", "内置三分钟上手与常见问题，底部是交流群入口"),
]

shots = []
for name, title, desc in meta:
    p = os.path.join(SHOTS, name)
    if not os.path.exists(p):
        print("缺图，跳过:", name)
        continue
    with Image.open(p) as im:
        w, h = im.size
    shots.append({"file": f"assets/screenshots/{name}", "title": title, "description": desc, "width": w, "height": h})

manifest = {"name": "公众号助手 · dsh-wechat-tool", "version": "0.28.0", "screenshots": shots}
with open(os.path.join(ROOT, "screenshots.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("screenshots.json:", len(shots), "张")

# README：补第二块表格
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "06-style-fingerprint" not in r:
    block = (
        "| 文风指纹 | 去 AI 味与体检 |\n"
        "|---|---|\n"
        "| ![文风指纹](assets/screenshots/06-style-fingerprint.png) | ![去 AI 味](assets/screenshots/07-ai-smell.png) |\n\n"
        "| 使用说明 |\n"
        "|---|\n"
        "| ![使用说明](assets/screenshots/08-guide.png) |\n\n"
    )
    anchor = "\n## "
    i = r.find(anchor)
    assert i > 0
    r = r[:i] + block + r[i:]
    open(rd, "w", encoding="utf-8", newline="\n").write(r)
    print("README 补充 3 张截图")

# 市场条目
entry = """\
# Catalog entry for https://github.com/oWo1025/dsh-wechat-tool
#
# Rules this entry follows (see the catalog's contributing.md):
#   - `url` matches the repository exactly.
#   - `category` is `ui`: the plugin is a full-page sidebar workbench for typesetting.
#   - `description.en` states what the plugin does, without superlatives.
#   - `icon` points at a GitHub-hosted raster image in the repo.
#   - No value contains ": ", so no quoting is needed.

url: https://github.com/oWo1025/dsh-wechat-tool
name: oWo1025/dsh-wechat-tool
category: ui
description:
  en: >-
    WeChat official-account typesetting workbench that turns Markdown into inline-styled
    rich text you can paste into the WeChat editor, with 44 elements, 18 SVG decorations,
    five article templates, per-article scheduling, a writing-voice profile, AI-cliche
    checks and a size budget for the 10 MB limit.
  zh: 公众号排版工作台：把 Markdown 变成可直接粘贴到微信编辑器的内联样式富文本，含 44 个元素、18 个 SVG 装饰、5 套模板、多文稿排期、文风指纹、去 AI 味与体积体检。
icon: https://raw.githubusercontent.com/oWo1025/dsh-wechat-tool/main/assets/icon-180.png
"""
fork_entry = r"E:\dsh\awesome-fork\data\plugins\oWo1025__dsh-wechat-tool.yml"
os.makedirs(os.path.dirname(fork_entry), exist_ok=True)
with open(fork_entry, "w", encoding="utf-8", newline="\n") as f:
    f.write(entry)
print("已写入市场条目:", fork_entry)
