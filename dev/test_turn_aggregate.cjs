// 验证「整轮聚合」：多步骤回复要拼全，且不串到别的轮
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const src = fs.readFileSync(path.join(__dirname, '..', 'client.js'), 'utf8')
const start = src.indexOf('function blocksToMarkdown(')
const end = src.indexOf('function AssistantImportAction(')
if (start < 0 || end < 0) throw new Error('找不到函数区间')
const code = src.slice(start, end)

const ctx = vm.createContext({ console })
vm.runInContext(code + '\n;globalThis.__b = blocksToMarkdown; globalThis.__f = findAssistantNode; globalThis.__c = collectTurnMarkdown;', ctx)

const snapshot = {
  order: ['a', 'b', 'c'],
  nodes: {
    valuesCache: [
      { data: { finalNode: { kind: 'assistant', messageId: 'm1', turn: 3, seq: 10, step: 0, blocks: [{ kind: 'text', text: '第一段：原因找到了。' }] } } },
      { data: { finalNode: { kind: 'assistant', messageId: 'm2', turn: 3, seq: 20, step: 1, blocks: [{ kind: 'text', text: '第二段：改法如下。' }] } } },
      { data: { finalNode: { kind: 'assistant', messageId: 'm3', turn: 9, seq: 90, step: 0, blocks: [{ kind: 'text', text: '别的轮，不该出现。' }] } } },
    ],
  },
}

const result = ctx.__c(snapshot, 'm2')
console.log('聚合结果：', JSON.stringify(result))

const checks = [
  ['包含第一段', result.includes('第一段：原因找到了')],
  ['包含第二段', result.includes('第二段：改法如下')],
  ['按顺序拼接', result.indexOf('第一段') < result.indexOf('第二段')],
  ['不串到别的轮', !result.includes('别的轮')],
  ['单独取节点仍可用', ctx.__b(snapshot.nodes.valuesCache[1].data.finalNode.blocks) === '第二段：改法如下。'],
]

let failed = 0
for (const [label, pass] of checks) {
  if (!pass) failed += 1
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}`)
}
console.log(failed === 0 ? '\nALL PASS' : `\n${failed} FAILED`)
process.exit(failed === 0 ? 0 : 1)
