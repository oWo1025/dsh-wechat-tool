# -*- coding: utf-8 -*-
"""0.28.0：截图补全 + 市场条目提交（两个仓库）。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
FORK = r"E:\dsh\awesome-fork"

s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.27.0'", "const VERSION = '0.28.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.28.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.28.0 — 截图补全（8 张）",
    "",
    "- 新增 3 张截图：文风指纹、去 AI 味与体检、使用说明；共 8 张，重命名为 `两位序号-英文短名.png`。",
    "- `screenshots.json` 补齐标题/描述/尺寸，版本对齐 0.28.0。",
    "- README「实机截图」章节扩展为 3 组表格。",
    "- 准备市场条目 `data/plugins/oWo1025__dsh-wechat-tool.yml`（category: ui）。",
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
     "0.28.0: 补 3 张截图（文风指纹/去 AI 味/使用说明），screenshots.json 与 README 更新"],
    cwd=ROOT,
    check=True,
)
print("wechat-tool committed")

# fork：只提交那一个条目文件
subprocess.run(["git", "add", "data/plugins/oWo1025__dsh-wechat-tool.yml"], cwd=FORK, check=True)
subprocess.run(
    ["git", "-c", "user.name=oWo1025", "-c", "user.email=liancai1025@163.com", "commit", "-q", "-m",
     "Add oWo1025/dsh-wechat-tool"],
    cwd=FORK,
    check=True,
)
print("awesome-fork committed")
