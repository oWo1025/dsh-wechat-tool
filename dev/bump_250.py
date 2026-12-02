# -*- coding: utf-8 -*-
"""收尾：遮罩统一用 token；版本、changelog、提交。"""
import io
import json
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()
n = s.count("rgba(15,17,20,.32)")
s = s.replace("rgba(15,17,20,.32)", "var(--dsw-alias-bg-mask-1,rgba(15,17,20,.32))")
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("遮罩 token 替换:", n, "处")

# 版本
s2 = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.24.3'", "const VERSION = '0.25.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s2)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.25.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.25.0 — 英文界面与深色 token 修正",
    "",
    "上架前的第一批打磨，全部是「不改逻辑」的展示层修复。",
    "",
    "- **英文界面不再半截中文**：元素库分组名、去 AI 味的规则名与建议、日历标题（`2026-12`）、",
    "  字数单位（`2418 chars`）都走映射；没收录的词条退回中文，不会出现空白。",
    "- **深色 token 名纠正**：`state-error` → `state-error-primary`、`state-warning` → `state-warn-primary`、",
    "  品牌色补上宿主实际使用的 `brand-primary-new-colorprimary-new-color`（双写名）。原来这些名字在宿主里",
    "  并不存在，等于一直吃 fallback 常量色，换肤不跟随。",
    "- **遮罩统一**：弹窗背景改用 `--dsw-alias-bg-mask-1`，深色下能看出是模态。",
    "- **根节点加 `color-scheme: light dark`**：日期选择器等原生控件在深色下不再发黑。",
    "",
    "### 说明：`/state` 乐观并发（rev）本轮没有做",
    "",
    "原计划用 `rev` + 409 做双窗口冲突提示，但这条路径**没有自动化测试手段**（需要两个窗口并发写），",
    "按「不引入 bug」的要求先不做，留到有集成测试再说。目前多文稿已经走 localStorage 分片 + storage 事件同步，",
    "跨窗口覆盖的面已经很小。",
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
     "0.25.0: 英文界面补齐 + 深色 token 名纠正 + 遮罩 token + color-scheme"],
    cwd=ROOT,
    check=True,
)
print("committed")
