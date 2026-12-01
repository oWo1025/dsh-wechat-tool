# -*- coding: utf-8 -*-
"""0.12.0：版本号与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.11.2'", "const VERSION = '0.12.0'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.12.0"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.12.0 — 修复冷启动丢侧边栏",
    "",
    "- 根因：`apply` 里直接 `slots.register('sidebar.panellist', …)`，冷启动时该插槽尚未声明，",
    "  注册抛错被 `step()` 吞掉且不再重试；从插件市场关掉再开时插槽已就绪，所以行又出现了。",
    "- 改为 `slots.inject(name, cb)`（与 dsh-context 一致）：等插槽就绪再注册；没有该 API 时回退直接注册。",
    "- 新增看门狗：0.8s 起每 1.5s 检查侧边栏行是否挂上，没挂上就补注册（最多 3 次）。",
    "- 文风面板三行间距 4px → 2px。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)
print("0.12.0 ok")
