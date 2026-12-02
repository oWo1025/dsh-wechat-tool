# -*- coding: utf-8 -*-
"""推送前自审：确认改动到位、没有残留旧 token / 语法问题。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
s = open(r"E:\dsh\wechat-tool\src\shell.js", encoding="utf-8").read()

checks = {
    "pick(group.title)": 1,
    "monthLabel(calMonth)": 1,
    "pick(rule.label)": 1,
    "function pick(": 1,
    "function monthLabel(": 1,
    "function charCount(": 1,
    "color-scheme:light dark": 1,
}
print("=== 新增接线（期望 1）")
for key, want in checks.items():
    n = s.count(key)
    print(("OK  " if n == want else "!!  ") + f"{key} = {n}")

neg = {
    "var(--dsw-alias-state-error,": 0,
    "var(--dsw-alias-state-warning,": 0,
    "rgba(15,17,20,.32)": 0,
}
print("\n=== 旧写法残留（期望 0）")
for key, want in neg.items():
    n = s.count(key)
    print(("OK  " if n == want else "!!  ") + f"{key} = {n}")

pos = [
    "--dsw-alias-state-error-primary",
    "--dsw-alias-state-warn-primary",
    "--dsw-alias-bg-mask-1",
    "charCount(",
]
print("\n=== 新写法存在（至少 1）")
for key in pos:
    n = s.count(key)
    print(("OK  " if n >= 1 else "!!  ") + f"{key} = {n}")

# EN_TEXT 条目数
a = s.index("const EN_TEXT = {")
b = s.index("function pick(")
print("\nEN_TEXT 条目:", s.count(': "', a, b))
