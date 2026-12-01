# -*- coding: utf-8 -*-
"""0.18.1：审计修复（空状态词条缺失、周标题本地化、发布文件清单）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1) 补 empty 词条（之前只在代码里用，字典里没有 → 界面显示 "empty"）
sub(
    "        emptyTitle: '左边写，右边看',",
    "        emptyTitle: '左边写，右边看',\n        empty: '粘贴或写 Markdown，右侧会实时预览成品效果',\n        weekLabels: '一,二,三,四,五,六,日',",
    "dict-zh",
)
sub(
    "        emptyTitle: 'Write left, preview right',",
    "        emptyTitle: 'Write left, preview right',\n        empty: 'Paste or write Markdown — the right side previews the result live',\n        weekLabels: 'M,T,W,T,F,S,S',",
    "dict-en",
)

# 2) 周标题走字典
sub(
    "    const WEEK_LABELS = ['一', '二', '三', '四', '五', '六', '日']\n\n",
    "",
    "drop-const",
)
sub(
    "                WEEK_LABELS.map((label) => h('span', { key: label }, label)),",
    "                t('weekLabels')\n"
    "                  .split(',')\n"
    "                  .map((label, index) => h('span', { key: `${index}-${label}` }, label)),",
    "week-dict",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
