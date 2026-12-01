const fs = require('node:fs')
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
