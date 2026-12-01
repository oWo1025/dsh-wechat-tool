# -*- coding: utf-8 -*-
"""空状态与发丝边。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: expected 1 got {n}"
    s = s.replace(old, new)
    print("ok", label)


# 空状态：图标 + 标题 + 一行提示
sub(
    """                : h('div', { className: 'wt-empty' }, t('empty')),""",
    """                : h(
                    'div',
                    { className: 'wt-empty' },
                    h(PanelIcon, { size: 26 }),
                    h('div', { className: 'wt-empty-title' }, t('emptyTitle')),
                    h('div', { className: 'wt-empty-hint' }, t('empty')),
                  ),""",
    "empty",
)

# 样式：空状态 + 发丝边
sub(
    ".wt-badge-btn{border:0;",
    ".wt-empty{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;\n"
    "min-height:220px;color:var(--wt-faint);font-size:12.5px;text-align:center;padding:24px}\n"
    ".wt-empty svg{color:var(--wt-faint);opacity:.75}\n"
    ".wt-empty-title{font-size:13px;font-weight:600;color:var(--wt-muted)}\n"
    ".wt-empty-hint{max-width:260px;line-height:1.7;color:var(--wt-caption)}\n"
    ".wt-menu,.wt-help,.wt-ai-pop,.wt-style-pop,.wt-modal{box-shadow:var(--wt-elev-soft),inset 0 0 0 .5px var(--wt-border)}\n"
    ".wt-badge-btn{border:0;",
    "css",
)

# 字典
sub(
    "        elementsLib: '元素库',",
    "        emptyTitle: '左边写，右边看',\n        elementsLib: '元素库',",
    "dict-zh",
)
sub(
    "        elementsLib: 'Elements',",
    "        emptyTitle: 'Write left, preview right',\n        elementsLib: 'Elements',",
    "dict-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
