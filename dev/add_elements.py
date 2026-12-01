# -*- coding: utf-8 -*-
"""补上元素库入口：渐变高亮（行内美化）与巨型序号（结构）。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    assert s.count(old) == 1, f"{label}: {s.count(old)}"
    s = s.replace(old, new)
    print("ok", label)


# 行内美化：胶囊标签后面补一个渐变高亮
sub(
    "        { name: '胶囊标签', md: ':tag[@4:{{sel}}]:', inline: true },",
    "        { name: '胶囊标签', md: ':tag[@4:{{sel}}]:', inline: true },\n"
    "        { name: '渐变高亮', md: ':grad[@4:{{sel}}]:', inline: true },",
    "grad",
)

# 结构：细线分割前插入巨型序号
sub(
    "        { name: '细线分割', md: '\\n---\\n' },",
    "        { name: '巨型序号', md: '\\n::: num 01\\n:::\\n' },\n"
    "        { name: '细线分割', md: '\\n---\\n' },",
    "num",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s))
