# -*- coding: utf-8 -*-
"""0.16.0：版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.15.0'", "const VERSION = '0.16.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.16.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.16.0 — 图标 / 默认可爱风 / 自定义配色",
    "",
    "- **撤销/重做换图标**：`↶` `↷` 换成 15px 回环箭头 SVG，按钮 27×27 居中、禁用态降到 40% 透明。",
    "- **默认外观改为「可爱风」**：首次打开（没有存过模板）时自动套用可爱风模板并载入它的示例正文，",
    "  一进来就是成品效果；已经选过模板的用户不受影响。",
    "- **自定义配色**：序号配色下拉新增「自定义」项，点开是调色面板——",
    "  色块走系统调色板（`input[type=color]`），也可以直接输入 `#rrggbb`、`#rgb` 或 `rgb(r,g,b)`；",
    "  支持增删（2–6 色）、恢复默认，存 localStorage。自定义色同样供 `@1`–`@6` 与 `@auto` 取色。",
    "  新增 `dev/test_palette.cjs`（8 条颜色解析 + 5 条接线断言）。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.16.0: 撤销重做改图标、默认可爱风模板、自定义配色（调色板/hex/rgb）"],
    cwd=ROOT,
    check=True,
)
print("0.16.0 ok")
