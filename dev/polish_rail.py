# -*- coding: utf-8 -*-
"""0.24.1 第二段：帮助按钮改「使用说明」+ 链接蓝色；元素库分组头改为 图标 + 名称 + 胶囊数字 + 箭头。"""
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


# ---------------------------------------------------------------- 1. 帮助按钮
sub(
    "h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('help'), title: t('help') }, '?'),",
    "h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('help'), title: t('help') }, t('helpLabel')),",
    "help-button",
)

sub(
    "        help: '帮助',",
    "        help: '帮助',\n        helpLabel: '使用说明',",
    "dict-help-zh",
)
sub(
    "        help: 'Help',",
    "        help: 'Help',\n        helpLabel: 'Guide',",
    "dict-help-en",
)

# 链接颜色：显式给出品牌蓝 + 下划线，避免被宿主 a 样式或继承色覆盖
sub(
    ".wt-help-link{font-size:12px;color:var(--wt-accent);text-decoration:none}",
    ".wt-help-link{font-size:12px;color:#4d6bfe;text-decoration:underline;text-underline-offset:2px;font-weight:600}",
    "help-link-color",
)

# ---------------------------------------------------------------- 2. 分组头：图标 + 名称 + 胶囊数字 + 箭头
sub(
    """                      h('span', { className: 'wt-caret' }, open ? '▾' : '▸'),
                      h('span', null, group.title""",
    """                      h(GroupIcon, { kind: group.key, open }),
                      h('span', { className: 'wt-group-name' }, group.title""",
    "group-head",
)

# 组头里原来的数量文本（右侧灰色）改为胶囊，并保留箭头在最右
sub(
    """                      h('span', { className: 'wt-spacer' }),
                      h('span', { style: { color: 'var(--wt-muted)', fontWeight: 400 } }, String(group.items.length)),""",
    """                      h('span', { className: 'wt-spacer' }),
                      h('span', { className: open ? 'wt-group-count is-open' : 'wt-group-count' }, String(group.items.length)),
                      h('span', { className: 'wt-caret' }, open ? '▾' : '▸'),""",
    "group-count",
)

# 组头加 is-open 类
sub(
    """                        type: 'button',
                        className: 'wt-group-head',
                        onClick: () =>""",
    """                        type: 'button',
                        className: open ? 'wt-group-head is-open' : 'wt-group-head',
                        onClick: () =>""",
    "group-head-class",
)

# 自定义装饰分组头也用同一套（图标 + 胶囊 + 箭头）
sub(
    """                    h('span', { className: 'wt-caret' }, openGroups[t('customDecos')] ? '▾' : '▸'),
                    h('span', null, t('customDecos')),
                    h('span', { className: 'wt-spacer' }),
                    h('span', { style: { color: 'var(--wt-muted)', fontWeight: 400 } }, String(customDecos.length)),""",
    """                    h(GroupIcon, { kind: 'custom', open: openGroups[t('customDecos')] === true }),
                    h('span', { className: 'wt-group-name' }, t('customDecos')),
                    h('span', { className: 'wt-spacer' }),
                    h(
                      'span',
                      { className: openGroups[t('customDecos')] ? 'wt-group-count is-open' : 'wt-group-count' },
                      String(customDecos.length),
                    ),
                    h('span', { className: 'wt-caret' }, openGroups[t('customDecos')] ? '▾' : '▸'),""",
    "custom-deco-head",
)

# ---------------------------------------------------------------- 3. GroupIcon 组件
sub(
    "    /** 动效：播放三角。 */",
    """    /** 元素库分组图标：展开时随 is-open 变成主题色胶囊。 */
    function GroupIcon(props) {
      const size = 14
      const kind = props && props.kind
      const paths = {
        text: 'M5 6h14M5 12h9M5 18h12',
        inline: 'M7 18 12 6l5 12M9 15h6',
        deco: 'M12 4l2.2 5.2L20 11l-5.8 1.8L12 18l-2.2-5.2L4 11l5.8-1.8z',
        number: 'M9 4 7 20M17 4l-2 16M4 9h16M3 15h16',
        structure: 'M4 5h7v6H4zM13 5h7v6h-7zM4 13h16v6H4z',
        media: 'M4 5h16v14H4zM8 11l3 3 3-4 4 5',
        snips: 'M6 4h12v16H6zM9 8h6M9 12h6M9 16h4',
        custom: 'M12 4v16M4 12h16',
        motion: 'M9 7l8 5-8 5z',
      }
      return h(
        'span',
        { className: props && props.open ? 'wt-group-icon is-open' : 'wt-group-icon' },
        h(
          'svg',
          {
            width: size,
            height: size,
            viewBox: '0 0 24 24',
            fill: 'none',
            stroke: 'currentColor',
            strokeWidth: 1.7,
            strokeLinecap: 'round',
            strokeLinejoin: 'round',
            'aria-hidden': 'true',
          },
          h('path', { d: paths[kind] || paths.text }),
        ),
      )
    }

    /** 动效：播放三角。 */""",
    "group-icon",
)

# ---------------------------------------------------------------- 4. 样式
sub(
    ".wt-caret{width:10px;color:var(--wt-muted);font-size:10px}",
    ".wt-caret{width:10px;color:var(--wt-muted);font-size:10px;flex:none}\n"
    ".wt-group-name{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n"
    ".wt-group-icon{flex:none;display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;\n"
    "border-radius:6px;background:var(--wt-hover);color:var(--wt-muted);transition:background .15s ease,color .15s ease}\n"
    ".wt-group-icon.is-open{background:var(--wt-accent);color:#fff}\n"
    ".wt-group-count{flex:none;min-width:20px;height:18px;padding:0 6px;border-radius:999px;\n"
    "background:var(--wt-hover);color:var(--wt-muted);font-size:11px;font-weight:600;line-height:18px;text-align:center}\n"
    ".wt-group-count.is-open{background:var(--wt-accent);color:#fff}\n"
    ".wt-group-head.is-open .wt-group-name{color:var(--wt-ink)}",
    "group-css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
