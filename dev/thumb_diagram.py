# -*- coding: utf-8 -*-
"""1.6.1：标题配方缩略图改成「结构示意图」（CSS 画，清晰），不再缩放真渲染。"""
import io
import os
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
P = os.path.join(ROOT, "src", "shell.js")
s = open(P, encoding="utf-8").read()


def sub(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f"{label}: {n}"
    s = s.replace(old, new)
    print("ok", label)


# 1. 用结构示意图组件替换「渲染 + 缩放」
old_thumb = """      // 每个配方的缩略图：用真渲染器画一行标题，再按比例缩放，所见即所得
      const hdThumbs = (() => {
        const out = {}
        hdRecipes.forEach((r) => {
          try {
            const src = '::: hdeco\\n' + JSON.stringify({ levels: { h2: r.id }, recipes: {} }) + '\\n:::\\n\\n## 示例标题\\n'
            out[r.id] = vendor.render.render(src, themeObj, {})
          } catch {
            out[r.id] = ''
          }
        })
        return out
      })()
"""
new_thumb = """      /** 配方缩略图：用 CSS 画「结构示意」，小尺寸下比缩放真渲染清楚得多 */
      function HdThumb(props) {
        const id = String(props.id || '')
        const isCard = id.indexOf('card-') === 0
        const tail = id === 'card-bar-tail' ? 'rect' : id === 'card-circle' ? 'circle' : id === 'card-pill' ? 'pill' : id === 'card-flower' ? 'flower' : ''
        const isBadge = id === 'badge'
        const isUnderline = id === 'underline'
        return h(
          'span',
          { className: 'wt-ht' + (isCard ? ' is-card' : '') + (isBadge ? ' is-badge' : '') },
          isCard
            ? h('span', { className: 'wt-ht-bar' })
            : isUnderline
              ? null
              : h('span', { className: 'wt-ht-bar' }),
          h(
            'span',
            { className: 'wt-ht-body' },
            h('span', { className: 'wt-ht-line is-title' }),
            h('span', { className: 'wt-ht-line is-sub' }),
            isUnderline ? h('span', { className: 'wt-ht-rule' }) : null,
          ),
          tail
            ? h('span', { className: 'wt-ht-tail is-' + tail })
            : null,
        )
      }
"""
assert s.count(old_thumb) == 1
s = s.replace(old_thumb, new_thumb)
print("ok 缩略图组件")

# 2. 卡片里改用组件
old_card = """                    h(
                      'span',
                      { className: 'wt-hd-thumb', dangerouslySetInnerHTML: { __html: sanitizeHtml(hdThumbs[r.id] || '') } },
                    ),"""
new_card = """                    h('span', { className: 'wt-hd-thumb' }, h(HdThumb, { id: r.id })),"""
assert s.count(old_card) == 1
s = s.replace(old_card, new_card)
print("ok 卡片渲染")

# 3. CSS
old_css = """.wt-hd-thumb{display:block;height:44px;overflow:hidden;pointer-events:none}
.wt-hd-thumb > section{transform:scale(.45);transform-origin:left top;width:222%}"""
new_css = """.wt-hd-thumb{display:flex;align-items:center;height:44px;pointer-events:none;overflow:hidden}
.wt-ht{display:flex;align-items:center;gap:6px;width:100%;height:34px;padding:0 2px;box-sizing:border-box}
.wt-ht-bar{flex:0 0 3px;align-self:stretch;background:var(--wt-accent);border-radius:2px}
.wt-ht-body{display:flex;flex-direction:column;gap:4px;flex:1;min-width:0;justify-content:center}
.wt-ht-line{display:block;height:6px;border-radius:3px;background:var(--wt-line-strong, #cfd4dc)}
.wt-ht-line.is-title{width:64%;background:var(--wt-ink);opacity:.72;height:7px}
.wt-ht-line.is-sub{width:88%;opacity:.45}
.wt-ht-rule{display:block;height:2px;width:72%;background:var(--wt-accent);border-radius:2px;margin-top:1px}
.wt-ht.is-card{background:var(--wt-surface);border:1px solid var(--wt-border);border-radius:6px;padding:5px 7px;
box-shadow:0 1px 3px rgba(16,24,40,.08)}
.wt-ht.is-badge{background:var(--wt-accent-soft, rgba(0,0,0,.05));border-radius:5px;padding:5px 8px}
.wt-ht.is-badge .wt-ht-bar{display:none}
.wt-ht.is-badge .wt-ht-line.is-title{opacity:.85;height:6px}
.wt-ht-tail{flex:0 0 auto;align-self:center;border-radius:3px}
.wt-ht-tail.is-rect{width:14px;height:20px;background:linear-gradient(135deg,var(--wt-accent),transparent)}
.wt-ht-tail.is-circle{width:16px;height:16px;border-radius:50%;background:radial-gradient(circle at 35% 35%,var(--wt-accent),transparent 75%)}
.wt-ht-tail.is-pill{width:22px;height:7px;border-radius:999px;background:linear-gradient(90deg,var(--wt-accent),transparent)}
.wt-ht-tail.is-flower{width:16px;height:16px;border-radius:50%;background:
radial-gradient(circle at 50% 18%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 82% 50%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 50% 82%,var(--wt-accent) 0 26%,transparent 27%),
radial-gradient(circle at 18% 50%,var(--wt-accent) 0 26%,transparent 27%)}"""
assert s.count(old_css) == 1
s = s.replace(old_css, new_css)
print("ok 缩略图样式")

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))

# 4. 构建 + 测试
subprocess.run([os.environ["DSH_NODE_EXECUTABLE"], os.path.join(ROOT, "dev", "build.mjs")], cwd=ROOT, check=True)
