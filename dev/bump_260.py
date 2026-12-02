# -*- coding: utf-8 -*-
"""B 批次收尾：版本、changelog、提交并推送。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.25.0'", "const VERSION = '0.26.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.26.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.26.0 — 键盘可达与弹窗修复",
    "",
    "- **下拉框可以用键盘了**：`↑↓` 移动、`Home/End` 跳首尾、`Enter/空格` 选中、`Esc` 关闭；",
    "  并补了 `aria-haspopup` / `aria-expanded`。之前只能用鼠标点。",
    "- **对话框焦点管理**：打开即聚焦第一个按钮，`Tab` 在框内循环，关闭后焦点还原到触发元素，",
    "  补 `aria-label`。",
    "- **修复 hook 顺序隐患**：`ConfirmDialog` 原来在 hooks 之前早退，新加的 `useEffect` 会让",
    "  挂载/卸载时 hook 数量变化（React 会报错），已拆成「外层判空 + 内层实现」两层。",
    "- **弹窗宽度自适应**：`380px` / `400px` / `340px` 三处改成 `min(…, calc(100% - 24px))`，窄窗口不再出血。",
    "- **底栏可换行**：`flex-wrap`，窄窗口下按钮不再被挤掉。",
    "- **隐藏的文件输入不进 Tab**：5 处 `input[type=file]` 加 `tabIndex=-1` + `aria-hidden`。",
    "- **提示区播报**：复制结果等 `role=status` + `aria-live=polite`，读屏能听到。",
    "- **改名有按钮了**：文稿列表新增「改名」，不再只能双击。",
    "",
    "### 仍未做",
    "",
    "- `/state` 乐观并发（rev）：缺两窗口并发写的集成测试，等测试补上再做。",
    "- 体检面板展开/定位：仍是 2 条摘要，未做逐条定位。",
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
     "0.26.0: 下拉框键盘操作、弹窗焦点管理、宽度自适应、底栏换行、隐藏 input 与 aria-live、改名按钮"],
    cwd=ROOT,
    check=True,
)
print("committed")
