# -*- coding: utf-8 -*-
"""0.24.1：修 SVG 标签大小写（动画被整段删掉）+ 动效入口移入元素库 + 帮助按钮改名与链接配色 + 元素库分组头重做。"""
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


# ---------------------------------------------------------------- 1. 修大小写 bug
sub(
    """    const ALLOWED_TAGS = new Set([""",
    """    // 注意：HTML 解析器会把 SVG 标签名小写化（animateTransform → animatetransform），
    // 所以这份白名单必须按小写比较，否则动画元素会被当成未知标签整段删除。
    const ALLOWED_TAGS = new Set([""",
    "tags-comment",
)

sub(
    """      'animate', 'animateTransform', 'animateMotion', 'set',""",
    """      'animate', 'animatetransform', 'animatemotion', 'set',
      'lineargradient', 'radialgradient', 'clippath', 'textpath', 'marker', 'pattern', 'symbol',""",
    "tags-smil",
)

sub(
    """            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAGS.has(tag)) {""",
    """            const tag = String(child.tagName || '').toLowerCase()
            if (!ALLOWED_TAG_SET.has(tag)) {""",
    "tags-lookup",
)

# 在 sanitizeHtml 之前构造小写集合
sub(
    """    const SAFE_URL = /^(https?:|mailto:|tel:|#)/i""",
    """    const SAFE_URL = /^(https?:|mailto:|tel:|#)/i
    const ALLOWED_TAG_SET = new Set(Array.from(ALLOWED_TAGS, (t) => String(t).toLowerCase()))
    const ALLOWED_ATTR_SET = new Set(Array.from(ALLOWED_ATTRS, (a) => String(a).toLowerCase()))""",
    "lower-sets",
)

sub(
    """              if (!ALLOWED_ATTRS.has(name)) {""",
    """              if (!ALLOWED_ATTR_SET.has(name)) {""",
    "attrs-lookup",
)

# 小写化后补上 SMIL 属性名（attributeName 等会被解析器按调整表还原成驼峰，但保险起见两份都留）
sub(
    """      'additive', 'accumulate', 'restart', 'by', 'rotate', 'path', 'type', 'mode',
    ])""",
    """      'additive', 'accumulate', 'restart', 'by', 'rotate', 'path', 'type', 'mode',
      'attributename', 'attributetype', 'keytimes', 'keysplines', 'keypoints',
      'repeatcount', 'repeatdur', 'calcmode',
    ])""",
    "attrs-smil",
)

# ---------------------------------------------------------------- 2. 动效入口移入元素库
sub(
    "          h('button', { type: 'button', className: 'wt-btn', onClick: () => togglePop('motion') }, t('motion')),\n",
    "",
    "remove-header-motion",
)

# 在自定义装饰分组之后追加「动效」分组入口
sub(
    """                // 自定义装饰：上传 SVG → 自动归一化 → 按模式插入""",
    """                // 动效（动态 SVG）：入口放在元素库里，和装饰放在一起
                h(
                  'div',
                  { className: 'wt-group' },
                  h(
                    'button',
                    { type: 'button', className: 'wt-group-head wt-group-motion', onClick: () => setPop('motion') },
                    h(IconPlay, { size: 14 }),
                    h('span', null, t('motion')),
                    h('span', { className: 'wt-spacer' }),
                    h('span', { className: 'wt-group-count' }, String(motions.length)),
                  ),
                ),

                // 自定义装饰：上传 SVG → 自动归一化 → 按模式插入""",
    "rail-motion",
)

# 播放图标
sub(
    "    /** 排期：日历。 */",
    """    /** 动效：播放三角。 */
    function IconPlay(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('circle', { cx: 12, cy: 12, r: 8.6, strokeWidth: 1.7 }),
        h('path', { d: 'M10.4 8.6 15.6 12l-5.2 3.4z', strokeWidth: 1.7, strokeLinejoin: 'round' }),
      )
    }

    /** 排期：日历。 */""",
    "icon-play",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
