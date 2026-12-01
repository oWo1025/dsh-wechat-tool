# -*- coding: utf-8 -*-
"""0.17.0：版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.16.0'", "const VERSION = '0.17.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.17.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.17.0 — 多文稿 / 配色互斥 / 色标序号",
    "",
    "### 多文稿",
    "",
    "- 顶部新增「文稿」下拉：切换、`＋` 新建、`⋯` 管理（双击改名、× 删除）。",
    "  默认命名为「文稿 1」「文稿 2」，可改成任意名字；存在 localStorage，最多 40 篇。",
    "- **导入时按场景分流**：只有 0–1 篇时行为和以前一致；有 2 篇以上时弹出文稿选择框",
    "  （列出名称与字数），也可以选「新建文稿并导入」。",
    "- 导入进已有内容的文稿时，照旧问「替换原文 / 追加文本 / 取消」。",
    "- 编辑时当前正文实时写回所属文稿；切换文稿会先保存当前这篇。",
    "",
    "### 交互",
    "",
    "- **自定义配色弹窗纳入统一浮层**：打开它再点文风/更多/问号会自动收起，不再互相遮挡。",
    "- **配色块标了序号**：每行前显示 `@1` `@2` …，和正文里 `@1–@6`、`@auto` 的取色对应上。",
    "- 去掉中间列的「示例文稿」按钮（整篇模板已经覆盖这个用途）。",
    "",
    "### 待办",
    "",
    "- 排期日历（把多篇文稿排到日期格子）暂未实现，先把多文稿骨架跑通。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.17.0: 多文稿（切换/新建/改名/删除/导入选择）、配色弹窗互斥、色块标序号、去掉示例文稿"],
    cwd=ROOT,
    check=True,
)
print("0.17.0 ok")
