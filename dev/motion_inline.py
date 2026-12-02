# -*- coding: utf-8 -*-
"""0.24.2：动效面板改为在元素库里就地展开（不再浮在右上角）。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. 删掉右上角浮层
start = s.index("        pop === 'motion'\n          ? h(")
end = s.index("        styleOpen\n          ? h(")
removed = end - start
s = s[:start] + s[end:]
print("移除浮层:", removed, "字符")

# ---------------------------------------------------------------- 2. 元素库里的动效改为可展开分组
OLD_GROUP_START = s.index("                // 动效（动态 SVG）：入口放在元素库里，和装饰放在一起")
OLD_GROUP_END = s.index("                // 自定义装饰：上传 SVG → 自动归一化 → 按模式插入")

NEW_GROUP = """                // 动效（动态 SVG）：和装饰一样就地展开，不弹浮层
                (() => {
                  const motionOpen = openGroups[t('motion')] === true
                  return h(
                    'div',
                    { className: 'wt-group' },
                    h(
                      'button',
                      {
                        type: 'button',
                        className: motionOpen ? 'wt-group-head is-open' : 'wt-group-head',
                        onClick: () =>
                          setOpenGroups((prev) => {
                            const next = { ...prev, [t('motion')]: !motionOpen }
                            try {
                              if (window.localStorage) window.localStorage.setItem('dsh-wechat-typeset.groups.v1', JSON.stringify(next))
                            } catch {
                              /* 存不下不影响使用 */
                            }
                            return next
                          }),
                      },
                      h(GroupIcon, { kind: 'motion', open: motionOpen }),
                      h('span', { className: 'wt-group-name' }, t('motion')),
                      h('span', { className: 'wt-spacer' }),
                      h('span', { className: motionOpen ? 'wt-group-count is-open' : 'wt-group-count' }, String(motions.length)),
                      h('span', { className: 'wt-caret' }, motionOpen ? '▾' : '▸'),
                    ),
                    motionOpen
                      ? h(
                          'div',
                          { className: 'wt-motion-body' },
                          h(
                            'div',
                            { className: 'wt-motion-row' },
                            h('span', { className: 'wt-motion-label' }, t('motionMode')),
                            h(Select, {
                              value: motionMode,
                              onChange: (value) => setMotionMode(value),
                              options: [
                                { value: 'static', label: t('motionStatic') },
                                { value: 'auto', label: t('motionAuto') },
                                { value: 'auto+loop', label: t('motionLoop') },
                              ],
                            }),
                          ),
                          h(
                            'button',
                            { type: 'button', className: 'wt-btn', onClick: () => motionInput.current?.click() },
                            t('motionUpload'),
                          ),
                          h('input', {
                            ref: motionInput,
                            type: 'file',
                            accept: '.svg,image/svg+xml',
                            className: 'wt-sr',
                            onChange: (event) => importMotion(event.target.files?.[0]),
                          }),
                          h('div', { className: 'wt-motion-hint' }, t('motionHint')),
                          motions.length
                            ? motions.map((item) =>
                                h(
                                  'div',
                                  { className: 'wt-motion-item', key: item.id },
                                  h('b', null, item.name),
                                  h('span', { className: 'wt-motion-meta' }, `${item.mode} · ${(item.svg.length / 1024).toFixed(1)} KB`),
                                  h('button', { type: 'button', className: 'wt-style-use', onClick: () => insertMotion(item) }, t('motionInsert')),
                                  h('button', { type: 'button', className: 'wt-style-use', onClick: () => copyMotionCode(item) }, t('motionCopy')),
                                  h('button', { type: 'button', className: 'wt-style-del', onClick: () => removeMotion(item) }, '×'),
                                ),
                              )
                            : h('div', { className: 'wt-style-empty' }, t('motionEmpty')),
                          h('div', { className: 'wt-motion-foot' }, t('motionF12')),
                        )
                      : null,
                  )
                })(),

"""
s = s[:OLD_GROUP_START] + NEW_GROUP + s[OLD_GROUP_END:]
print("替换元素库动效分组")

# ---------------------------------------------------------------- 3. 样式：就地展开的容器
s = s.replace(
    ".wt-motion-pop{position:absolute;right:12px;top:48px;z-index:9;width:min(560px,calc(100% - 24px));\n"
    "background:var(--wt-surface);border:1px solid var(--wt-line);border-radius:12px;\n"
    "box-shadow:var(--wt-elev-prominent),inset 0 0 0 .5px var(--wt-border);padding:12px 14px}",
    ".wt-motion-body{display:flex;flex-direction:column;gap:6px;padding:0 10px 10px}\n"
    ".wt-motion-hint{font-size:11px;color:var(--wt-muted);line-height:1.65}",
)
s = s.replace(
    ".wt-motion-row{display:flex;align-items:center;gap:8px;margin:6px 0 8px}",
    ".wt-motion-row{display:flex;align-items:center;gap:6px;flex-wrap:wrap}",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
