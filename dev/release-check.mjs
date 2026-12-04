// 发布前预检：打 tag 之前跑一次，把「能提前发现」的问题挡掉
// 用法：node dev/release-check.mjs
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const problems = []
const notes = []

const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'))
const version = pkg.version
const tag = `v${version}`
notes.push(`版本：${version}（tag ${tag}）`)

// 1. index.js 的 VERSION 必须与 package.json 一致
const indexSrc = readFileSync(join(root, 'index.js'), 'utf8')
const m = /const VERSION = '([^']+)'/.exec(indexSrc)
if (!m) problems.push('index.js 里找不到 VERSION 常量')
else if (m[1] !== version) problems.push(`index.js VERSION=${m[1]} 与 package.json ${version} 不一致`)
else notes.push('index.js VERSION 一致 ✓')

// 2. CHANGELOG 必须有这个版本的小节
const changelog = readFileSync(join(root, 'CHANGELOG.md'), 'utf8')
if (!changelog.includes(`## ${version}`)) problems.push(`CHANGELOG.md 缺少「## ${version}」小节（Release 正文取自这里）`)
else notes.push('CHANGELOG 有对应小节 ✓')

// 3. 工作区必须干净（否则 tag 内容与提交不一致）
try {
  const dirty = execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim()
  if (dirty) problems.push(`工作区有未提交改动：\n${dirty}`)
  else notes.push('工作区干净 ✓')
} catch {
  notes.push('git 状态读取失败（跳过）')
}

// 4. 该版本是否已经发布过（发布后不能覆盖）
try {
  const out = execFileSync('npm', ['view', pkg.name, 'versions', '--json'], {
    cwd: root,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'ignore'],
  })
  const versions = JSON.parse(out)
  if (Array.isArray(versions) && versions.includes(version)) {
    problems.push(`npm 上已存在 ${version}，请先 npm version patch 再发`)
  } else {
    notes.push('npm 上没有这个版本 ✓')
  }
} catch {
  notes.push('npm 查询失败（离线？跳过这一项）')
}

// 5. tag 是否已存在（直接看 .git/refs/tags，避免 spawn git）
{
  const ref = join(root, '.git', 'refs', 'tags', tag)
  const packed = join(root, '.git', 'packed-refs')
  let exists = existsSync(ref)
  if (!exists && existsSync(packed)) {
    try {
      exists = readFileSync(packed, 'utf8').includes(`refs/tags/${tag}`)
    } catch {
      /* 忽略 */
    }
  }
  if (exists) notes.push(`本地已存在 tag ${tag}（会用 -f 覆盖）`)
}

console.log('— 发布预检 —')
for (const n of notes) console.log('  ·', n)
if (problems.length) {
  console.log('\n发现问题：')
  for (const p of problems) console.log('  ✗', p)
  process.exit(1)
}
console.log('\n全部通过，可以打 tag 发布。')
