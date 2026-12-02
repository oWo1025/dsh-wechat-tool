
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path')
const ctx = vm.createContext({ window: {}, console })
for (const n of ['themes.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, '..', '..', 'vendor', n), 'utf8'), ctx, { filename: n })
}
const W = ctx.window
for (const k of ['WeThemes', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[k] = W[k]
const th = W.WeThemes.get('sand')
th.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']
const html = W.WeRender.render('::: chapter 02 | PART 02 | 封面：IP 头像换成黄仁勋，会怎样\n:::\n', th)
const checks = {
  big: html.includes('font-size:92px'),
  label: html.includes('PART 02'),
  overlap: html.includes('margin:-20px 0 0 10px'),
  underline: html.includes('0 0 72 6'),
  gradient: html.includes('fill-opacity'),
}
console.log(JSON.stringify(checks))
