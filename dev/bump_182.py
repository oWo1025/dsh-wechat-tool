# -*- coding: utf-8 -*-
"""0.18.2：版本、changelog、README 章节。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.18.1'", "const VERSION = '0.18.2'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.18.2"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.18.2 — 交流与反馈入口",
        "",
        "- 帮助浮层（右上角 `?`）底部加一行「交流与反馈 ↗」，链到仓库 README 的锚点。",
        "  做法和 dsh-cost-meter 一致：普通 `<a target=\"_blank\" rel=\"noopener noreferrer\">`，",
        "  二维码图片放仓库里，不打包进插件、不弹窗、不打断使用。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

r = ROOT + r"\README.md"
m = open(r, encoding="utf-8").read()
section = "\n".join(
    [
        "## 交流与反馈",
        "",
        "用得顺手或不顺手，都欢迎直接提 [Issue](https://github.com/oWo1025/dsh-wechat-tool/issues)。",
        "",
        "也可以加微信交流群，二维码放在下面（把图片存成 `docs/wechat-qr.png` 就会显示）：",
        "",
        "![交流群二维码](docs/wechat-qr.png)",
        "",
        "<!--",
        "维护提示：",
        "1. 二维码图片放 docs/wechat-qr.png，本文件会自动引用；",
        "2. 群码 7 天过期，过期前换图即可，链接不用改；",
        "3. 插件里的「交流与反馈」按钮就指向本节的锚点 #交流与反馈。",
        "-->",
        "",
        "",
    ]
)
anchor = "## 许可"
assert m.count(anchor) == 1
m = m.replace(anchor, section + anchor)
open(r, "w", encoding="utf-8", newline="\n").write(m)
print("0.18.2 ok")
