# -*- coding: utf-8 -*-
"""0.18.2：帮助浮层加「交流与反馈」入口（可关，低频）。"""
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


# 1) 常量
sub(
    "    const NS = 'dsh-wechat-typeset'",
    "    const NS = 'dsh-wechat-typeset'\n"
    "    /** 交流与反馈：和 dsh-cost-meter 一样，链到仓库 README 的锚点，二维码放仓库里。 */\n"
    "    const COMMUNITY_URL = 'https://github.com/oWo1025/dsh-wechat-tool#交流与反馈'",
    "const",
)

# 2) 帮助浮层底部入口
sub(
    """              h('ol', null, (DICT[currentLang()].helpTips || []).map((tip, index) => h('li', { key: `tip${index}` }, tip))),""",
    """              h('ol', null, (DICT[currentLang()].helpTips || []).map((tip, index) => h('li', { key: `tip${index}` }, tip))),
              h(
                'div',
                { className: 'wt-help-foot' },
                h(
                  'a',
                  { href: COMMUNITY_URL, target: '_blank', rel: 'noopener noreferrer', className: 'wt-help-link' },
                  t('community'),
                ),
              ),""",
    "help-link",
)

# 3) 字典
sub(
    "        emptyTitle: '左边写，右边看',",
    "        community: '交流与反馈 ↗',\n        emptyTitle: '左边写，右边看',",
    "dict-zh",
)
sub(
    "        emptyTitle: 'Write left, preview right',",
    "        community: 'Community & feedback ↗',\n        emptyTitle: 'Write left, preview right',",
    "dict-en",
)

# 4) 样式
sub(
    ".wt-help{",
    ".wt-help-foot{margin-top:10px;padding-top:8px;border-top:1px solid var(--wt-border)}\n"
    ".wt-help-link{font-size:12px;color:var(--wt-accent);text-decoration:none}\n"
    ".wt-help-link:hover{text-decoration:underline}\n"
    ".wt-help{",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
