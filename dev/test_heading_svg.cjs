// 自定义 SVG 作为右侧装饰 + JSON 往返 + 缩略图数据可用性
// 关键：Node 里没有 localStorage，这里造一个最小桩，让装饰库读写走通
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')

const ROOT = path.join(__dirname, '..')

// 最小 localStorage 桩
const store = new Map()
const storage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, String(v)),
  removeItem: (k) => store.delete(k),
  clear: () => store.clear(),
}

const sandboxWindow = Object.create(globalThis)
sandboxWindow.localStorage = storage
const ctx = vm.createContext({ window: sandboxWindow, localStorage: storage, console })
for (const n of ['themes.js', 'heading.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js']) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'vendor', n), 'utf8'), ctx, { filename: n })
}
const W = ctx.window
for (const k of ['WeThemes', 'WeHeading', 'WeMarkdown', 'WeDecorations', 'WeRender', 'WeChecker']) ctx[k] = W[k]

const theme = W.WeThemes.get('sand')
theme.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

// 一段带 {main} / {line} 占位符的 SVG，代表用户上传的装饰
const CUSTOM_SVG =
  '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">' +
  '<circle cx="40" cy="40" r="30" fill="{main}"/><circle cx="40" cy="40" r="14" fill="{line}"/></svg>'

const prepared = W.WeDecorations.custom.prepare(CUSTOM_SVG, [], { maxH: 160, maxW: 200 })
ok('自定义 SVG 可归一化', !!(prepared && prepared.svg), prepared && prepared.svg ? String(prepared.svg.length) + ' 字符' : '')

const id = W.WeDecorations.custom.add('我的圆环', CUSTOM_SVG, { maxH: 160, maxW: 200 })
ok('加入装饰库拿到 id', typeof id === 'string' && id.indexOf('custom_') === 0, id)

const list = W.WeDecorations.custom.list()
ok('装饰库能列出', Array.isArray(list) && list.some((x) => x.id === id), String(list.length) + ' 个')

const fn = W.WeDecorations.getFn(id)
ok('getFn 能取到自定义装饰', typeof fn === 'function', '')

// 用它当右侧装饰：tail.shape = deco, deco = id
const cfg = {
  levels: { h2: 'cur' },
  recipes: {
    cur: {
      id: 'cur',
      layout: 'flex-card',
      bar: { show: true, width: '2px', color: '%MAIN%' },
      surface: { bg: '%CARD_BG%', radius: '6px', padding: '9px 18px' },
      tail: { show: true, shape: 'deco', deco: id, width: '42px', height: '42px', color: '%MAIN%', color2: '%MAIN_SOFT%' },
    },
  },
}
const src = '::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## 标题\n'
const html = W.WeRender.render(src, theme)

ok('自定义装饰渲染成 svg', html.includes('<svg'), '')
ok('装饰尺寸被改写为 42', /width="42"/.test(html) || html.includes('width:42px'), '')
ok('没有 class / style 标签', !/\sclass="/.test(html) && !/<style/i.test(html), '')
ok('令牌换成了实际色值', !/%[A-Z_]+%/.test(html) && /#[0-9a-f]{6}/i.test(html), '')

// 删掉后不应再渲染出 svg
W.WeDecorations.custom.remove(id)
const html2 = W.WeRender.render(src, theme)
ok('删除后不再输出 svg', !html2.includes('<svg'), '')

// JSON 往返：导出的配置能被重新解析并渲染
const round = JSON.parse(JSON.stringify(cfg))
const html3 = W.WeRender.render('::: hdeco\n' + JSON.stringify(round) + '\n:::\n\n## 标题\n', theme)
ok('配置 JSON 可往返', html3.includes('<h2') && html3.length > 200, String(html3.length))

// 缩略图数据：每个配方都能单独渲染（面板卡片用）
const recipes = Object.keys(W.WeHeading.recipes)
let thumbOk = 0
for (const rid of recipes) {
  const t = W.WeRender.render('::: hdeco\n' + JSON.stringify({ levels: { h2: rid }, recipes: {} }) + '\n:::\n\n## 示例标题\n', theme)
  if (t && t.includes('<h2') && t.length > 60) thumbOk += 1
}
ok('7 个配方缩略图都能渲染', thumbOk === recipes.length, `${thumbOk}/${recipes.length}`)

console.log(`\n${failed === 0 ? 'ALL PASS' : failed + ' FAILED'}`)
process.exit(failed === 0 ? 0 : 1)
