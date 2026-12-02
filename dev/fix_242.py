# -*- coding: utf-8 -*-
"""给 update-qr.ps1 加「源=目标」保护，并写 0.24.2 的版本与 changelog。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

p = ROOT + r"\dev\update-qr.ps1"
t = open(p, encoding="utf-8-sig").read()
OLD = "Copy-Item -LiteralPath $src -Destination $dest -Force\nStep \"已复制到 docs/wechat-qr.png\""
NEW = (
    "if ($src -eq $dest) {\n"
    "  Step \"源文件就是目标文件，跳过复制\"\n"
    "} else {\n"
    "  Copy-Item -LiteralPath $src -Destination $dest -Force\n"
    "  Step \"已复制到 docs/wechat-qr.png\"\n"
    "}"
)
assert t.count(OLD) == 1, t.count(OLD)
t = t.replace(OLD, NEW)
open(p, "w", encoding="utf-8-sig", newline="\r\n").write(t)
print("已加自身复制保护")

# 版本
s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.24.1'", "const VERSION = '0.24.2'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.24.2"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.24.2 — 动效面板就地展开 + 二维码脚本修复",
    "",
    "- **动效面板改为元素库内就地展开**：点「动效」在它下面展开模式选择、导入按钮与动效列表，",
    "  不再浮在右上角（和「自定义装饰」的展开方式一致）。",
    "- **修复 `update-qr.cmd` 闪退**：原脚本是 UTF-8 + LF 的 `.cmd`，cmd.exe 解析中文时会在第一个",
    "  代码块就报错退出。现在改成「`update-qr.cmd`（GBK + CRLF）调用 `update-qr.ps1`（UTF-8 BOM）」两层，",
    "  并加了源=目标保护、无变化跳过提交、`-WhatIf` 演练、`-NoPush` 只提交不推送。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
txt = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
txt = head + "\n".join(lines) + txt[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(txt)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.24.2: 动效面板改为元素库内展开；修复 update-qr.cmd 闪退（GBK/CRLF + PS1 主体）"],
    cwd=ROOT,
    check=True,
)
print("committed")
