// 包级集成测试：直接跑「构建产物 client.js 里的 vendor 沙箱」，
// 而不是像其他测试那样手工加载 vendor —— 这一层专门防 1.4.0 那类「Node 测试全绿、
// 真实插件里完全不生效」的漏绑缺陷。
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const ROOT = path.join(__dirname, '..')
const CLIENT = fs.readFileSync(process.env.CLIENT_FILE || path.join(ROOT, 'client.js'), 'utf8')

let failed = 0
const ok = (label, pass, detail = '') => {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

// 1. 把 client.js 里的 `const vendor = (function(){…})()` 整块切出来（按括号配平）
{
  const start = CLIENT.indexOf('const vendor = (function () {')
  if (start < 0) {
    ok('找到 vendor 沙箱', false, '标记不存在')
  } else {
    ok('找到 vendor 沙箱', true, '')
    let depth = 0
    let end = -1
    let inStr = null
    for (let i = start; i < CLIENT.length; i += 1) {
      const ch = CLIENT[i]
      if (inStr) {
        if (ch === '\\') i += 1
        else if (ch === inStr) inStr = null
        continue
      }
      if (ch === '"' || ch === "'" || ch === '`') {
        inStr = ch
        continue
      }
      if (ch === '(') depth += 1
      else if (ch === ')') {
        depth -= 1
        if (depth === 0) {
          end = CLIENT.indexOf('})()', i)
          break
        }
      }
    }
    const block = end > 0 ? CLIENT.slice(start, end + 4) : ''
    ok('切出 vendor 块', block.length > 1000, String(block.length) + ' 字符')

    // 在 Node 里执行它（内部自己声明了 window 沙箱）
    const ctx = vm.createContext({ console })
    vm.runInContext(block + '\n;globalThis.__vendor = vendor;', ctx, { filename: 'bundle-vendor.js' })
    const vendor = ctx.__vendor
    ok('vendor 可执行', !!vendor && typeof vendor === 'object', Object.keys(vendor || {}).join(','))

    // 这是本次 bug 的核心：每个模块都必须真的被暴露
    const EXPECT = ['themes', 'markdown', 'heading', 'decorations', 'render', 'checker', 'templates']
    const miss = EXPECT.filter((k) => !vendor[k])
    ok('vendor 暴露 7 个模块', miss.length === 0, miss.join(',') || 'ok')

    // 2. 真正用 bundle 里的 render + themes + heading 渲染一个 hdeco（走客户端同一条路径）
    if (vendor.render && vendor.themes && vendor.heading) {
      const th = JSON.parse(JSON.stringify(vendor.themes.get('morandi')))
      const cfg = {
        levels: { h2: 'cur' },
        recipes: {
          cur: {
            id: 'cur',
            layout: 'flex-card',
            bar: { show: true, width: '2px', color: '%MAIN%' },
            surface: { bg: '%CARD_BG%', radius: '6px', padding: '9px 18px' },
            tail: { show: true, shape: 'css', width: '40px', height: '40px', from: '%MAIN%', to: '%MAIN_SOFT%', css: { preset: 'diamond' } },
          },
        },
      }
      const src = '::: hdeco\n' + JSON.stringify(cfg) + '\n:::\n\n## 这一节讲什么\n'
      const html = vendor.render.render(src, th)
      ok('bundle 里标题装饰生效', html.includes('display:flex'), '')
      ok('bundle 里右侧装饰生效', html.includes('border-radius') && html.includes('#'), '')
      ok('bundle 里无令牌残留', !/%[A-Z_]+%/.test(html), '')

      // 3. 缩略图路径：只给 levels，靠 recipes 内置回落
      const thumb = vendor.render.render('::: hdeco\n{"levels":{"h2":"card-pill"},"recipes":{}}\n:::\n\n## 示例\n', th)
      ok('bundle 里缩略图可渲染', thumb.includes('display:flex'), '')
    }

    // 4. shell.js 里用到的每个 vendor.xxx 都必须真的存在（防「用了但没暴露」）
    const shell = fs.readFileSync(path.join(ROOT, 'src', 'shell.js'), 'utf8')
    const used = new Set()
    for (const m of shell.matchAll(/vendor\.([a-zA-Z]+)/g)) used.add(m[1])
    const notExposed = [...used].filter((k) => !vendor[k])
    ok('shell 引用的 vendor 成员都存在', notExposed.length === 0, notExposed.join(',') || [...used].join(','))
  }
}

console.log(`\n${failed === 0 ? 'ALL PASS' : failed + ' FAILED'}`)
process.exit(failed === 0 ? 0 : 1)
