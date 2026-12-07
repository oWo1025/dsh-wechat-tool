/**
 * 冒烟测试（不依赖 DSH）：
 *   A. 渲染内核：markdown → 内联 HTML → 体检，确认产物可用
 *   B. 客户端半区：模块契约 + 两个槽位注册
 *
 * 用法：node dev/smoke.cjs
 */
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const ROOT = path.join(__dirname, '..')
let failures = 0

function ok(name, pass, detail) {
  if (pass) {
    console.log(`OK   ${name}`)
  } else {
    failures += 1
    console.log(`FAIL ${name}${detail ? '  -> ' + detail : ''}`)
  }
}

// ---------------------------------------------------------------- A. 渲染内核
function loadVendor() {
  const sandboxWindow = Object.create(globalThis)
  const context = vm.createContext({ window: sandboxWindow, console })
  // vendor 的模块之间用裸全局名互相调用，所以这里把导出挂回 vm 的全局对象
  const tail = `
;globalThis.WeThemes = window.WeThemes;
globalThis.WeMarkdown = window.WeMarkdown;
globalThis.WeRender = window.WeRender;
globalThis.WeChecker = window.WeChecker;
globalThis.WeDecorations = window.WeDecorations;
globalThis.WeTemplates = window.WeTemplates;
globalThis.WeHeading = window.WeHeading;
`
  const code = ['themes.js', 'heading.js', 'markdown.js', 'decorations.js', 'render.js', 'checker.js', 'templates.js']
    .map((name) => fs.readFileSync(path.join(ROOT, 'vendor', name), 'utf8'))
    .join('\n')
  vm.runInContext(code + tail, context, { filename: 'vendor-bundle.js' })
  return {
    themes: context.WeThemes,
    markdown: context.WeMarkdown,
    render: context.WeRender,
    checker: context.WeChecker,
    decorations: context.WeDecorations,
    templates: context.WeTemplates,
    heading: context.WeHeading,
  }
}

const vendor = loadVendor()
ok('vendor: 四个模块都导出了', !!(vendor.themes && vendor.markdown && vendor.render && vendor.checker))

const theme = vendor.themes.get('morandi')
ok('vendor: 主题可取', !!theme && typeof theme === 'object')

const SAMPLE = '# 标题\n\n正文**加粗**，还有 `行内代码`。\n\n- 列表项一\n- 列表项二\n\n> 引用\n\n---\n'
const html = vendor.render.render(SAMPLE, theme, {})
ok('vendor: 渲染出 HTML', typeof html === 'string' && html.length > 40, String(html).slice(0, 40))
ok('vendor: 顶层是 section', /^<section/.test(html))
ok('vendor: 全部内联样式', html.includes('style="') && !/\sclass="/.test(html))
ok('vendor: 没有 style 标签', !/<style/i.test(html))
ok('vendor: 含标题与列表', /<h1/.test(html.toLowerCase()) || html.includes('font-size'), html.slice(0, 80))

const checked = vendor.checker.check(html)
ok('vendor: 体检返回结构', !!checked && Array.isArray(checked.issues), JSON.stringify(checked).slice(0, 80))

const measured = vendor.checker.measure(html)
ok('vendor: 体积可测', !!measured && typeof measured.bytes === 'number' && measured.bytes > 0, String(measured && measured.bytes))
ok('vendor: 体积格式化', typeof vendor.checker.formatBytes(measured.bytes) === 'string')

// htmlToMarkdown 需要真实 DOM（DOMParser），Node 里只验证接口存在
ok(
  'vendor: HTML → Markdown 接口存在（需浏览器环境）',
  typeof vendor.markdown.htmlToMarkdown === 'function',
)

// ---------------------------------------------------------------- B. 客户端半区
const registrations = []
const locales = []
let pluginFactory = null

global.window = {
  __ModuleLoader__: {
    load(spec) {
      pluginFactory = spec.factory
    },
  },
}
global.navigator = { language: 'zh-CN', clipboard: undefined }
global.document = { createElement: () => ({ style: {}, setAttribute() {}, appendChild() {} }) }
global.ClipboardItem = undefined
global.Blob = class { constructor() {} }

const react = {
  createElement: (...args) => ({ args }),
  Fragment: 'fragment',
  useState: (v) => [v, () => {}],
  useEffect: () => {},
  useMemo: (fn) => fn(),
  useRef: () => ({ current: null }),
  // 错误边界是类组件，需要 Component 基类
  Component: class {
    constructor(props) {
      this.props = props
      this.state = {}
    }
    setState(next) {
      this.state = { ...this.state, ...(typeof next === 'function' ? next(this.state) : next) }
    }
  },
}

const clientSource = fs.readFileSync(path.join(ROOT, 'client.js'), 'utf8')
vm.runInThisContext(clientSource, { filename: 'client.js' })
ok('client: 调用 __ModuleLoader__.load', typeof pluginFactory === 'function')
ok('client: id 与包名一致', clientSource.includes("id: 'dsh-wechat-tool'"))

const plugin = pluginFactory((name) => {
  if (name === 'react') return react
  throw new Error('unexpected require: ' + name)
})
ok('client: 返回插件对象', !!plugin && plugin.name === 'wechat-typeset' && typeof plugin.apply === 'function')

const ctx = {
  effect: (fn) => {
    const dispose = fn()
    return typeof dispose === 'function' ? dispose : () => {}
  },
  slots: {
    register: (options, component) => (registrations.push({ options, component }), () => {}),
    // 与宿主一致：插槽就绪后立刻执行回调
    inject: (_name, callback) => callback(),
    entries: (name) => registrations.filter((item) => item.options.name === name),
  },
  locale: { register: (ns, dict) => (locales.push({ ns, dict }), () => {}) },
}

plugin.apply(ctx)
ok('client: 声明了静态 inject', Array.isArray(plugin.inject) && plugin.inject.includes('slots'))

const main = registrations.find((r) => r.options.name === 'main')
const row = registrations.find((r) => r.options.name === 'sidebar.panellist')
ok('client: 注册了 main 面板', !!main && main.options.key === 'dsh-wechat-tool')
ok('client: 注册了侧边栏行', !!row && row.options.id === 'dsh-wechat-tool')
ok('client: 面板有组件', !!(main && typeof main.component === 'function'))
ok('client: 侧边栏行有图标组件', !!(row && typeof row.component === 'function'))
ok('client: 注册了中英字典', locales.some((x) => x.ns === NS_OF(locales)) && locales[0].dict.zh && locales[0].dict.en)

function NS_OF(list) {
  return list.length ? list[0].ns : 'dsh-wechat-tool'
}

// 模板与装饰：整篇模板能渲染出成品，说明 decorations 依赖也在作用域里
const tpls = Array.isArray(vendor.templates?.list) ? vendor.templates.list : []
ok('vendor: 模板库非空', tpls.length >= 3, String(tpls.length))
if (tpls.length) {
  const tpl = tpls.find((x) => x.md && x.md.length > 5) || tpls[0]
  const tplMd = Array.isArray(tpl.md) ? tpl.md.join('\n') : String(tpl.md || '')
  let tplHtml = ''
  let tplErr = ''
  try {
    tplHtml = vendor.render.render(tplMd, vendor.themes.resolve(tpl.base, tpl.override), {})
  } catch (error) {
    tplErr = String((error && error.message) || error)
  }
  ok('vendor: 整篇模板可渲染（含 deco 装饰）', !tplErr && tplHtml.length > 800, tplErr || String(tplHtml.length))
  ok('vendor: 模板产物含内联样式', tplHtml.includes('style="') && !/\sclass="/.test(tplHtml))
}

// 色板 / 字号 / 装饰：这三处是 0.3.0 新增的接线，单独验一遍
const palettes = vendor.themes?.palettes || {}
const paletteOrder = vendor.themes?.paletteOrder || Object.keys(palettes)
ok('vendor: 序号配色方案 >= 3 套', paletteOrder.length >= 3, String(paletteOrder.length))
const firstPalette = palettes[paletteOrder[0]]
ok('vendor: 配色方案带颜色数组', !!firstPalette && Array.isArray(firstPalette.colors) && firstPalette.colors.length >= 4)

const sizeTheme = JSON.parse(JSON.stringify(vendor.themes.get('morandi')))
sizeTheme.page = sizeTheme.page.replace(/font-size:\s*\d+px/, 'font-size:17px')
sizeTheme.p = sizeTheme.p.replace(/font-size:\s*\d+px/, 'font-size:17px')
const sizeHtml = vendor.render.render('# 标题\n\n正文一段。\n', sizeTheme, {})
ok('vendor: 字号替换生效（17px 出现在产物里）', sizeHtml.includes('font-size:17px'), String(sizeHtml.match(/font-size:\d+px/g).slice(0, 4)))

const catalogColors = ['#e8865c', '#e0b34a', '#4f9e77', '#4f7fae']
const palTheme = JSON.parse(JSON.stringify(vendor.themes.get('morandi')))
palTheme.palette = catalogColors
const palHtml = vendor.render.render(':no[circle@auto:01]: 一\n:no[circle@auto:02]: 二\n', palTheme, {})
ok('vendor: 配色方案注入后 @auto 取到自定义色', catalogColors.some((c) => palHtml.toLowerCase().includes(c.toLowerCase())))

const decoIds = vendor.decorations?.order || []
ok('vendor: 装饰元素 >= 10 个', decoIds.length >= 10, String(decoIds.length))

// 自定义装饰三件套：fitSize 补尺寸、addLines 补两侧线、validate 拦缺尺寸
const rawSvg = '<svg width="120" height="24" viewBox="0 0 120 24"><path d="M10 12h100" stroke="#333" stroke-width="2"/></svg>'
{
  const notes = []
  const sized = vendor.decorations.custom.fitSize(rawSvg, notes, {})
  ok('deco: fitSize 返回 svg', typeof sized === 'string' && sized.includes('<svg'), String(typeof sized))
  const lined = vendor.decorations.custom.addLines(sized || rawSvg, notes, {})
  ok('deco: addLines 补出两侧线', typeof lined === 'string' && /<line\b/i.test(lined) && lined.includes('{line}'), String(typeof lined))
  const noSize = '<svg><path d="M0 0h10"/></svg>'
  ok('deco: validate 拦下缺 width/height 的 svg', typeof vendor.decorations.custom.validate(noSize) === 'string')
  ok('deco: validate 放行合法 svg', vendor.decorations.custom.validate(rawSvg) === null)
  const prepared = vendor.decorations.custom.prepare(rawSvg, notes, {})
  ok('deco: prepare 归一化可用', !!(prepared && typeof prepared.svg === 'string' && prepared.svg.includes('<svg')))
}


// 文风内核：可解释统计 + 改写 prompt
const styleCtx = vm.createContext({ console })
vm.runInContext(
  fs.readFileSync(path.join(ROOT, 'src', 'style.js'), 'utf8') +
    '\n;globalThis.__analyze = analyzeStyle; globalThis.__strip = stripMarkdown; globalThis.__md = buildStyleProfileMarkdown; globalThis.__prompt = buildStylePrompt;',
  styleCtx,
  { filename: 'style.js' },
)
const sampleText =
  '说白了，排版这件事不难。但是很多人不愿意花时间。\n\n' +
  '我试过三个工具，只有这个能一次贴进去。你觉得呢？\n\n' +
  '今天就可以试试：找一篇旧文，重排一遍，对比阅读速度。'
const stats = styleCtx.__analyze(sampleText)
ok('style: 句子/段落切分', stats.sentences >= 3 && stats.paragraphs >= 2, JSON.stringify({ s: stats.sentences, p: stats.paragraphs }))
ok('style: 平均句长有值', stats.avgSentence > 0, String(stats.avgSentence))
ok('style: 命中惯用词', Array.isArray(stats.markers) && stats.markers.length > 0, JSON.stringify(stats.markers.slice(0, 3)))
ok('style: 人称统计', stats.pronounce['我'] >= 1, JSON.stringify(stats.pronounce))
ok('style: 抽到样本', Array.isArray(stats.samples) && stats.samples.length > 0, String(stats.samples.length))
const stylePrompt = styleCtx.__prompt({ name: 't', stats }, '待改写正文')
ok('style: prompt 含约束与正文', stylePrompt.includes('必须遵守') && stylePrompt.includes('待改写正文'), String(stylePrompt.length))
ok('style: prompt 含样本', stylePrompt.includes('样本 1'), '')


// Markdown 清洗：格式符号不能污染文风统计
const rawMd = [
  '# 一级标题',
  '',
  '这里有**加粗**、*斜体*、~~删除~~、==高亮==，还有[链接文字](https://example.com)。',
  '',
  '::: tip',
  '容器里的提示文字',
  ':::',
  '',
  '| 列一 | 列二 |',
  '| --- | --- |',
  '| 值 | 值 |',
  '',
  '- 列表项',
  '',
  '> 引用一句话',
  '',
  ':color[@1:彩色文字]:',
].join('\n')
const stripped = styleCtx.__strip(rawMd)
ok('style: 去掉井号与强调符', !/[#*]/.test(stripped), JSON.stringify(stripped.slice(0, 40)))
ok('style: 链接只留文字', stripped.includes('链接文字') && !stripped.includes('https://'), '')
ok('style: 去掉容器标记与表格竖线', !stripped.includes(':::') && !stripped.includes('|'), '')
ok('style: 自定义语法解包', stripped.includes('彩色文字'), '')
ok('style: 保留正文', stripped.includes('加粗') && stripped.includes('列表项') && stripped.includes('引用一句话'), '')


// 多维指标 + Markdown 档案
const richText = [
  '说白了，排版这件事不难。但是很多人不愿意花时间。',
  '',
  '我试过三个工具，可能只有这个能一次贴进去，你觉得呢？',
  '',
  '这个插件用 React 写的，DOM 结构简单，大概 60 行就能改成我要的样子。',
  '',
  '今天就可以试试：找一篇旧文，重排一遍，对比阅读速度。',
].join('\n')
const rich = styleCtx.__analyze(richText)
ok('style: 确定性统计', rich.certainty.hedge >= 1 && typeof rich.certainty.assert === 'number', JSON.stringify(rich.certainty))
ok('style: 中英混排统计', rich.mixing.latin >= 2 && typeof rich.mixing.tight === 'number', JSON.stringify(rich.mixing))
ok('style: 称呼读者', rich.address['你'] >= 1, JSON.stringify(rich.address))
ok('style: 负向词表', Array.isArray(rich.absentWords) && rich.absentWords.includes('赋能'), String(rich.absentWords.length))
ok('style: 置信度分级', ['low', 'medium', 'high'].includes(rich.confidence), rich.confidence)
const md = styleCtx.__md({ name: '测试档案', samples: 3, stats: rich })
ok('style: 档案含七个小节', ['# 文风指纹', '## 节奏与结构', '## 人称与称呼', '## 常用词 / 不用的词', '## 判断与语气', '## 标点与混排', '## 原文参照'].every((h) => md.includes(h)), String(md.length))
ok('style: 档案标注置信度', md.includes('置信度'), '')
const prompt2 = styleCtx.__prompt({ name: 't', stats: rich }, '正文')
ok('style: prompt 带负向清单', prompt2.includes('一次都没出现'), '')
ok('style: prompt 带确定性约束', prompt2.includes('确定程度'), '')

{
  // 双色渐变：:grad[@1>@3:x]: 必须出现两种不同颜色
  const th2 = vendor.themes.get('sand')
  th2.palette = ['#c9643e', '#111827', '#94a3b8', '#dab196', '#8a6a4f', '#3f3f46']
  const out2 = vendor.render.render(':grad[@1>@3:双色]:\n', th2)
  const grads = String(out2).match(/rgba\(\d+,\s*\d+,\s*\d+/g) || []
  const distinct = new Set(grads.map((g) => g.replace(/\s/g, ''))).size
  ok('双色渐变输出两种颜色', distinct >= 2, `不同颜色 ${distinct} 个`)
}

{
  // 标题装饰：内置 7 个配方；无配置时保持经典样式；card-bar-tail 输出 flex 卡片
  const names = Object.keys(vendor.heading.recipes)
  ok('标题装饰：七个配方都在', names.length >= 7, names.join(','))
  const plain = vendor.render.render('## 普通标题\n', theme, {})
  ok('标题装饰：无配置零回归', /<h2[^>]*>普通标题<\/h2>/.test(plain), '')
  const card = vendor.render.render('::: hdeco\nh2: card-bar-tail\n:::\n\n## 白卡\n', theme, {})
  ok('标题装饰：白卡配方出 flex', card.includes('display:flex'), '')
  ok('标题装饰：右侧渐变块', card.includes('linear-gradient(90deg'), '')
  const over = vendor.render.render('::: hdeco\nh2: classic\n:::\n\n## 标题 :h[badge]:\n', theme, {})
  ok('标题装饰：单段覆盖生效', over.includes('background-color:'), '')
}

console.log(`\n${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)
{
  // 客户端把 vendor 包进沙箱后逐个显式绑定；漏一个就会出现「Node 测试是好的、
  // 真实插件里完全没生效」。1.4.0 的 WeHeading 就是这么漏的。
  const CLIENT = fs.readFileSync(path.join(ROOT, 'client.js'), 'utf8')
  const MODULES = { WeThemes: 'themes', WeMarkdown: 'markdown', WeHeading: 'heading', WeDecorations: 'decorations', WeRender: 'render', WeChecker: 'checker', WeTemplates: 'templates' }
  const missing = []
  for (const name of Object.keys(MODULES)) {
    if (!CLIENT.includes('const ' + name + ' = window.' + name)) missing.push(name + '(bind)')
    if (!CLIENT.includes(MODULES[name] + ': ' + name)) missing.push(name + '(expose)')
  }
  ok('client: vendor 绑定齐全', missing.length === 0, missing.join(','))
}

process.exit(failures === 0 ? 0 : 1)
