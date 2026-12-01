# -*- coding: utf-8 -*-
"""三栏加标题与图标；文稿/预览同步滚动。"""
import io
import os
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


# ---------------------------------------------------------------- 字典
sub(
    "        decoDivider: '分割线（自动补两侧线）',\n",
    "        decoDivider: '分割线（自动补两侧线）',\n"
    "        elementsLib: '元素库',\n"
    "        syncOn: '同步滚动：开',\n"
    "        syncOff: '同步滚动：关',\n",
    "dict-zh",
)
sub(
    "        decoDivider: 'Divider (auto side lines)',\n",
    "        decoDivider: 'Divider (auto side lines)',\n"
    "        elementsLib: 'Elements',\n"
    "        syncOn: 'Sync scroll: on',\n"
    "        syncOff: 'Sync scroll: off',\n",
    "dict-en",
)

# ---------------------------------------------------------------- 图标
sub(
    "    // ---------------------------------------------------------------- 状态读写",
    """    /** 元素库：叠起来的三层。 */
    function IconLayers(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('path', { d: 'M12 3.2 3.6 7.4 12 11.6l8.4-4.2z', strokeWidth: 1.6, strokeLinejoin: 'round' }),
        h('path', { d: 'M3.6 12 12 16.2 20.4 12', strokeWidth: 1.6, strokeLinejoin: 'round' }),
        h('path', { d: 'M3.6 16.6 12 20.8l8.4-4.2', strokeWidth: 1.6, strokeLinejoin: 'round' }),
      )
    }

    /** 文稿：带笔的纸。 */
    function IconPencil(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 3.6, y: 2.8, width: 12, height: 18.4, rx: 2.4, strokeWidth: 1.6 }),
        h('path', { d: 'M6.6 7.4h5.6M6.6 10.6h5.6M6.6 13.8h3', strokeWidth: 1.5, strokeLinecap: 'round' }),
        h('path', { d: 'M17.4 8.8l2.4 2.4-4.9 4.9-2.6.4.4-2.6z', strokeWidth: 1.6, strokeLinejoin: 'round' }),
      )
    }

    /** 预览：手机视口。 */
    function IconPhone(props) {
      const size = (props && props.size) || 14
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 6.4, y: 2.4, width: 11.2, height: 19.2, rx: 2.6, strokeWidth: 1.6 }),
        h('path', { d: 'M10.6 5.2h2.8', strokeWidth: 1.5, strokeLinecap: 'round' }),
        h('path', { d: 'M10.8 18.6h2.4', strokeWidth: 1.5, strokeLinecap: 'round' }),
      )
    }

    // ---------------------------------------------------------------- 状态读写""",
    "icons",
)

# ---------------------------------------------------------------- 状态 + 同步滚动
sub(
    "      const [notice, setNotice] = useState('')",
    "      const [notice, setNotice] = useState('')\n"
    "      const [syncScroll, setSyncScroll] = useState(true)\n"
    "      const previewRef = useRef(null)\n"
    "      const syncing = useRef(false)",
    "state",
)

sub(
    "      const flash = (message) => {",
    """      /** 按比例同步滚动：两边内容高度不同，用进度比映射；用锁避免互相触发。 */
      const syncFrom = (side) => {
        if (!syncScroll || syncing.current) return
        const editor = taRef.current
        const preview = previewRef.current
        if (!editor || !preview) return
        const from = side === 'editor' ? editor : preview
        const to = side === 'editor' ? preview : editor
        const fromMax = from.scrollHeight - from.clientHeight
        const toMax = to.scrollHeight - to.clientHeight
        if (fromMax <= 0 || toMax <= 0) return
        const ratio = from.scrollTop / fromMax
        syncing.current = true
        to.scrollTop = Math.max(0, Math.min(toMax, ratio * toMax))
        requestAnimationFrame(() => {
          syncing.current = false
        })
      }

      const flash = (message) => {""",
    "sync-fn",
)

# ---------------------------------------------------------------- 元素栏标题
sub(
    """                'div',
                { className: 'wt-pane wt-pane-rail' },
                railGroups.map((group) => {""",
    """                'div',
                { className: 'wt-pane wt-pane-rail' },
                h(
                  'div',
                  { className: 'wt-rail-head' },
                  h(IconLayers, { size: 14 }),
                  h('span', { className: 'wt-rail-title' }, t('elementsLib')),
                ),
                railGroups.map((group) => {""",
    "rail-head",
)

# ---------------------------------------------------------------- 文稿栏标题 + 滚动
sub(
    """              h('span', null, t('editor')),
              h('div', { className: 'wt-spacer' }),""",
    """              h(IconPencil, { size: 14 }),
              h('span', { className: 'wt-pane-title' }, t('editor')),
              h('div', { className: 'wt-spacer' }),""",
    "editor-title",
)

# ---------------------------------------------------------------- 预览栏标题 + 同步开关
sub(
    """            h('div', { className: 'wt-pane-head' }, h('span', null, t('preview'))),
            h(
              'div',
              { className: 'wt-preview-scroll' },""",
    """            h(
              'div',
              { className: 'wt-pane-head' },
              h(IconPhone, { size: 14 }),
              h('span', { className: 'wt-pane-title' }, t('preview')),
              h('div', { className: 'wt-spacer' }),
              h(
                'button',
                {
                  type: 'button',
                  className: syncScroll ? 'wt-btn wt-btn-on' : 'wt-btn',
                  onClick: () => setSyncScroll((v) => !v),
                  title: syncScroll ? t('syncOn') : t('syncOff'),
                },
                syncScroll ? t('syncOn') : t('syncOff'),
              ),
            ),
            h(
              'div',
              { className: 'wt-preview-scroll', ref: previewRef, onScroll: () => syncFrom('preview') },""",
    "preview-title",
)

# ---------------------------------------------------------------- textarea 绑定滚动
sub(
    """            h('textarea', {
              ref: taRef,
              className: 'wt-editor',""",
    """            h('textarea', {
              ref: taRef,
              className: 'wt-editor',
              onScroll: () => syncFrom('editor'),""",
    "textarea-scroll",
)

# ---------------------------------------------------------------- 样式
sub(
    ".wt-menu button:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}",
    ".wt-menu button:hover{background:var(--dsw-alias-interactive-bg-hover,rgba(0,0,0,.04))}\n"
    ".wt-btn-on{background:color-mix(in srgb,var(--wt-accent) 12%,transparent);border-color:color-mix(in srgb,var(--wt-accent) 40%,transparent);color:var(--wt-accent)}\n"
    ".wt-rail-head{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:6px;padding:9px 12px;\n"
    "background:var(--wt-surface);border-bottom:1px solid var(--wt-line);color:var(--wt-ink)}\n"
    ".wt-rail-head svg{color:var(--wt-accent)}\n"
    ".wt-rail-title{font-size:12.5px;font-weight:650;letter-spacing:-.01em}\n"
    ".wt-pane-title{font-size:12px;font-weight:600;color:var(--wt-ink)}\n"
    ".wt-pane-head svg{color:var(--wt-muted);flex:none}",
    "css",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell.js ->", len(s), "chars")
