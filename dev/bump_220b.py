# -*- coding: utf-8 -*-
"""0.22.0 收尾（短行版本，避免长字符串换行问题）。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

s = open(ROOT + r"\index.js", encoding="utf-8").read()
s = s.replace("const VERSION = '0.21.0'", "const VERSION = '0.22.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.22.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.22.0 — 巨型序号与渐变高亮",
    "",
    "照着爆款文章《公众号排版器的饭碗，被一个 DeepSeek Harness 插件端了》的实测参数，补上两个排版元素。",
    "",
    "- **巨型序号** `::: num 01`，或 `::: num 01 ONE DESK` 带右侧小标签：",
    "  92px / 字重 900 / 斜体 / 字距 -3px / 行高 .82，上边距 56px、下边距 30px，颜色取序号配色第 4 色。",
    "  原文这个序号是纯文字而不是 SVG，参数直接读自它的内联样式。",
    "- **渐变高亮** `:grad[@4:文字]:`：linear-gradient(100deg, 主色 45%, 主色 18%)，1px 内边距 + 3px 圆角。",
    "- 元素库新增两个入口：行内美化 → 渐变高亮；结构 → 巨型序号。",
    "- docs/promo 推广文已改用这两个元素重新生成：6 个巨号、3 处渐变、3 个 SVG 装饰、5 处配图标记。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

rp = ROOT + r"\README.md"
r = open(rp, encoding="utf-8").read()
r = r.replace("6 组 42 个元素", "6 组 44 个元素")
add_row = "| 大号排版元素 | **巨型序号** `::: num 01`（92px 斜体）+ **渐变高亮** `:grad[@4:文字]:` |"
if "大号排版元素" not in r:
    marker = "| 装饰元素 | 18 个内置 + **自定义 SVG 上传**（块级 / 行内 / 分割线三种模式） |"
    assert marker in r
    r = r.replace(marker, marker + "\n" + add_row)
open(rp, "w", encoding="utf-8", newline="\n").write(r)
print("版本 / CHANGELOG / README 已更新")

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    [
        "git",
        "-c",
        "user.name=oWo1025",
        "-c",
        "user.email=liancai1025@163.com",
        "commit",
        "-q",
        "-m",
        "0.22.0: 新增巨型序号与渐变高亮，元素库两个入口，推广文改用新元素",
    ],
    cwd=ROOT,
    check=True,
)
print("committed")
