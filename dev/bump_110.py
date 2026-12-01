# -*- coding: utf-8 -*-
"""0.11.0：版本、changelog、提交。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.10.0'", "const VERSION = '0.11.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.11.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
s = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
entry = """## 0.11.0 — 弹窗与按钮统一

- **抽出共用的三选弹窗** `DraftConflictDialog`：替换原文 / 追加文本 / 取消 + 右上角 ×。
  「消息按钮导入」与「读剪贴板导入」现在走同一个组件，样式和行为完全一致。
  剪贴板那条不再用 `window.confirm`。
- **文风档案可改名**：双击档案名就地编辑，回车保存、Esc 取消。
- **文风面板三个入口排成一行**：学一篇样本 / 用当前文稿 / 读取，等宽对齐；
  链接输入框独立成一行，不再挤着按钮。

"""
assert s.startswith(head)
s = head + entry + s[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(s)

subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "0.11.0: 统一三选弹窗（剪贴板复用）、文风档案双击改名、文风入口等宽排布"],
    cwd=ROOT,
    check=True,
)
out = subprocess.run(["git", "log", "--oneline", "-1"], cwd=ROOT, capture_output=True, text=True)
print("0.11.0 ok:", out.stdout.strip())
