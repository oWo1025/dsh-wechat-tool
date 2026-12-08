/**
 * 构建脚本（Node 版）。
 *
 * 与 dev/build.py 等价：把 src/style.js、vendor/*.js 内联进 src/shell.js，
 * 生成宿主加载的 client.js。改用 Node 是为了让 `npm pack` / CI 不必依赖 Python。
 *
 * 用法：node dev/build.mjs
 */
import { readFileSync, writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const VENDOR = ['themes.js', 'markdown.js', 'heading.js',
    'decorations.js', 'render.js', 'checker.js', 'templates.js']

const read = (rel) => readFileSync(join(ROOT, rel), 'utf8')

let shell = read('src/shell.js')
const style = read('src/style.js')

// 1. 文风分析内核
const STYLE_MARKER = '    /* @@STYLE@@ */'
if (!shell.includes(STYLE_MARKER)) throw new Error('找不到 STYLE 标记')
shell = shell.replace(STYLE_MARKER, style)

// 2. vendor：每段前加 ";\n" 防 ASI（`const window = {}` 紧跟 IIFE 会被解析成调用）
const VENDOR_MARKER = '      /* @@VENDOR@@ */'
if (!shell.includes(VENDOR_MARKER)) throw new Error('找不到 VENDOR 标记')
const chunks = VENDOR.map((name) => `;\n${read(join('vendor', name))}`)
const vendorBytes = VENDOR.reduce((sum, name) => sum + read(join('vendor', name)).length, 0)
shell = shell.replace(VENDOR_MARKER, chunks.join('\n'))

// 2.5 版本号：以 package.json 为准，避免手写常量和实际版本对不上
const pkgJson = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'))
shell = shell.replace(/const CLIENT_BUILD = '[^']*'/, `const CLIENT_BUILD = '${pkgJson.version}'`)

// 3. 基本校验
if (/^\s*import\s/m.test(shell)) throw new Error('client 里不能有 import')
if (!shell.includes("id: 'dsh-wechat-tool'")) throw new Error('模块 id 与包名不一致')

writeFileSync(join(ROOT, 'client.js'), shell, 'utf8')
const sha = createHash('sha256').update(shell).digest('hex').slice(0, 12)
console.log(`vendor: ${vendorBytes.toLocaleString('en-US')} 字符（${VENDOR.join(', ')}）`)
console.log(`client.js: ${shell.length.toLocaleString('en-US')} 字符 · sha256:${sha}`)
