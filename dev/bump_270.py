# -*- coding: utf-8 -*-
"""0.27.0：动效分组顺序 + 窄栏换行 + 截图资产与清单。"""
import io
import json
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"

s = open(ROOT + r"\index.js", encoding="utf-8").read().replace("const VERSION = '0.26.0'", "const VERSION = '0.27.0'", 1)
open(ROOT + r"\index.js", "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.27.0"
d.setdefault("files", [])
for extra in ["screenshots.json"]:
    if extra not in d["files"]:
        d["files"].append(extra)
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

lines = [
    "## 0.27.0 — 动效分组归位 + 截图资产",
    "",
    "- **动效分组挪到「自定义装饰」下方**：左栏容器改成 flex 列，用 `order` 让「自定义装饰」在前、",
    "  「动效」在后（之前是动效在前，与需求相反）。",
    "- **窄栏下动效行可换行**：元素库只有 212px，`插入正文 / 复制动效代码 / ×` 原来会溢出被裁掉，",
    "  现在自动折到第二行。",
    "- 新增 5 张实机截图（`assets/screenshots/`）与 `screenshots.json` 清单；README 增加「实机截图」章节。",
    "- `screenshots.json` 已加入 npm `files`，市场条目可直接复用。",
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
     "0.27.0: 动效分组挪到自定义装饰下方、窄栏换行；新增 5 张实机截图与 screenshots.json；README 截图区"],
    cwd=ROOT,
    check=True,
)
print("committed")
