// 第二轮核实：完全模拟「标题可视化面板」生成出来的配置结构，逐形状渲染
// panel 生成的是 { levels:{h2:'cur'}, recipes:{ cur: {...base, tail:{...}} } }
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const ROOT = path.join(__dirname, '..')
const ctx = vm.createContext({ window: Object.create(globalThis), console })
for (const n of ['themes.js', 'heading.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'vendor', n), 'utf8'), ctx, { filename: n })
}
const W = ctx.window
for (const k of ['WeThemes', 'WeHeading', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[k] = W[k]

const theme = W.WeThemes.get('sand')
theme.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']

const SHAPES = ['none', 'rect', 'circle', 'pill', 'diamond', 'ring', 'stripe', 'dots', 'glow', 'flower-css', 'flower']
const PRESETS = ['classic', 'underline', 'badge', 'card-bar-tail', 'card-circle', 'card-pill', 'card-flower']

// 与 shell.js 里 buildHdeco 完全一致的拼装逻辑
function buildHdeco(presetId, shape, width, front, dx, dy, levels) {
  const base = JSON.parse(JSON.stringify(W.WeHeading.recipes[presetId]))
  base.id = 'cur'
  base.name = '我的标题样式'
  if (shape === 'none') {
    delete base.tail
  } else {
    const tail = { show: true, width: width + 'px', from: '%MAIN%', to: '%MAIN_SOFT%', margin: '0 8px' }
    if (shape === 'rect' || shape === 'circle' || shape === 'pill') {
      tail.shape = shape
      tail.height = shape === 'circle' ? width + 'px' : shape === 'pill' ? '10px' : '18px'
    } else if (shape === 'flower') {
      tail.shape = 'deco'
      tail.deco = 'flower'
      tail.width = '42px'
      tail.height = '42px'
      tail.color = '%MAIN%'
      tail.color2 = '%MAIN_SOFT%'
    } else {
      tail.shape = 'css'
      tail.height = width + 'px'
      tail.css = { preset: shape === 'flower-css' ? 'flower' : shape }
    }
    if (front) tail.front = true
    if (dx) tail.dx = dx + 'px'
    if (dy) tail.dy = dy + 'px'
    base.tail = tail
  }
  const cfgLevels = {}
  levels.forEach((lv) => (cfgLevels[lv] = 'cur'))
  return { levels: cfgLevels, recipes: { cur: base } }
}

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

// 1. 11 种装饰 × 7 个配方 = 77 组合，全部要能渲染、无令牌残留、无 class/style 标签
let combos = 0
let bad = []
for (const p of PRESETS) {
  for (const s of SHAPES) {
    combos += 1
    const cfg = buildHdeco(p, s, 60, true, 4, -4, ['h2'])
    const src = '::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## 标题\n'
    let html = ''
    try {
      html = W.WeRender.render(src, theme)
    } catch (e) {
      bad.push(`${p}/${s}: ${e.message}`)
      continue
    }
    if (!html.includes('<h2')) bad.push(`${p}/${s}: 没有 h2`)
    else if (/%[A-Z_]+%/.test(html)) bad.push(`${p}/${s}: 令牌残留`)
    else if (/<style/i.test(html) || /\sclass="/.test(html)) bad.push(`${p}/${s}: 出现 class/style`)
    else if (html.length < 60) bad.push(`${p}/${s}: 输出过短`)
  }
}
ok(`${combos} 种「配方 × 装饰」组合`, bad.length === 0, bad.slice(0, 3).join(' | '))

// 2. 三个级别同时应用
{
  const cfg = buildHdeco('badge', 'circle', 30, false, 0, 0, ['h2', 'h3', 'h4'])
  const src = `::: hdeco\n${JSON.stringify(cfg)}\n:::\n\n## 二级\n\n### 三级\n\n#### 四级\n`
  const html = W.WeRender.render(src, theme)
  const count = (html.match(/background-color:/g) || []).length
  ok('三个级别同时生效', count >= 3, `background-color × ${count}`)
}

// 3. 装饰前置（z-index）
{
  const cfg = buildHdeco('card-bar-tail', 'flower-css', 48, true, 0, 0, ['h2'])
  const html = W.WeRender.render(`::: hdeco\n${JSON.stringify(cfg)}\n:::\n\n## 标题\n`, theme)
  ok('前置 z-index 写入', html.includes('z-index:2'), '')
}

// 4. 偏移写入
{
  const cfg = buildHdeco('card-bar-tail', 'rect', 60, false, 8, -8, ['h2'])
  const html = W.WeRender.render(`::: hdeco\n${JSON.stringify(cfg)}\n:::\n\n## 标题\n`, theme)
  ok('偏移写入 left/top', html.includes('left:8px') && html.includes('top:-8px'), '')
}

// 5. 不要装饰 → 不产生 tail，且仍是该配方结构
{
  const cfg = buildHdeco('card-bar-tail', 'none', 60, false, 0, 0, ['h2'])
  const html = W.WeRender.render(`::: hdeco\n${JSON.stringify(cfg)}\n:::\n\n## 标题\n`, theme)
  ok('不要装饰时无渐变块', !html.includes('linear-gradient(90deg'), '')
}

// 6. 面板预览用的 markdown 片段不会被配置块污染
{
  const cfg = buildHdeco('underline', 'pill', 72, false, 0, 0, ['h2'])
  const src = '::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## 这一节讲什么\n'
  const html = W.WeRender.render(src, theme)
  ok('预览片段只出标题', (html.match(/<h2/g) || []).length === 1 && !html.includes('hdeco'), '')
}

console.log(`\n${failed === 0 ? 'ALL PASS' : failed + ' FAILED'}`)
process.exit(failed === 0 ? 0 : 1)
