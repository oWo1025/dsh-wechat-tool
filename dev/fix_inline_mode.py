# -*- coding: utf-8 -*-
"""修复 inlineMode 未定义（上传自定义 SVG 必抛 ReferenceError）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()

OLD = r"""insertSnippet({ md: inlineMode ? `:deco[${id}]:` : `\n::: deco ${id}\n:::\n`, inline: inlineMode })"""
NEW = r"""insertSnippet({ md: decoMode === 'inline' ? `:deco[${id}]:` : `\n::: deco ${id}\n:::\n`, inline: decoMode === 'inline' })"""

assert s.count(OLD) == 1, s.count(OLD)
s = s.replace(OLD, NEW)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("inlineMode → decoMode 修复完成")
