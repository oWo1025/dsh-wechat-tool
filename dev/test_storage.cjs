// 验证草稿存储层：分片、迁移、增量写、配额失败
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const src = fs.readFileSync(path.join(__dirname, '..', 'client.js'), 'utf8')
const start = src.indexOf("const DRAFTS_KEY = 'dsh-wechat-typeset.drafts.v1'")
const end = src.indexOf('function newDraftId()')
if (start < 0 || end < 0) throw new Error('找不到存储层代码')
const code = src.slice(start, end)

function makeEnv({ quotaAt = Infinity } = {}) {
  const store = new Map()
  let writes = 0
  const localStorage = {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => {
      writes += 1
      if (writes > quotaAt) {
        const error = new Error('QuotaExceededError')
        error.name = 'QuotaExceededError'
        throw error
      }
      store.set(k, String(v))
    },
    removeItem: (k) => store.delete(k),
  }
  const ctx = vm.createContext({ window: { localStorage }, console, Date })
  vm.runInContext(code + '\n;globalThis.__load = loadDrafts; globalThis.__save = saveDrafts;', ctx, { filename: 'storage.js' })
  return { ctx, store, resetWrites: () => (writes = 0), writes: () => writes }
}

const checks = []
const ok = (label, pass, detail = '') => {
  checks.push({ label, pass })
  console.log(`${pass ? 'OK  ' : 'FAIL'} ${label}${detail ? ' — ' + detail : ''}`)
}

// 1) 写入分片，不写 v1 单体键
{
  const env = makeEnv()
  const data = {
    activeId: 'd1',
    items: [
      { id: 'd1', name: '文稿 1', markdown: 'AAA', updatedAt: 1, date: '2026-12-05' },
      { id: 'd2', name: '文稿 2', markdown: 'BBB', updatedAt: 2, date: '' },
    ],
  }
  const saved = env.ctx.__save(data)
  ok('saveDrafts 返回 true', saved === true)
  ok('写了索引键', env.store.has('dsh-wechat-typeset.drafts.v2.index'))
  ok('每篇一个正文键', env.store.get('dsh-wechat-typeset.draft.v2.d1') === 'AAA' && env.store.get('dsh-wechat-typeset.draft.v2.d2') === 'BBB')
  ok('不再写 v1 单体键', !env.store.has('dsh-wechat-typeset.drafts.v1'))

  // 2) 读回来一致
  const back = env.ctx.__load()
  ok('loadDrafts 读回两篇', back.items.length === 2 && back.activeId === 'd1')
  ok('保留排期日期', back.items.find((i) => i.id === 'd1').date === '2026-12-05')

  // 3) 增量写：只改一篇，只写一个正文键
  env.resetWrites()
  const data2 = { activeId: 'd1', items: [data.items[0], { ...data.items[1], markdown: 'BBB2' }] }
  env.ctx.__save(data2)
  ok('只写改动的那一篇（1 次正文写 + 1 次索引）', env.writes() === 2, `实际 ${env.writes()} 次`)

  // 4) 删除一篇会清理正文键
  const data3 = { activeId: 'd2', items: [data2.items[1]] }
  env.ctx.__save(data3)
  ok('删除后清理正文键', !env.store.has('dsh-wechat-typeset.draft.v2.d1'))
}

// 5) 从 v1 迁移
{
  const env = makeEnv()
  env.store.set(
    'dsh-wechat-typeset.drafts.v1',
    JSON.stringify({ activeId: 'x1', items: [{ id: 'x1', name: '旧稿', markdown: 'OLD', updatedAt: 9, date: '' }] }),
  )
  const back = env.ctx.__load()
  ok('v1 数据能迁移出来', back.items.length === 1 && back.items[0].markdown === 'OLD')
  ok('迁移后写了 v2 索引', env.store.has('dsh-wechat-typeset.drafts.v2.index'))
  ok('v1 原键保留作备份', env.store.has('dsh-wechat-typeset.drafts.v1'))
}

// 6) 配额失败要返回 false（不能假装成功）
{
  const env = makeEnv({ quotaAt: 1 })
  const saved = env.ctx.__save({ activeId: 'q1', items: [{ id: 'q1', name: 'q', markdown: 'X', updatedAt: 1, date: '' }] })
  ok('配额写满时返回 false', saved === false)
}

const failed = checks.filter((c) => !c.pass).length
console.log(failed === 0 ? '\nALL PASS' : `\n${failed} FAILED`)
process.exit(failed === 0 ? 0 : 1)
