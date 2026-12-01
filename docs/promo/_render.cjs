// 渲染脚本：把 docs/promo/article.md 渲染成内联样式的 body.html
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const root = process.argv[2]
const ctx = vm.createContext({ window: {}, console, Date, Math, JSON })
const load = (name) => {
  vm.runInContext(fs.readFileSync(path.join(root, 'vendor', name), 'utf8'), ctx, { filename: name })
}
;['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js'].forEach(load)

// vendor 模块之间靠裸全局互相引用，这里补上（构建时是在闭包里绑定的）
const W = ctx.window
for (const key of ['WeThemes', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) {
  ctx[key] = W[key]
}

const md = fs.readFileSync(path.join(root, 'docs', 'promo', 'article.md'), 'utf8')
const theme = W.WeThemes.get('teal')
theme.palette = W.WeThemes.palettes.vivid.colors.slice()
const out = W.WeRender.render(md.trim() + '\n', theme)
const html = typeof out === 'string' ? out : out.html
fs.writeFileSync(path.join(root, 'docs', 'promo', 'body.html'), html, 'utf8')
const measure = W.WeChecker.measure(html)
console.log(JSON.stringify({ chars: html.length, bytes: measure.bytes, svg: measure.svg }, null, 2))
