# -*- coding: utf-8 -*-
"""A 组第二批：A4 草稿按篇分片存储；A1 关窗/切后台 flush；A3 跨窗口 storage 同步。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-tool\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ============================================================ A4 分片存储
sub(
    "    const DRAFTS_KEY = 'dsh-wechat-typeset.drafts.v1'",
    """    // v1：单键存全部草稿（旧版，保留作迁移来源与备份）
    const DRAFTS_KEY = 'dsh-wechat-typeset.drafts.v1'
    // v2：索引 + 每篇一个键。避免"改一个字重写 30MB 单体键"，也避免超配额一次性写失败
    const DRAFTS_INDEX_KEY = 'dsh-wechat-typeset.drafts.v2.index'
    const DRAFT_KEY_PREFIX = 'dsh-wechat-typeset.draft.v2.'
    /** 已写入 localStorage 的正文，用于增量写（只写改动的那几篇） */
    const savedContent = new Map()""",
    "keys",
)

old_load_start = s.index("    function loadDrafts() {")
old_load_end = s.index("    function saveDrafts(data) {")
old_save_end = s.index("    function newDraftId() {")

NEW = '''    function normalizeDraft(item) {
      return {
        id: String(item.id),
        name: String(item.name || '文稿').slice(0, 40),
        markdown: typeof item.markdown === 'string' ? item.markdown : '',
        updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
        date: typeof item.date === 'string' && /^\\d{4}-\\d{2}-\\d{2}$/.test(item.date) ? item.date : '',
      }
    }

    function readShards() {
      const raw = window.localStorage ? window.localStorage.getItem(DRAFTS_INDEX_KEY) : null
      if (!raw) return null
      const index = JSON.parse(raw)
      if (!index || !Array.isArray(index.items)) return null
      const items = index.items
        .filter((meta) => meta && typeof meta.id === 'string')
        .slice(0, 40)
        .map((meta) => {
          const body = window.localStorage.getItem(DRAFT_KEY_PREFIX + meta.id)
          const markdown = typeof body === 'string' ? body : ''
          savedContent.set(meta.id, markdown)
          return normalizeDraft({ ...meta, markdown })
        })
      const activeId = items.some((item) => item.id === index.activeId) ? index.activeId : items[0] ? items[0].id : ''
      return { activeId, items }
    }

    function loadDrafts() {
      try {
        const sharded = readShards()
        if (sharded) return sharded
      } catch (error) {
        console.error('[dsh-wechat-tool] 分片草稿读取失败：', error)
      }
      // 迁移 v1 单键数据（保留原键不删，作为一次免费备份）
      try {
        const raw = window.localStorage ? window.localStorage.getItem(DRAFTS_KEY) : null
        const data = raw ? JSON.parse(raw) : null
        if (data && Array.isArray(data.items)) {
          const items = data.items.filter((item) => item && typeof item.id === 'string').slice(0, 40).map(normalizeDraft)
          const activeId = items.some((item) => item.id === data.activeId) ? data.activeId : items[0] ? items[0].id : ''
          const migrated = { activeId, items }
          saveDrafts(migrated)
          return migrated
        }
      } catch (error) {
        console.error('[dsh-wechat-tool] v1 草稿迁移失败：', error)
      }
      return { activeId: '', items: [] }
    }

    /** 只写改动过的那几篇正文 + 一份索引；返回是否全部写成功。 */
    function saveDrafts(data) {
      try {
        if (!window.localStorage) return true
        const items = (data.items || []).slice(0, 40)
        for (const item of items) {
          if (savedContent.get(item.id) === item.markdown) continue
          window.localStorage.setItem(DRAFT_KEY_PREFIX + item.id, item.markdown)
          savedContent.set(item.id, item.markdown)
        }
        for (const id of Array.from(savedContent.keys())) {
          if (items.some((item) => item.id === id)) continue
          window.localStorage.removeItem(DRAFT_KEY_PREFIX + id)
          savedContent.delete(id)
        }
        window.localStorage.setItem(
          DRAFTS_INDEX_KEY,
          JSON.stringify({
            activeId: data.activeId || '',
            items: items.map((item) => ({ id: item.id, name: item.name, updatedAt: item.updatedAt, date: item.date || '' })),
          }),
        )
        return true
      } catch (error) {
        console.error('[dsh-wechat-tool] 草稿写入失败：', error)
        return false
      }
    }

'''
s = s[:old_load_start] + NEW + s[old_save_end:]
print("ok sharding")

# ============================================================ A1 关窗/切后台 flush
sub(
    """      // 来自消息按钮的稿子：按钮已经把内容写进宿主，这里只管切到内存""",
    """      // 关窗 / 切到后台：立刻把待写内容发出去，别让最后 700ms 的输入丢掉
      useEffect(() => {
        const onHide = () => flushStateNow(true)
        const onVisibility = () => {
          if (document.visibilityState === 'hidden') flushStateNow(true)
        }
        window.addEventListener('beforeunload', onHide)
        window.addEventListener('pagehide', onHide)
        document.addEventListener('visibilitychange', onVisibility)
        return () => {
          window.removeEventListener('beforeunload', onHide)
          window.removeEventListener('pagehide', onHide)
          document.removeEventListener('visibilitychange', onVisibility)
        }
      }, [])

      // 来自消息按钮的稿子：按钮已经把内容写进宿主，这里只管切到内存""",
    "flush-hooks",
)

# ============================================================ A3 跨窗口同步
sub(
    """      // 关窗 / 切到后台：立刻把待写内容发出去，别让最后 700ms 的输入丢掉""",
    """      // 另一个窗口改了草稿：合并进来，别让它被这个窗口的整块覆盖
      useEffect(() => {
        const onStorage = (event) => {
          if (!event || !event.key) return
          if (event.key !== DRAFTS_INDEX_KEY && !event.key.startsWith(DRAFT_KEY_PREFIX)) return
          const incoming = loadDrafts()
          const current = draftsRef.current
          if (!incoming.items.length) return
          const sameShape =
            incoming.activeId === current.activeId &&
            incoming.items.length === current.items.length &&
            incoming.items.every((item) => current.items.some((old) => old.id === item.id && old.updatedAt === item.updatedAt))
          if (sameShape) return
          setDrafts(incoming)
          const active = incoming.items.find((item) => item.id === incoming.activeId)
          if (active) setMarkdown(active.markdown)
        }
        window.addEventListener('storage', onStorage)
        return () => window.removeEventListener('storage', onStorage)
      }, [])

      // 关窗 / 切到后台：立刻把待写内容发出去，别让最后 700ms 的输入丢掉""",
    "storage-sync",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
