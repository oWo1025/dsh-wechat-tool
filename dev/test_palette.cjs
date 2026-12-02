// 验证颜色解析与自定义配色接线
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const src = fs.readFileSync(path.join(__dirname, '..', 'client.js'), 'utf8')
const start = src.indexOf('function parseColor(')
const end = src.indexOf('const PALETTE_KEY', start)
if (start < 0 || end < 0) throw new Error('找不到 parseColor')

const ctx = vm.createContext({ console })
vm.runInContext(src.slice(start, end) + '\n;globalThis.__p = parseColor;', ctx)

const cases = [
  ['#abc', '#aabbcc'],
  ['abc', '#aabbcc'],
  ['#A1B2C3', '#a1b2c3'],
  ['rgb(255, 0, 16)', '#ff0010'],
  ['rgb(0,0,0)', '#000000'],
  ['rgba(18, 52, 86, 0.8)', '#123456'],
  ['nope', null],
  ['', null],
]

let failed = 0
for (const [input, expect] of cases) {
  const got = ctx.__p(input)
  const pass = got === expect
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${JSON.stringify(input)} -> ${JSON.stringify(got)} (期望 ${JSON.stringify(expect)})`)
}

// 接线检查
const wiring = [
  ["下拉含自定义项", src.includes("id: 'custom'")],
  ["buildTheme 接收 customPalette", src.includes('customPalette } = options')],
  ["自定义项参与取色", src.includes("paletteId === 'custom' && Array.isArray(customPalette)")],
  ["颜色存 localStorage", src.includes("dsh-wechat-typeset.palette.v1")],
  ["调色浮层存在", src.includes('wt-palette-pop')],
]
for (const [label, pass] of wiring) {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}`)
}

console.log(failed === 0 ? '\nALL PASS' : `\n${failed} FAILED`)
process.exit(failed === 0 ? 0 : 1)
