# -*- coding: utf-8 -*-
"""A 组修复（第一批）：A1 关闭前落盘 + 最长 2 秒强制写；A2 撤销栈按文稿隔离并修合并逻辑；A5 档案条数统一。"""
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


# ============================================================ A1 落盘：防抖 + 最长等待 + 关闭前 flush
sub(
    """    let saveTimer = 0
    /** 700ms 防抖；返回 Promise<boolean>，让界面能显示"到底存没存上"。 */
    function saveStateSoon(snapshot) {
      if (saveTimer) clearTimeout(saveTimer)
      return new Promise((resolve) => {
        saveTimer = setTimeout(() => {
          saveTimer = 0
          fetch(`${ROUTE}/state`, {
            method: 'POST',
            headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
            body: JSON.stringify(snapshot),
          })
            .then((response) => resolve(!!response && response.ok))
            .catch(() => resolve(false))
        }, 700)
      })
    }""",
    """    let saveTimer = 0
    let pendingSnapshot = null
    let pendingSince = 0

    function postState(snapshot, keepalive) {
      return fetch(`${ROUTE}/state`, {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'x-wt-client': 'wechat-typeset' },
        body: JSON.stringify(snapshot),
        keepalive: !!keepalive,
      })
        .then((response) => !!response && response.ok)
        .catch(() => false)
    }

    /**
     * 防抖保存，但**最长等 2 秒**：用户连续打字不停顿时，也会每 2 秒落一次盘。
     * 返回 Promise<boolean>，让界面能显示"到底存没存上"。
     */
    function saveStateSoon(snapshot) {
      pendingSnapshot = snapshot
      if (!pendingSince) pendingSince = Date.now()
      if (saveTimer) clearTimeout(saveTimer)
      const waited = Date.now() - pendingSince
      const delay = Math.max(0, Math.min(700, 2000 - waited))
      return new Promise((resolve) => {
        saveTimer = setTimeout(() => {
          saveTimer = 0
          const snap = pendingSnapshot
          pendingSnapshot = null
          pendingSince = 0
          if (!snap) {
            resolve(true)
            return
          }
          postState(snap, false).then(resolve)
        }, delay)
      })
    }

    /** 关窗 / 切到后台时立刻把待写内容发出去（keepalive 让它活过页面卸载）。 */
    function flushStateNow(keepalive) {
      if (saveTimer) {
        clearTimeout(saveTimer)
        saveTimer = 0
      }
      const snap = pendingSnapshot
      pendingSnapshot = null
      pendingSince = 0
      if (snap) postState(snap, keepalive)
    }""",
    "save-throttle",
)

# ============================================================ A2 撤销栈：按文稿隔离 + 修合并
sub(
    """      const commit = (next) => {
        if (next === markdown) return
        const now = Date.now()
        if (now - lastPushAt.current < 600 && past.current.length > 0) {
          past.current[past.current.length - 1] = markdown
        } else {
          past.current.push(markdown)
          if (past.current.length > 120) past.current.shift()
        }
        lastPushAt.current = now
        future.current = []
        setMarkdown(next)
      }""",
    """      const bumpHistory = () => setHistoryTick((n) => n + 1)

      /**
       * 记一步历史。
       * 600ms 内的连续输入算"一串"，只保留这一串**开始之前**的快照——
       * 旧实现每次把最后一条覆盖成当前值，结果一串输入只能回退一个字符。
       */
      const commit = (next) => {
        if (next === markdown) return
        const now = Date.now()
        const sameBurst = now - lastPushAt.current < 600
        if (!sameBurst) {
          past.current.push(markdown)
          // 按字符预算裁剪，长文不至于把内存撑爆
          let total = past.current.reduce((sum, item) => sum + item.length, 0)
          while (past.current.length > 120 || (total > 2000000 && past.current.length > 2)) {
            total -= past.current[0].length
            past.current.shift()
          }
        }
        lastPushAt.current = now
        future.current = []
        setMarkdown(next)
        bumpHistory()
      }

      /** 切换/新建/删除文稿时清空历史，避免把 A 的内容撤到 B 里。 */
      const resetHistory = () => {
        past.current = []
        future.current = []
        lastPushAt.current = 0
        bumpHistory()
      }""",
    "commit",
)

sub(
    """      const undo = () => {
        if (!past.current.length) return
        const previous = past.current.pop()
        future.current.push(markdown)
        lastPushAt.current = 0
        setMarkdown(previous)
      }""",
    """      const undo = () => {
        if (!past.current.length) return
        const previous = past.current.pop()
        future.current.push(markdown)
        lastPushAt.current = 0
        setMarkdown(previous)
        bumpHistory()
      }""",
    "undo",
)

sub(
    """      const redo = () => {
        if (!future.current.length) return
        const next = future.current.pop()
        past.current.push(markdown)""",
    """      const redo = () => {
        if (!future.current.length) return
        const next = future.current.pop()
        past.current.push(markdown)
        bumpHistory()""",
    "redo",
)

sub(
    "      const lastPushAt = useRef(0)",
    "      const lastPushAt = useRef(0)\n      // 只为触发重渲染：撤销/重做按钮的可用性要跟着历史栈变化\n      const [historyTick, setHistoryTick] = useState(0)",
    "history-tick",
)

# 切换 / 新建 / 删除时清历史
sub(
    """        setDrafts(next)
        saveDrafts(next)
        setMarkdown(target.markdown)
        setOnboarded(true)
      }""",
    """        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        setMarkdown(target.markdown)
        setOnboarded(true)
      }""",
    "switch-reset",
)

sub(
    """        const next = { activeId: draft.id, items: [...items, draft] }
        setDrafts(next)
        saveDrafts(next)
        setMarkdown('')
        setOnboarded(true)""",
    """        const next = { activeId: draft.id, items: [...items, draft] }
        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        setMarkdown('')
        setOnboarded(true)""",
    "create-reset",
)

sub(
    """        setDrafts(next)
        saveDrafts(next)
        if (next.activeId) {""",
    """        setDrafts(next)
        saveDrafts(next)
        resetHistory()
        if (next.activeId) {""",
    "delete-reset",
)

# 备份导入后清历史
sub(
    """            if (typeof data.doc?.markdown === 'string') commit(data.doc.markdown)""",
    """            resetHistory()
            if (typeof data.doc?.markdown === 'string') commit(data.doc.markdown)""",
    "import-reset",
)

# ============================================================ A5 档案条数统一为 12
sub(
    "        const list = raw ? JSON.parse(raw) : []\n        return Array.isArray(list) ? list : []",
    "        const list = raw ? JSON.parse(raw) : []\n        return Array.isArray(list) ? list.slice(0, 12) : []",
    "style-limit",
)
sub(
    "localStorage.setItem(STYLE_KEY, JSON.stringify(list.slice(0, 20)))",
    "localStorage.setItem(STYLE_KEY, JSON.stringify(list.slice(0, 12)))",
    "style-limit-write",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("shell ->", len(s))
