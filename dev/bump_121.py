# -*- coding: utf-8 -*-
"""0.12.1：版本号与 changelog。"""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-typeset"

p = ROOT + r"\index.js"
s = open(p, encoding="utf-8").read().replace("const VERSION = '0.12.0'", "const VERSION = '0.12.1'", 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)

pkg = ROOT + r"\package.json"
d = json.load(open(pkg, encoding="utf-8"))
d["version"] = "0.12.1"
with open(pkg, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")

c = ROOT + r"\CHANGELOG.md"
t = open(c, encoding="utf-8").read()
head = "# Changelog\n\n"
lines = [
    "## 0.12.1 — 修复导入内容不全",
    "",
    "- 根因：`finalNode` 只是该轮的**最后一个步骤**，而一条回复常由多个步骤拼成（中间夹着工具调用），",
    "  所以只导入了最后一段。",
    "- 新增 `collectTurnMarkdown()`：按 `turn` 聚合该轮所有 assistant 步骤，按 `seq` 排序、按",
    "  `messageId + seq + step` 去重后拼接。",
    "- 新增独立测试 `dev/test_turn_aggregate.cjs`（5 条断言：两段都在、顺序正确、不串轮、单节点仍可用）。",
    "",
    "",
]
t = head + "\n".join(lines) + t[len(head):]
open(c, "w", encoding="utf-8", newline="\n").write(t)
print("0.12.1 ok")
