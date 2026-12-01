# -*- coding: utf-8 -*-
"""0.18.0：排期日历（月视图 + 拖拽排期）。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

P = r"E:\dsh\wechat-typeset\src\shell.js"
s = open(P, encoding="utf-8").read()


def sub(old, new, label, count=1):
    global s
    n = s.count(old)
    assert n == count, f"{label}: expected {count} got {n}"
    s = s.replace(old, new)
    print("ok", label)


# ---------------------------------------------------------------- 1. 草稿数据结构加 date
sub(
    """              markdown: typeof item.markdown === 'string' ? item.markdown.slice(0, 400000) : '',
              updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),""",
    """              markdown: typeof item.markdown === 'string' ? item.markdown.slice(0, 400000) : '',
              updatedAt: typeof item.updatedAt === 'number' ? item.updatedAt : Date.now(),
              date: typeof item.date === 'string' && /^\\d{4}-\\d{2}-\\d{2}$/.test(item.date) ? item.date : '',""",
    "draft-date-field",
)

# ---------------------------------------------------------------- 2. 日期工具
sub(
    "    /** 多文稿：存 localStorage",
    """    /** 本地日期键：YYYY-MM-DD（按本机时区，避免 toISOString 的 UTC 偏一天）。 */
    function dateKey(date) {
      const d = date instanceof Date ? date : new Date(date)
      const pad = (n) => String(n).padStart(2, '0')
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
    }

    /** 多文稿：存 localStorage""",
    "date-key",
)

# ---------------------------------------------------------------- 3. 状态
sub(
    "      const [editingDraft, setEditingDraft] = useState('')",
    "      const [editingDraft, setEditingDraft] = useState('')\n      const [calMonth, setCalMonth] = useState(() => {\n"
    "        const now = new Date()\n"
    "        return { year: now.getFullYear(), month: now.getMonth() }\n"
    "      })",
    "cal-state",
)

# ---------------------------------------------------------------- 4. 操作：设/清日期
sub(
    "      const renameDraft = (id, name) => {",
    """      /** 给文稿排期（date 传空字符串即取消）。 */
      const setDraftDate = (id, date) => {
        const clean = /^\\d{4}-\\d{2}-\\d{2}$/.test(date || '') ? date : ''
        const next = {
          ...draftsRef.current,
          items: draftsRef.current.items.map((item) => (item.id === id ? { ...item, date: clean } : item)),
        }
        setDrafts(next)
        saveDrafts(next)
      }

      const renameDraft = (id, name) => {""",
    "set-date",
)

# ---------------------------------------------------------------- 5. 顶部按钮
sub(
    """            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('drafts'), title: t('draftManage') },
              '⋯',
            ),""",
    """            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('drafts'), title: t('draftManage') },
              '⋯',
            ),
            h(
              'button',
              { type: 'button', className: 'wt-btn wt-btn-icon', onClick: () => togglePop('calendar'), title: t('schedule') },
              h(IconCalendar),
            ),""",
    "calendar-button",
)

# 日历图标
sub(
    "    /** 元素库：叠起来的三层。 */",
    """    /** 排期：日历。 */
    function IconCalendar(props) {
      const size = (props && props.size) || 15
      return h(
        'svg',
        { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'aria-hidden': 'true' },
        h('rect', { x: 3.6, y: 5, width: 16.8, height: 15.4, rx: 2.6, strokeWidth: 1.7 }),
        h('path', { d: 'M3.6 9.6h16.8', strokeWidth: 1.7 }),
        h('path', { d: 'M8.2 3.4v3.2M15.8 3.4v3.2', strokeWidth: 1.7, strokeLinecap: 'round' }),
      )
    }

    /** 元素库：叠起来的三层。 */""",
    "calendar-icon",
)

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("stage1 ->", len(s), "chars")
