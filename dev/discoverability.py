# -*- coding: utf-8 -*-
"""改分类到 docs，重写市场描述（关键词密度对齐竞品），同步 npm keywords 与 README 首段。"""
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
FORK_ENTRY = r"E:\dsh\awesome-fork\data\plugins\oWo1025__dsh-wechat-tool.yml"

ZH = (
    "公众号排版工作台：把 Markdown 变成可直接粘贴进微信编辑器的内联样式富文本。"
    "44 个可插入元素（标题、引用、卡片、序号、表格）、18 个 SVG 装饰与自定义 SVG 上传、"
    "5 套整篇文章模板、字号 14–17px 与自定义配色、多文稿管理加排期日历、"
    "文风指纹（导入旧稿统计句长与人称，生成改写指令）、去 AI 味 10 条确定性规则并定位到原文、"
    "以及针对公众号 10 MB 正文上限的实时体积体检。"
    "支持导入 Markdown / HTML / TXT、读剪贴板、从对话一键取用 AI 回复；"
    "还能导入带 SMIL 动画的 SVG，走独立动效代码通道投递。纯浏览器端、零运行时依赖。"
)

EN = (
    "WeChat Official Account typesetting workbench for DeepSeek Harness: turns Markdown into "
    "fully inline-styled rich text that can be pasted straight into the WeChat editor and survive "
    "the platform's sanitizer. It ships 44 insertable elements (headings, quotes, cards, numbered "
    "badges, tables), 18 built-in SVG decorations plus custom SVG upload, five whole-article "
    "templates, 14-17px body sizing and custom colour palettes, multi-draft management with a "
    "scheduling calendar, a writing-voice profile built from the author's own past articles that "
    "emits a rewrite instruction, ten deterministic AI-cliche checks with jump-to-source, and a "
    "live size budget for the 10 MB body limit. Imports Markdown, HTML, plain text or clipboard "
    "content and can pull any assistant reply into the draft. Animated SVG (SMIL) import is "
    "supported through a separate code channel. Pure browser-side, zero runtime dependencies."
)

entry = f"""\
# Catalog entry for https://github.com/oWo1025/dsh-wechat-tool
#
# Rules this entry follows (see the catalog's contributing.md):
#   - `url` matches the repository exactly.
#   - `category` is `docs`: it typesets documents for WeChat articles (same bucket as the other
#     WeChat typesetting workbenches), rather than a generic UI widget.
#   - `description` states what the plugin does, feature by feature, without superlatives.
#   - `icon` points at a GitHub-hosted raster image in the repo.
#   - No value contains ": ", so no quoting is needed.

url: https://github.com/oWo1025/dsh-wechat-tool
name: oWo1025/dsh-wechat-tool
category: docs
description:
  en: >-
    {EN}
  zh: >-
    {ZH}
icon: https://raw.githubusercontent.com/oWo1025/dsh-wechat-tool/main/assets/icon-180.png
"""

with open(FORK_ENTRY, "w", encoding="utf-8", newline="\n") as f:
    f.write(entry)
print("市场条目已重写（category: docs）")

# package.json：npm 搜索靠 description + keywords
pkg_path = os.path.join(ROOT, "package.json")
d = json.load(open(pkg_path, encoding="utf-8"))
d["description"] = "公众号排版工作台：Markdown 转公众号内联样式，44 元素 / 18 SVG / 5 模板 / 排期 / 文风指纹 / 体积体检"
d["keywords"] = [
    "dsh-plugin",
    "wechat",
    "wechat-mp",
    "公众号",
    "公众号排版",
    "微信排版",
    "markdown",
    "typesetting",
    "inline-styles",
    "富文本",
    "svg-decoration",
    "templates",
    "scheduling",
]
with open(pkg_path, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("package.json description + keywords 已更新")

# README 首段：把关键词写进去（市场与搜索引擎都读这段）
rd = os.path.join(ROOT, "README.md")
r = open(rd, encoding="utf-8").read()
if "公众号排版工作台" not in r.split("\n---")[0]:
    lines = r.split("\n")
    insert_at = None
    for i, line in enumerate(lines[:40]):
        if line.startswith("# "):
            insert_at = i + 1
            break
    assert insert_at is not None
    blurb = [
        "",
        "> **公众号排版工作台**：Markdown → 微信内联样式富文本，一键「复制到公众号」粘贴即成品。",
        "> 44 个元素 · 18 个 SVG 装饰 · 5 套模板 · 多文稿排期 · 文风指纹 · 去 AI 味 · 10 MB 体积体检 · 动态 SVG。",
        "> 纯浏览器端渲染，零运行时依赖。",
        "",
    ]
    lines[insert_at:insert_at] = blurb
    open(rd, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("README 首段已加关键词摘要")
