# -*- coding: utf-8 -*-
"""B 批次（一）：弹窗宽度自适应、页脚换行、aria-live、隐藏 input 不进 Tab、改名按钮。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: 期望 {count} 实际 {n}"
    s = s.replace(old, new)
    print("ok", label)


def sub_all(old, new, label, minimum=1):
    global s
    n = s.count(old)
    assert n >= minimum, f"{label}: 至少 {minimum} 实际 {n}"
    s = s.replace(old, new)
    print(f"ok {label} ({n} 处)")


# ---------------------------------------------------------------- 1. 弹窗宽度自适应
sub_all("width: 380,", "width: 'min(380px, calc(100% - 24px))',", "dialog-width")
sub_all("width: 400,", "width: 'min(400px, calc(100% - 24px))',", "picker-width")
sub_all(".wt-help{width:340px", ".wt-help{width:min(340px, calc(100% - 24px))", "help-width")

# ---------------------------------------------------------------- 2. 页脚可换行
sub_all(
    ".wt-foot{",
    ".wt-foot{flex-wrap:wrap;row-gap:4px;",
    "foot-wrap",
)

# ---------------------------------------------------------------- 3. 隐藏 input 不进 Tab
sub_all(
    "className: 'wt-sr',",
    "className: 'wt-sr',\n              tabIndex: -1,\n              'aria-hidden': true,",
    "sr-input",
)

# ---------------------------------------------------------------- 4. 提示区 aria-live
sub(
    "h('span', { className: 'wt-copy-tip' }, notice)",
    "h('span', { className: 'wt-copy-tip', role: 'status', 'aria-live': 'polite' }, notice)",
    "notice-live",
)
sub(
    "? h('span', { className: 'wt-copy-tip' }, t('copyTip'))",
    "? h('span', { className: 'wt-copy-tip', role: 'status' }, t('copyTip'))",
    "copytip-live",
)

# ---------------------------------------------------------------- 5. 改名：给键盘用户一个显式按钮
sub(
    """                  h('input', {
                    type: 'date',""",
    """                  h(
                    'button',
                    {
                      type: 'button',
                      className: 'wt-style-use',
                      title: t('draftRenameHint'),
                      onClick: () => setEditingDraft(item.id),
                    },
                    t('draftRename'),
                  ),
                  h('input', {
                    type: 'date',""",
    "rename-button",
)

sub(
    "        draftRenameHint: '双击改名',",
    "        draftRenameHint: '双击改名',\n        draftRename: '改名',",
    "dict-rename-zh",
)
sub(
    "        draftRenameHint: 'Double-click to rename',",
    "        draftRenameHint: 'Double-click to rename',\n        draftRename: 'Rename',",
    "dict-rename-en",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
