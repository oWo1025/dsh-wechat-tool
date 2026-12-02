# -*- coding: utf-8 -*-
"""B 批次（一）v2：用精确锚点重做布局与无障碍小修。"""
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


# 1. 弹窗 / 浮层宽度自适应
sub("width: 380,", "width: 'min(380px, calc(100% - 24px))',", "dialog-width")
sub("width: 400,", "width: 'min(400px, calc(100% - 24px))',", "picker-width")
sub(
    ".wt-help{position:absolute;right:12px;top:48px;z-index:5;width:340px;",
    ".wt-help{position:absolute;right:12px;top:48px;z-index:5;width:min(340px, calc(100% - 24px));",
    "help-width",
)

# 2. 页脚换行
sub(
    ".wt-foot{flex:none;display:flex;align-items:center;gap:11px;padding:6px 14px;border-top:1px solid var(--wt-line);",
    ".wt-foot{flex:none;display:flex;align-items:center;gap:11px;flex-wrap:wrap;row-gap:4px;padding:6px 14px;border-top:1px solid var(--wt-line);",
    "foot-wrap",
)

# 3. 隐藏 input 不进 Tab（只改 JSX 里的 5 处，不动 .wt-sr 规则本身）
old_input = "className: 'wt-sr',"
new_input = "className: 'wt-sr',\n              tabIndex: -1,\n              'aria-hidden': true,"
n = s.count(old_input)
assert n == 5, f"sr-input: 期望 5 实际 {n}"
s = s.replace(old_input, new_input)
print(f"ok sr-input ({n} 处)")

# 4. 提示区 aria-live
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

# 5. 改名按钮（键盘可达）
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
