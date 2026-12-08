// 标题装饰专项验证：参考项目踩过很多坑，这里逐项复现并断言
// 覆盖：7 个配方 × 3 个级别、单段覆盖、右侧装饰 6 种 CSS 预设、装饰库、令牌、JSON 自定义、
//      非法输入回落、零回归、行内标记共存、配置块不产出可见文字
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const ROOT = path.join(__dirname, '..')
const ctx = vm.createContext({ window: Object.create(globalThis), console })
const mods = ['themes.js', 'heading.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']
for (const n of mods) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'vendor', n), 'utf8'), ctx, { filename: n })
}
const W = ctx.window
for (const k of ['WeThemes', 'WeHeading', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[k] = W[k]

const theme = W.WeThemes.get('sand')
theme.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']
const render = (src) => W.WeRender.render(src, theme)
const cfg = (lines, body) => `::: hdeco\n${lines}\n:::\n\n${body}\n`

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

const RECIPES = ['classic', 'underline', 'badge', 'card-bar-tail', 'card-circle', 'card-pill', 'card-flower']

// 1. 七个配方都在
ok('七套配方', RECIPES.every((r) => W.WeHeading.recipes[r] && W.WeHeading.recipes[r].layout), Object.keys(W.WeHeading.recipes).length + ' 个')

// 2. 每个配方 × 每个级别都能渲染，且只用内联样式
for (const rid of RECIPES) {
  for (const lv of [2, 3, 4]) {
    const html = render(cfg(`h${lv}: ${rid}`, `${'#'.repeat(lv)} 标题`))
    const clean = !/<style/i.test(html) && !/\sclass="/.test(html) && html.includes('style="')
    ok(`配方 ${rid} @h${lv}`, clean && html.length > 60, String(html.length))
  }
}

// 3. 令牌必须全部替换掉，不能把 %MAIN% 漏进正文
{
  let leak = ''
  for (const rid of RECIPES) {
    const html = render(cfg(`h2: ${rid}`, '## 标题'))
    const m = /%[A-Z_]+%/.exec(html)
    if (m) leak = rid + ':' + m[0]
  }
  ok('颜色令牌全部替换', !leak, leak)
}

// 4. 零回归：没有配置时就是普通 h2
{
  const html = render('## 普通标题\n')
  ok('无配置零回归', /<h2[^>]*>普通标题<\/h2>/.test(html) && !html.includes('display:flex'), '')
}

// 5. 配置块本身不产出可见文字
{
  const html = render(cfg('h2: badge', '## 标题'))
  ok('配置块不产出文字', !html.includes(':::') && !html.includes('hdeco'), '')
}

// 6. 单段覆盖：:h[] 生效且标记不可见
{
  const base = render(cfg('h2: classic', '## 标题'))
  const over = render(cfg('h2: classic', '## 标题 :h[badge]:'))
  ok('单段覆盖改变输出', base !== over, `${base.length} vs ${over.length}`)
  ok('覆盖标记不可见', !over.includes(':h[') && !over.includes('h[badge]'), '')
}

// 7. 右侧装饰：CSS 三种形状
for (const shape of ['rect', 'circle', 'pill']) {
  const json = JSON.stringify({
    h2: 'my',
    recipes: { my: { id: 'my', layout: 'flex-card', lead: { size: '20px' }, surface: { bg: '%CARD_BG%', radius: '5px', padding: '8px 12px' }, bar: { show: true, width: '2px', color: '%MAIN%' }, tail: { show: true, shape, width: '40px', from: '%MAIN%', to: '%MAIN_SOFT%' } } },
  })
  const html = render(`::: hdeco\n${json}\n:::\n\n## 标题\n`)
  ok(`右侧装饰 ${shape}`, html.includes('display:flex') && html.includes('linear-gradient(90deg'), String(html.length))
}

// 8. CSS 自定义形状 6 预设（菱形/圆环/条纹/点阵/光晕/小花）
for (const preset of ['diamond', 'ring', 'stripe', 'dots', 'glow', 'flower']) {
  const json = JSON.stringify({
    h2: 'my',
    recipes: { my: { id: 'my', layout: 'flex-card', bar: { show: true, color: '%MAIN%' }, tail: { show: true, shape: 'css', width: '40px', height: '40px', from: '%MAIN%', to: '%MAIN_SOFT%', css: { preset } } } },
  })
  const html = render(`::: hdeco\n${json}\n:::\n\n## 标题\n`)
  const noSvg = !/<svg/i.test(html)
  ok(`CSS 预设 ${preset}`, html.length > 200 && noSvg, noSvg ? '纯 CSS' : '出现了 svg')
}

// 9. 装饰库形状（复用内置 flower）
{
  const json = JSON.stringify({ h2: 'my', recipes: { my: { id: 'my', layout: 'flex-card', tail: { show: true, shape: 'deco', deco: 'flower', width: '30px' } } } })
  const html = render(`::: hdeco\n${json}\n:::\n\n## 标题\n`)
  ok('装饰库形状复用', html.includes('<svg') && html.includes('display:flex'), '')
}

// 10. 非法 JSON → 不崩溃，回落经典样式
{
  let crash = null
  let html = ''
  try {
    html = render('::: hdeco\n{ 这不是 json\n:::\n\n## 标题\n')
  } catch (e) {
    crash = e.message
  }
  ok('非法 JSON 不崩溃', !crash && /<h2/.test(html), crash || '')
}

// 11. 未知配方 id → 回落经典
{
  const html = render(cfg('h2: 不存在的配方', '## 标题'))
  ok('未知配方回落经典', /<h2[^>]*>标题<\/h2>/.test(html), '')
}

// 12. 标题里的行内标记仍然生效
{
  const html = render(cfg('h2: badge', '## 带 **加粗** 和 :color[@1:彩色]: 的标题'))
  ok('标题内联标记共存', html.includes('<strong') && html.includes('#c9643e'), '')
}

// 13. 包在卡片里的标题也能装饰（嵌套渲染）
{
  const html = render(cfg('h2: underline', '::: card\n## 卡片里的标题\n:::'))
  ok('卡片内标题可装饰', html.includes('border-bottom'), '')
}

// 14. 正文其它内容不受影响
{
  const src = cfg('h2: card-bar-tail', '## 标题\n\n正文一段。\n\n- 列表项')
  const html = render(src)
  ok('正文 / 列表仍在', html.includes('<p ') && html.includes('<li '), '')
}

// 15. 只选 h3 时，h3 配置必须真的作用在 h3 上（预览按级别画）
{
  const base = JSON.parse(JSON.stringify(W.WeHeading.recipes['card-bar-tail']))
  base.id = 'cur'
  const cfg = { levels: { h3: 'cur' }, recipes: { cur: base } }
  const html = render('::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n### 这一节讲什么\n')
  ok('h3 级别生效', html.includes('display:flex'), '')
}

// 16. 只给单个标题：levels 为空，靠 :h[] 覆盖，另一个标题保持经典
{
  const base = JSON.parse(JSON.stringify(W.WeHeading.recipes['card-bar-tail']))
  base.id = 'one1'
  const cfg = { levels: {}, recipes: { one1: base } }
  const html = render('::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## A 标题 :h[one1]:\n\n正文\n\n## B 标题\n')
  ok('单标题应用：只有一个装饰', (html.match(/display:flex/g) || []).length === 1, '')
  ok('单标题应用：标记不可见', !html.includes(':h['), '')
}

console.log(`\n${failed === 0 ? 'ALL PASS' : failed + ' FAILED'}`)
process.exit(failed === 0 ? 0 : 1)
