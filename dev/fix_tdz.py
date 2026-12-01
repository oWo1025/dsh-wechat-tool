# -*- coding: utf-8 -*-
"""修复 TDZ：paletteOpen 在 pop 之前就被求值，导致首屏渲染抛错、面板白屏。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

EARLY = "      const paletteOpen = pop === 'palette'\n"
assert s.count(EARLY) == 1, s.count(EARLY)
s = s.replace(EARLY, "")

ANCHOR = "      const styleOpen = pop === 'style'\n"
assert s.count(ANCHOR) == 1
s = s.replace(ANCHOR, ANCHOR + "      const paletteOpen = pop === 'palette'\n")

open(P, "w", encoding="utf-8", newline="\n").write(s)

# 复查所有 pop 比较都在声明之后
i_pop = s.index("const [pop, setPop] = useState('')")
bad = 0
for m in re.finditer(r"pop === '[a-z]+'", s):
    ok = m.start() > i_pop
    if not ok:
        bad += 1
    print(("OK  " if ok else "BAD ") + m.group(0))
print("顺序错误的引用:", bad)

# 顺带复查：workbench 内是否有其他常量的使用早于声明（粗筛）
wb = s.index("function Workbench(props)")
body = s[wb : s.index("\n    /** 底部按钮", wb)] if "\n    /** 底部按钮" in s[wb:] else s[wb : wb + 60000]
decl = {}
for m in re.finditer(r"^      const (\w+)", body, re.M):
    decl.setdefault(m.group(1), m.start())
issues = 0
for name, pos in decl.items():
    for m in re.finditer(rf"\b{re.escape(name)}\b", body[:pos]):
        issues += 1
        print(f"  早于声明使用: {name} @ {m.start()} < {pos}")
        break
print("疑似提前使用:", issues)
