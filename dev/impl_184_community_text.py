# -*- coding: utf-8 -*-
"""0.18.4：帮助浮层的交流入口改成「插件交流群请 查看二维码 ↗」。"""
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


# 1) 文案拆成「说明 + 链接」
sub(
    """                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('community'),
                ),""",
    """                h('span', { className: 'wt-help-tip' }, t('communityTip')),
                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('communityLink'),
                ),""",
    "help-link",
)

# 2) 字典
sub("        community: '交流与反馈 ↗',", "        communityTip: '插件交流群请',\n        communityLink: '查看二维码 ↗',", "dict-zh")
sub(
    "        community: 'Community & feedback ↗',",
    "        communityTip: 'Plugin WeChat group —',\n        communityLink: 'view QR code ↗',",
    "dict-en",
)

# 3) 样式
sub(
    ".wt-help-link{font-size:12px;color:var(--wt-accent);text-decoration:none}",
    ".wt-help-tip{font-size:12px;color:var(--wt-muted);margin-right:4px}\n"
    ".wt-help-link{font-size:12px;color:var(--wt-accent);text-decoration:none}",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
