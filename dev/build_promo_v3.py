# -*- coding: utf-8 -*-
"""终版：插配图标记、加 SVG 装饰、修正主题覆盖、直接由 body.html 生成可复制页面。"""
import io
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"E:\dsh\wechat-tool"
PROMO = os.path.join(ROOT, "docs", "promo")
md_path = os.path.join(PROMO, "article.md")
md = open(md_path, encoding="utf-8").read()


def marker(idx, text):
    return "::: note\n**【配图 %d】** %s\n:::\n\n" % (idx, text)


# 配图标记（按新章节结构）
pairs = [
    ("## :no[outline@1:01]: 先把稿子搬进来", 1,
     "工作台全貌：左元素库 / 中文稿 / 右 677px 预览。建议 1280×800，浅色主题。"),
    ("## :no[outline@1:02]: 让它有点样子", 2,
     "五套整篇模板缩略图拼一张（2 行 3 列），每格截预览区顶部。"),
    ("## :no[outline@1:05]: 多文稿与排期", 3,
     "排期日历月视图，格子里放 3–4 篇文稿，其中一天两篇。"),
    ("## :no[outline@1:06]: 让它学着像你", 4,
     "文风档案弹层（Markdown 版），或统计表 + 生成按钮组合图。"),
    ("## 三步上手", 5,
     "动图（GIF ≤5MB）：点侧边栏 → 粘贴 → 复制 → 贴进后台。"),
]
for anchor, idx, text in pairs:
    assert md.count(anchor) == 1, anchor
    md = md.replace(anchor, marker(idx, text) + anchor)

# 把纯 CSS 分割线换成 SVG 装饰（原文用了大量小 SVG，这里对齐）
md = md.replace("::: divider wave\n:::", "::: deco dividerWave\n:::")
md = md.replace("::: divider star\n:::", "::: deco dividerStar\n:::")
md = md.replace("::: divider dots\n:::", "::: deco dividerDots\n:::")

open(md_path, "w", encoding="utf-8", newline="\n").write(md)
print("article.md: 标记 + SVG 装饰已更新")

# 渲染（覆盖而非追加字号，避免叠了两套 font-size）
render = r'''const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const root = process.argv[2]
const ctx = vm.createContext({ window: {}, console, Date, Math, JSON })
for (const name of ['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join(root, 'vendor', name), 'utf8'), ctx, { filename: name })
}
const W = ctx.window
for (const key of ['WeThemes', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[key] = W[key]

const set = (style, decl) => {
  let out = String(style || '')
  for (const [k, v] of Object.entries(decl)) {
    const re = new RegExp(k + '\\s*:[^;]*;?', 'gi')
    out = out.replace(re, '')
    out += `${k}:${v};`
  }
  return out
}

const theme = W.WeThemes.get('sand')
const base = { 'font-size': '16px', 'line-height': '1.9', 'letter-spacing': '0.5px', color: '#3f3f46', 'text-align': 'justify' }
if (typeof theme.page === 'string') theme.page = set(theme.page, base)
if (typeof theme.p === 'string') theme.p = set(theme.p, { ...base, margin: '0 0 18px' })
if (typeof theme.li === 'string') theme.li = set(theme.li, { 'font-size': '16px', 'line-height': '1.9', 'letter-spacing': '0.5px', color: '#3f3f46' })
theme.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']

const md = fs.readFileSync(path.join(root, 'docs', 'promo', 'article.md'), 'utf8')
const out = W.WeRender.render(md.trim() + '\n', theme)
const html = typeof out === 'string' ? out : out.html
fs.writeFileSync(path.join(root, 'docs', 'promo', 'body.html'), html, 'utf8')
const m = W.WeChecker.measure(html)
console.log(JSON.stringify({ chars: html.length, bytes: m.bytes, svg: m.svg }))
'''
open(os.path.join(PROMO, "_render.cjs"), "w", encoding="utf-8", newline="\n").write(render)

node = os.environ["DSH_NODE_EXECUTABLE"]
r = subprocess.run([node, os.path.join(PROMO, "_render.cjs"), ROOT], capture_output=True, text=True)
print("render:", (r.stdout or r.stderr).strip()[:160])
body = open(os.path.join(PROMO, "body.html"), encoding="utf-8").read()

# 直接由 body.html 生成可复制页面
TEMPLATE = open(os.path.join(PROMO, "page-template.html"), encoding="utf-8").read() if os.path.exists(
    os.path.join(PROMO, "page-template.html")
) else None

if TEMPLATE is None:
    TEMPLATE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8" />
<title>公众号助手 · 推广文（可直接复制）</title>
<style>
  body{margin:0;background:#f4f5f7;color:#1f2328;font:15px/1.7 -apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif}
  .bar{position:sticky;top:0;z-index:9;display:flex;align-items:center;gap:12px;padding:12px 18px;background:#fff;border-bottom:1px solid #e6e9ef}
  .bar b{font-size:14px}.bar span{color:#667085;font-size:12.5px}.bar .grow{flex:1}
  button{height:32px;padding:0 14px;border-radius:8px;border:0;cursor:pointer;background:#4d6bfe;color:#fff;font:inherit;font-size:13px;font-weight:600}
  .paper{max-width:720px;margin:24px auto 80px;background:#fff;padding:28px 24px 40px;border:1px solid #e6e9ef;border-radius:14px}
  .hint{max-width:720px;margin:14px auto 0;color:#667085;font-size:12.5px;line-height:1.8}
  code{background:#f1f3f7;padding:1px 5px;border-radius:4px;font-size:12.5px}
</style></head>
<body>
  <div class="bar"><b>公众号助手 · 推广文</b><span>正文已内联样式，可直接复制</span><div class="grow"></div>
    <button id="copy">复制到公众号</button></div>
  <div class="hint">点「复制到公众号」→ 后台正文区 <code>Ctrl+V</code>。配图位置用灰底提示块标出，替换真图后再复制。</div>
  <div class="paper" id="paper">__BODY__</div>
  <script>
    document.getElementById('copy').addEventListener('click', async () => {
      const el = document.getElementById('paper')
      try {
        await navigator.clipboard.write([new ClipboardItem({
          'text/html': new Blob([el.innerHTML], { type: 'text/html' }),
          'text/plain': new Blob([el.innerText], { type: 'text/plain' }),
        })])
        const b = document.getElementById('copy'); b.textContent = '已复制 ✓'
        setTimeout(() => (b.textContent = '复制到公众号'), 2000)
      } catch (e) { alert('复制失败，请手动全选后 Ctrl+C：' + e.message) }
    })
  </script>
</body></html>"""

page = TEMPLATE.replace("__BODY__", body)
open(os.path.join(PROMO, "promo.html"), "w", encoding="utf-8", newline="\n").write(page)
print("promo.html:", len(page), "字符")
