# -*- coding: utf-8 -*-
"""生成一个可视化自测页：把 vendor 打成一个 bundle，渲染标题装饰 / 章节头 / 渐变等样例。"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
OUT = r"E:\dsh\_probe\harness"
os.makedirs(OUT, exist_ok=True)

# 1. vendor bundle（它们都是 IIFE，挂到 window 上；顺序与 build.mjs 一致）
order = ["themes.js", "heading.js", "markdown.js", "decorations.js", "render.js", "checker.js"]
parts = []
for name in order:
    parts.append("/* " + name + " */\n" + open(os.path.join(ROOT, "vendor", name), encoding="utf-8").read())
bundle = "\n;\n".join(parts)
open(os.path.join(OUT, "vendor.bundle.js"), "w", encoding="utf-8", newline="\n").write(bundle)
print("vendor bundle:", len(bundle), "字符")

# 2. 渲染脚本 + 页面
JS = r"""
const th = WeThemes.get('morandi')
th.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']

const cases = [
  ['白卡 + 渐变方块', { levels: { h2: 'card-bar-tail' }, recipes: {} }],
  ['白卡 + 渐变圆点', { levels: { h2: 'card-circle' }, recipes: {} }],
  ['白卡 + 胶囊色条', { levels: { h2: 'card-pill' }, recipes: {} }],
  ['淡底色块', { levels: { h2: 'badge' }, recipes: {} }],
  ['简洁下划线', { levels: { h2: 'underline' }, recipes: {} }],
  ['右侧菱形', { levels: { h2: 'cur' }, recipes: { cur: { id: 'cur', layout: 'flex-card', bar: { show: true, color: '%MAIN%' }, surface: { bg: '%CARD_BG%', radius: '6px', padding: '9px 18px' }, tail: { show: true, shape: 'css', width: '44px', height: '44px', from: '%MAIN%', to: '%MAIN_SOFT%', css: { preset: 'diamond' } } } } }],
  ['右侧小花（纯 CSS）', { levels: { h2: 'cur' }, recipes: { cur: { id: 'cur', layout: 'flex-card', bar: { show: true, color: '%MAIN%' }, surface: { bg: '%CARD_BG%', radius: '6px', padding: '9px 18px' }, tail: { show: true, shape: 'css', width: '52px', height: '52px', from: '%MAIN%', to: '%MAIN_SOFT%', css: { preset: 'flower' } } } } }],
  ['章节头（重叠 20）', null, '::: chapter 02 | PART 02 | 这一节讲什么\n:::'],
  ['章节头（不重叠 0）', null, '::: chapter 03 | PART 03 | 这一节讲什么 | 0\n:::'],
  ['巨型序号', null, '::: num 01\n:::'],
  ['渐变高亮（单色/双色）', null, '这一句 :grad[@1:从砖红渐变]: 和 :grad[@1>@3:双色渐变]: 的区别'],
]

const host = document.getElementById('out')
for (const [name, cfg, raw] of cases) {
  const src = raw ? raw + '\n' : '::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## 这一节讲什么\n'
  let html = ''
  try {
    html = WeRender.render(src, th)
  } catch (e) {
    html = '<pre style="color:#c00">render error: ' + e.message + '</pre>'
  }
  const card = document.createElement('section')
  card.innerHTML =
    '<div class="label">' + name + '</div><div class="paper">' + html + '</div>'
  host.appendChild(card)
}
// 诊断：把前 3 个样例里 tail 的几何信息打到页面上（截图看不出来的用数字判断）
{
  const diag = []
  const cards = document.querySelectorAll('#out > section')
  for (let i = 0; i < Math.min(3, cards.length); i += 1) {
    const paper = cards[i].querySelector('.paper')
    const all = paper.querySelectorAll('section')
    let tail = null
    for (const sec of all) {
      const st = sec.getAttribute('style') || ''
      if (st.includes('flex:0 0 auto')) tail = sec
    }
    const r = (el) => { if (!el) return 'none'; const b = el.getBoundingClientRect(); return Math.round(b.left) + ',' + Math.round(b.top) + ',' + Math.round(b.width) + 'x' + Math.round(b.height) }
    const cardEl = paper.querySelector('section section:nth-child(' + (tail ? 2 : 1) + ')')
    diag.push(i + ': card=' + r(cardEl) + ' tail=' + r(tail) + ' tailStyle=' + (tail ? (tail.getAttribute('style') || '').slice(0, 80) : '-'))
  }
  const pre = document.createElement('pre')
  pre.id = 'diag'
  pre.style.cssText = 'font-size:11px;white-space:pre-wrap;padding:8px 16px;color:#475467'
  pre.textContent = diag.join(String.fromCharCode(10))
  document.body.appendChild(pre)
}
document.getElementById('status').textContent = 'rendered ' + cases.length + ' cases' +
  (window.__errors.length ? ' | errors: ' + window.__errors.join('; ') : '')
"""

PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>公众号助手 · 视觉自测</title>
<style>
  body{margin:0;background:#eef0f4;font:14px/1.6 -apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;color:#1f2328}
  header{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #e3e6ec;padding:10px 16px;display:flex;gap:12px;align-items:center}
  header b{font-size:14px} header span{color:#667085;font-size:12px}
  main{max-width:720px;margin:16px auto 60px;display:flex;flex-direction:column;gap:14px}
  .label{font-size:12px;color:#667085;margin-bottom:4px}
  .paper{background:#fff;border:1px solid #e3e6ec;border-radius:10px;padding:18px 20px}
</style></head>
<body>
<header><b>公众号助手 · 视觉自测</b><span id="status">loading…</span></header>
<script>
// file:// 下 localStorage 可能是受限的，vendor 里装饰库会用到，先兜底
try { window.localStorage.getItem('__probe__') } catch (e) {
  const mem = new Map()
  Object.defineProperty(window, 'localStorage', { configurable: true, value: {
    getItem: (k) => (mem.has(k) ? mem.get(k) : null),
    setItem: (k, v) => mem.set(k, String(v)),
    removeItem: (k) => mem.delete(k),
    clear: () => mem.clear(),
    key: (i) => Array.from(mem.keys())[i] || null,
    get length() { return mem.size },
  } })
}
window.__errors = []
window.addEventListener('error', (e) => { window.__errors.push(String(e.message)); const el = document.getElementById('status'); if (el) el.textContent = 'ERROR: ' + e.message })
</script>
<main id="out"></main>
<script>__BUNDLE__</script>
<script>__JS__</script>
</body></html>
"""

page = PAGE.replace("__JS__", JS).replace("__BUNDLE__", bundle)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
print("harness/index.html 已生成")
