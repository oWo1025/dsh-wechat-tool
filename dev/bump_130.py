# -*- coding: utf-8 -*-
"""0.13.0：版本与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.12.1'", "const VERSION = '0.13.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.13.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.13.0 — 视觉对齐 dsh-media-desk",
    "",
    "看完 `dsh-media-desk`（自媒体工作台）的样式后，抄了它四个做法：",
    "",
    "- **语义 token 映射**：在 `.wt-root` 里把颜色一次性映射到 DSH 语义 token",
    "  （`label-primary/secondary/tertiary/caption`、`border-l2/l4`、`button-primary-fill/hover`、",
    "  `interactive-bg-hover/active`），组件只引用本地变量，明暗主题由宿主负责。",
    "- **阴影用宿主 elevation**：5 处自造阴影换成 `--dsw-elevation-soft` / `-prominent`，",
    "  和宿主其它卡片同一个光源，不再自己调灰度。",
    "- **字体用 `--dsw-font-family`**；主按钮用 `button-primary-fill/hover`，并补 `:active` 态。",
    "- **胶囊 + 发丝边**：徽标圆角改 999px；浮层加 `inset 0 0 0 .5px` 发丝边，1px 边框的厚重感没有了。",
    "",
    "另外把预览空状态从一行灰字改成「图标 + 标题 + 提示」。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)
print("0.13.0 ok")
