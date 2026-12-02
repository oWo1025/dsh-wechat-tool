# -*- coding: utf-8 -*-
"""0.24.1 收尾：提醒 workflow 文案、版本、changelog、提交。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

# 1) 提醒 workflow 里补一键脚本说明
p = ROOT + r"\.github\workflows\qr-reminder.yml"
s = open(p, encoding="utf-8").read()
old = "                '3. 提交并推送，关闭本 issue',"
if old in s:
    s = s.replace(
        old,
        "                '3. 双击 `dev/update-qr.cmd`（把新图拖到它上面）——会自动复制、提交、推送',",
    )
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok workflow")

# 2) 版本
s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.24.0'", "const VERSION = '0.24.1'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.24.1"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

# 3) changelog
lines = [
    "## 0.24.1 — 动效 bug 修复 + 元素库改版",
    "",
    "- **修复动态 SVG 不动**：白名单原来是大小写敏感的，而 HTML 解析器把 SVG 标签名小写化",
    "  （`animateTransform` → `animatetransform`），导致动画元素被当成未知标签**整段删除**。",
    "  现在标签与属性比较全部按小写进行，并补了 `lineargradient` / `textpath` / `marker` 等小写形式。",
    "- **「动效」入口移入元素库**，放在「自定义装饰」下方（不再占顶部按钮）。",
    "- **帮助按钮**从 `?` 改成「使用说明」；「查看二维码 ↗」改为品牌蓝 + 下划线 + 600 字重。",
    "- **元素库分组头改版**：`图标 + 名称 + 胶囊数字 + 箭头`；展开时图标与胶囊变主题色、数字变白。",
    "- 新增 `dev/update-qr.cmd`：把新二维码拖上去 → 自动复制到 `docs/wechat-qr.png` → 提交 → 推送。",
    "",
    "",
]
ch = ROOT + r"\CHANGELOG.md"
t = open(ch, encoding="utf-8").read()
head = "# Changelog\n\n"
t = head + "\n".join(lines) + t[len(head):]
open(ch, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.24.1: 修复动画标签大小写导致 SMIL 被删；动效入口移入元素库；帮助按钮与链接配色；分组头改版；新增一键更新二维码脚本"],
    cwd=ROOT,
    check=True,
)
print("committed")
