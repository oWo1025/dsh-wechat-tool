# -*- coding: utf-8 -*-
"""0.18.0：排期日历 + README 重写；版本、changelog、提交、推送。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

# 版本
p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.17.0'", "const VERSION = '0.18.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.18.0"
if "docs" not in d["files"]:
    d["files"].append("docs")
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.18.0 — 排期日历 + README 重写",
    "",
    "### 排期日历",
    "",
    "- 顶部新增 `📅` 按钮，打开**月视图**：周一开头、标出今天、可翻月份、一键回到本月。",
    "- 把文稿**拖到日期格子**上即可排期，同一天可放多篇；双击格子里的文稿取消排期。",
    "- 底部列出所有「未排期」文稿，同样是可拖拽的胶囊。",
    "- `⋯` 管理浮层里每篇文稿多了一个日期输入框，也可以直接点选日期。",
    "- 排期数据写在多文稿的 `date` 字段（`YYYY-MM-DD`，按本机时区），随备份一起导出。",
    "",
    "### README",
    "",
    "- 整体重写：badges、SVG 主视觉、安装方式、三分钟上手、功能分四组表格、快捷键、数据位置、",
    "  设计取舍、已知限制、架构、踩坑清单、路线图、参考项目。",
    "- 新增 `docs/hero.svg` 主视觉（纯 SVG，无外部依赖）。",
    "- 修正安装命令里的仓库名（`dsh-wechat-tool`）并说明包名与仓库名的区别。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.18.0: 排期日历（月视图 + 拖拽排期）、README 重写 + SVG 主视觉"],
    cwd=ROOT,
    check=True,
)
print("0.18.0 committed")
