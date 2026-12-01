# -*- coding: utf-8 -*-
"""0.18.4：版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.18.3'", "const VERSION = '0.18.4'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.18.4"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.18.4 — 交流入口文案",
        "",
        "- 帮助浮层底部改成「插件交流群请 **查看二维码 ↗**」，点链接跳到 GitHub README 的「交流与反馈」章节。",
        "  和 dsh-cost-meter 的写法一致：说明文字 + 可点击链接，二维码图片在仓库里，不打包进插件。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.18.4: 帮助浮层交流入口改为「插件交流群请 查看二维码 ↗」"],
    cwd=ROOT,
    check=True,
)
print("0.18.4 ok")
