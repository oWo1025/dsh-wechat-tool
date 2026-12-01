# -*- coding: utf-8 -*-
"""0.18.3：白屏修复 + 错误边界；版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.18.2'", "const VERSION = '0.18.3'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.18.3"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = "\n".join(
    [
        "## 0.18.3 — 修复面板白屏",
        "",
        "- **根因**：0.17.0 把 `paletteOpen` 改成 `pop === 'palette'`，但这行写在 `const [pop, setPop]` **之前**，",
        "  `const` 的暂时性死区让首屏渲染抛 `Cannot access 'pop' before initialization`，整页白屏。",
        "  已把它移到 `pop` 声明之后。",
        "- **加错误边界** `PanelBoundary`：以后渲染期再抛错，会显示错误标题、堆栈、「复制错误信息 / 重试 / 关闭」，",
        "  而不是留一片空白让人无从下手。",
        "- `dev/smoke.cjs` 的 React 桩补上 `Component` 基类（错误边界是类组件）。",
        "",
        "",
    ]
)
t = head + entry + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.18.3: 修复 paletteOpen 的 TDZ 白屏，加面板错误边界"],
    cwd=ROOT,
    check=True,
)
print("0.18.3 ok")
