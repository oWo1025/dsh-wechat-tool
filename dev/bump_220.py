# -*- coding: utf-8 -*-
"""0.22.0：新增巨型序号与渐变高亮；更新版本、changelog、README。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# 版本
p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.21.0'", "const VERSION = '0.22.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.22.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

# CHANGELOG
ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.22.0 — 巨型序号与渐变高亮",
        "",
        "照着一篇爆款公众号文章（标题《公众号排版器的饭碗，被一个 DeepSeek Harness 插件端了，已开源》）的实测参数，
补上两个原来做不到的排版元素。",
        "",
        "- **巨型序号** `::: num 01` 或 `::: num 01 ONE DESK`：",
        "  `92px / font-weight 900 / italic / letter-spacing -3px / line-height .82`，",
        "  上边距 56px、下边距 30px，颜色取序号配色的第 4 色；第二段文字会渲染成右侧 11px 小标签。",
        "  （原文这个序号是**纯文字**，不是 SVG——参数就是从它的内联样式里读出来的。）",
        "- **渐变高亮** `:grad[@4:文字]:`：`linear-gradient(100deg, 主色 45%, 主色 18%)` + 1px 内边距 + 3px 圆角，",
        "  仿原文的暖色荧光笔；用 `@1`–`@6` 取自定义配色。",
        "- 元素库新增两个入口：**行内美化 → 渐变高亮**、**结构 → 巨型序号**。",
        "- `docs/promo/` 的推广文已改用这两个元素重新生成（6 个巨号、3 处渐变）。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

# README：元素数 42 → 44，并补一句能力说明
rp = ROOT + r"\README.md"
r = open(rp, encoding="utf-8").read()
r = r.replace("6 组 42 个元素", "6 组 44 个元素")
r = r.replace(
    "| 装饰元素 | 18 个内置 + **自定义 SVG 上传**（块级 / 行内 / 分割线三种模式） |",
    "| 装饰元素 | 18 个内置 + **自定义 SVG 上传**（块级 / 行内 / 分割线三种模式） |\n"
    "| 大号排版元素 | **巨型序号** `::: num 01`（92px 斜体）+ **渐变高亮** `:grad[@4:文字]:` |",
)
open(rp, "w", encoding="utf-8", newline="\n").write(r)
print("README/CHANGELOG/版本 已更新")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.22.0: 新增巨型序号 ::: num 与渐变高亮 :grad[]，元素库加两个入口，推广文改用新元素"],
    cwd=ROOT,
    check=True,
)
print("0.22.0 committed")
