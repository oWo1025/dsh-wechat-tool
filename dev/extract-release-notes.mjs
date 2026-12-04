// 从 CHANGELOG.md 抽出指定版本的更新说明，供 GitHub Release 使用
// 用法：node dev/extract-release-notes.mjs v1.3.0   → 标准输出打印 Markdown
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const tag = (process.argv[2] || '').replace(/^v/, '').trim()
const text = readFileSync(join(here, '..', 'CHANGELOG.md'), 'utf8')

if (!tag) {
  console.error('usage: node dev/extract-release-notes.mjs v1.2.3')
  process.exit(2)
}

const lines = text.split('\n')
const start = lines.findIndex((line) => /^##\s+/.test(line) && line.includes(tag))
if (start < 0) {
  // 找不到就用整份 CHANGELOG 的前 60 行兜底，至少不空
  console.log(lines.slice(0, 60).join('\n'))
  process.exit(0)
}

let end = start + 1
while (end < lines.length && !/^##\s+/.test(lines[end])) end += 1

const body = lines
  .slice(start, end)
  .join('\n')
  .trim()
console.log(body)
